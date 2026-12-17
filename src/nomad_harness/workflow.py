"""Foreground coordination and read-only reconstruction of built-in research decisions."""
import json
import subprocess
import sys
import time

from .data import GROUPS
from .engine import root_for, verify_committed_artifacts
from .ledger import Ledger
from .provenance import verify_runtime
from .supervision import controller_running, lock_controller


def replay_trials(root,ledger):
    from . import contrast_probe, joint_runner
    from .trials import brightness_plan,check_draws
    expected = set()
    summaries = {}
    complete = True
    for parent in ('W','W+E'):
        path = root/'trials'/f'{parent}-brightness.json'
        if not path.exists():
            continue
        plans = [brightness_plan(root,ledger,s,parent) for s in GROUPS]
        if parent=='W+E':
            for p in plans:
                p['revision'] = joint_runner.implementation()
        if plans!=json.loads(path.read_text()):
            raise ValueError('Brightness trial plan does not follow recall evidence')
        for p in plans:
            if not p['methods']:
                continue
            search = p['search']
            keys = {f'adaptive/{search}/{f}/{m}/0' for f in p['folds'] for m in p['methods']}
            expected.update(keys)
            jobs = {j['key']:j for j in ledger.rows('adaptive') if j['key'] in keys}
            if set(jobs)!=keys or any(j['state']!='committed' for j in jobs.values()):
                complete = False
                continue
            check_draws(ledger,[p])
            for job in jobs.values():
                if json.loads(job['receipt']).get('revision')!=p.get('revision'):
                    raise ValueError('Trial source mismatch')
            report = root/'contrast'/search/parent/'results.json'
            name = search+'/'+parent
            summaries[name] = dict(trigger=p['trigger'],fits=len(keys))
            if not report.exists():
                complete = False
                continue
            data = json.loads(report.read_text())
            if data['plan']!=p or data['evidence']!=contrast_probe.summarize(data['fields'],p):
                raise ValueError('Contrast evidence mismatch')
            for fold, fields in data['fields'].items():
                for field, record in fields.items():
                    if record!=json.loads((report.parent/(field+'.json')).read_text()):
                        raise ValueError('Changed contrast receipt')
                    if set(record['methods'])!={parent,*p['methods']}:
                        raise ValueError('Incomplete contrast method set')
                    for method, arm in record['methods'].items():
                        phase = 'inner' if method==parent else 'adaptive'
                        job = ledger.db.execute('SELECT * FROM jobs WHERE key=?',
                            (f'{phase}/{search}/{fold}/{method}/0',)).fetchone()
                        receipt = json.loads(job['receipt'])
                        if (arm['source']!=job['artifact_hash'] or arm['head']!=receipt['fitted_state_hash']
                                or any(arm['original'][k]!=v for k,v in receipt['fields'][field].items())
                                or any(arm[state]['threshold']!=receipt['threshold'] for state in ('original','half'))):
                            raise ValueError('Changed contrast model or calibration')
                    for pair,effects in record['effects'].items():
                        a,b = pair.split(' vs ')
                        calculated = contrast_probe.paired_field(record['methods'][a],record['methods'][b])
                        observed = {**effects,'original':{k:effects['original'][k] for k in calculated['original']}}
                        if calculated!=observed:
                            raise ValueError('Changed field effect')
            summaries[name]['effects'] = {k:v['mean']['original']['dice'] for k,v in data['evidence'].items()}
    if any(j['key'] not in expected for j in ledger.rows('adaptive')):
        raise ValueError('Unplanned adaptive fit')
    return complete,summaries


