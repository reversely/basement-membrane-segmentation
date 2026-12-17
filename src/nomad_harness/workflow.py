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


def replay_development(root, ledger):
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
    return dict(complete=set(rebuilt)==set(recorded)==set(GROUPS),decisions=rebuilt,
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