def replay_development(root, ledger):
    from .adaptive_assessment import replay as replay_assessment
    from .smooth_review import replay as replay_smooth_review
    from .grid_evaluation import replay as replay_grid
    from .grid_scoring import replay as replay_grid_actions
    from .confirmation import plan, decision, replay_head
    from .mechanisms import summarize
    from .sampling import effects, questions
    from .controls import alignment
    from .smoothing import paired_profiles, placement_trigger
    verify_committed_artifacts(ledger)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope') != 'development':
        raise ValueError('Replay requires a development ledger')
    verify_runtime(config['runtime'])
    location = root/'confirmation'
    results = location/'results.json'
    recorded = json.loads(results.read_text()) if results.is_file() else {}
    rebuilt = {}
    for search in GROUPS:
        path = location/(search+'.plan.json')
        if not path.exists():
            continue
        records = json.loads((root/'mechanisms'/(search+'.json')).read_text())
        if summarize(records['fields']) != records['evidence']:
            raise ValueError('Mechanism replay mismatch')
        sampling = json.loads((root/'sampling'/(search+'.json')).read_text())
        expected = {name:effects(sampling['fields'],*pair) for name,pair in questions(records).items()}
        if expected!=sampling['effects']:
            raise ValueError('Sampling replay mismatch')
        controls = json.loads((root/'controls'/(search+'.json')).read_text())
        if alignment(records['fields'],controls['fields'])!=controls['alignment']:
            raise ValueError('Alignment replay mismatch')
        for method in ('W','W+E'):
            directory = root/'smoothing'/search/method
            report = json.loads((directory/'comparison.json').read_text())
            for scale,record in report['scales'].items():
                changed = paired_profiles(report['fields'],directory,scale)
                if changed!=record['smoothing'] or placement_trigger(changed['regions'])!=record['triggering_regions']:
                    raise ValueError('Placement replay mismatch')
        brief = plan(ledger,root,config,search)
        if brief != json.loads(path.read_text()):
            raise ValueError('Changed development comparison')
        if search in recorded:
            outcome = decision(ledger,brief)
            if recorded[search] != dict(outcome, challenger=brief['method'],
                                        replayed_field=replay_head(root, config, search, brief)):
                raise ValueError('Confirmation replay mismatch')
            rebuilt[search] = outcome
    trials_complete,summaries = replay_trials(root,ledger)
    grid_complete,grids = replay_grid(root,ledger)
    actions_complete,interventions = replay_grid_actions(root,ledger)
    assessments_complete,assessments = replay_assessment(root,ledger)
    worklists_complete,worklists = replay_smooth_review(root,ledger)
    return dict(complete=trials_complete and grid_complete and actions_complete and assessments_complete and worklists_complete
                         and set(rebuilt)==set(recorded)==set(GROUPS),
                decisions=rebuilt,brightness=summaries,grid=grids,interventions=interventions,
                assessments=assessments,smoothing_reviews=worklists,
                scope='Development evidence and second draw. Outer scores remain sealed.')


def execute(study_id):
    """Coordinate built-ins through committed evidence. Each step is resumable by ID."""
    root = root_for(study_id)
    root.mkdir(parents=True,exist_ok=True)
    with (root/'workflow.lock').open('a+b') as lock:
        lock_controller(lock)
        if controller_running(root):
            raise SystemExit('Another controller is active for this study.')
        stages = ['develop','mechanisms','controls','sampling','smoothing','review','trace','tangents']
        if not (root/'confirmation'/'results.json').exists():
            stages.append('confirm')
        stages.append('replay')
        with (root/'workflow.jsonl').open('a',encoding='utf-8') as history:
            for stage in stages:
                print('Starting',stage,flush=True)
                started = time.time()
                history.write(json.dumps(dict(stage=stage,event='started',at=started))+'\n')
                history.flush()
                status = subprocess.call([sys.executable,'-m','nomad_harness.cli',stage,'--id',study_id])
                state = None
                if (root/'ledger.sqlite').exists():
                    ledger = Ledger(root/'ledger.sqlite')
                    try:
                        state = ledger.state()
                    finally:
                        ledger.close()
                history.write(json.dumps(dict(stage=stage,event='exited',at=time.time(),
                                              seconds=time.time()-started,exit_code=status,state=state))+'\n')
                history.flush()
                if status or not state or state['state']!='complete':
                    raise SystemExit(f'{stage} stopped. Check the study log and state before continuing.')
    print('Development analysis complete. Outer results remain sealed.',flush=True)
