"""From a qualifying development observation to an independently checked revision."""
import json
from pathlib import Path
import secrets
import time

from .candidate_build import validate_submission
from .data import GROUPS, MANIFEST, MARKED, _read_array
from .encoder import sha256
from .engine import root_for, verify_committed_artifacts
from .isolation import verify_boundary
from .ledger import Ledger, canonical
from .progress import progress
from .provenance import verify_runtime
from .research import AgentSession, ResearchStore, digest
from .smoothing import write_record
from .trials import brightness_plan, check_draws


DIRECTORY = Path(__file__).with_name('operators')


def files(module):
    return {key:(DIRECTORY/name).read_text(encoding='utf-8')
            for key,name in [('support.py','support.py'),('candidate.py',module+'.py')]}


def physical_brief(splits,evidence):
    parent,control = files('wide'),files('brightness_global')
    return dict(family='B',question='Does standardizing at 500 nm improve faint reach over field-wide scaling?',
                parent_files=parent,parent_hash=digest(parent),write_scope=['candidate.py'],
                arms=['B-local','B-global'],implementations={'B-local':'candidate','B-global':'control'},
                comparisons=[['B-local','B-global']],splits=list(splits),evidence_ids=[evidence],
                predictions=dict(local='Higher faint reach with less loss after contrast is halved',
                                 alternative='A gain only after the edit is transformation-specific'),
                contract=dict(parent_operator='W',operator='B-local',feature_dimension=10,
                              control=dict(operator='B-global',files=control,source_hash=digest(control))),
                priority=0)


def builtin(session,scope,reservation):
    lease = session.lease_next(scope)
    if 'lease' not in lease:
        raise RuntimeError(lease['terminal_reason'])
    brief = lease['brief']
    if (brief!=physical_brief(brief['splits'],brief['evidence_ids'][0]) or
            len(session.inspect(brief['evidence_ids'][0])['evidence']['rank_loss'])<2):
        session.report_blocker(lease['lease'],'Unrecognized or unsupported intervention',brief['evidence_ids'])
        raise ValueError('Missing authorization for the native brightness operator')
    patch = {'candidate.py':files('brightness_local')['candidate.py']}
    tests = {'tests/test_local.py':(DIRECTORY/'check_brightness.py').read_text(encoding='utf-8')}
    return session.submit(lease['lease'],patch,tests,reservation)['revision']


def assignment(root,config,ledger,search):
    """Private split map and fixed-input comparison for the execution boundary audit."""
    if config.get('scope')!='development' or search not in GROUPS:
        raise ValueError('Choose an existing development search')
    verify_runtime(config['runtime'])
    verify_committed_artifacts(ledger)
    plan = brightness_plan(root,ledger,search,'W')
    if not plan['methods']:
        raise ValueError('No recurring brightness trigger')
    check_draws(ledger,[plan])
    source = root/'losses'/search/'results.json'
    loss = json.loads(source.read_text())['evidence']['W vs L']['regions']
    destination = root/'verification'/search
    destination.mkdir(exist_ok=True,parents=True)
    path = destination/'scope.json'
    if path.exists():
        previous = json.loads(path.read_text())
        alias,splits = previous['scope'],previous['splits']
    else:
        alias = secrets.token_hex(8)
        splits = {secrets.token_hex(8):fold for fold in plan['folds']}
    if len(splits)!=4 or set(splits.values())!=set(plan['folds']):
        raise ValueError('Invalid split aliases')
    evidence = dict(rank_loss={k:loss[v]['rank_fraction'] for k,v in splits.items() if v in plan['trigger']},
                    endpoint='Calibrated site lost at equal area in the low-contrast quarter')
    brief = physical_brief(sorted(splits),alias+'-observation')
    fits = len(brief['arms'])*len(splits)
    budget = dict(fits=fits,cpu_seconds=config['max_cpu_hours']*3600/len(GROUPS),
                  wall_seconds=config['max_wall_seconds']/len(GROUPS),
                  storage_bytes=int(config['max_storage_gb']*10**9/len(GROUPS)),agent_tokens=0)
    data = dict(search=search,scope=alias,splits=splits,source=sha256(source),plan=digest(plan),
                hypothesis=digest(brief),id=alias+'-B-01',evidence=evidence,reservation=budget,
                backend='builtin',purpose='Independent verification of accepted revision execution')
    if path.exists():
        if data!=previous:
            raise ValueError('Operator authorization changed')
    else:
        write_record(path,data)
    return data,brief


def prepare(root,store,identification,brief):
    alias,identifier = identification['scope'],identification['id']
    reservation = identification['reservation']
    if not store.db.execute('SELECT 1 FROM searches WHERE id=?',(alias,)).fetchone():
        store.add_search(alias,reservation)
    evidence_id = brief['evidence_ids'][0]
    if not store.db.execute('SELECT 1 FROM evidence WHERE id=?',(evidence_id,)).fetchone():
        store.publish_evidence(evidence_id,alias,identification['evidence'])
    session = AgentSession(store,alias)
    if session.inspect(evidence_id)['evidence']!=identification['evidence']:
        raise ValueError('Observation changed')
    row = store.db.execute('SELECT * FROM briefs WHERE id=?',(identifier,)).fetchone()
    if not row:
        store.add_brief(identifier,alias,brief,reservation)
        with store.db:
            store.record(alias,'implementation_backend',dict(brief=identifier,backend='builtin'))
    elif (row['search']!=alias or json.loads(row['payload'])!=brief
          or json.loads(row['reservation'])!=reservation):
        raise ValueError('Brief digest or budget changed')
    if not row or row['state']=='ready':
        return builtin(session,alias,reservation)
    if row['state'] in ('accepted','submitted'):
        return row['revision']
    raise ValueError('Cannot issue another attempt for this brief in state '+row['state'])


def build(study_id,search):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    with progress(root,'operator-build','Verifying a changed operator in isolation',4) as update:
        ledger = Ledger(root/'ledger.sqlite')
        try:
            binding,brief = assignment(root,config,ledger,search)
        finally:
            ledger.close()
        store = ResearchStore(root/'research.sqlite')
        try:
            update(1,'Checking private read, write, process and network restrictions')
            boundary = verify_boundary()
            update(2,'Binding the changed source and a separate global control')
            revision = prepare(root,store,binding,brief)
            row = store.db.execute('SELECT * FROM submissions WHERE revision=?',(revision,)).fetchone()
            if row['validation']:
                for job in store.db.execute('SELECT id FROM fit_jobs WHERE revision=?',(revision,)):
                    store.fit_source(job['id'])
                update(4,'Already validated and bound')
                return
            directory = root/'verification'/search/'builds'
            update(3,'Testing all three operators on authorized image crops')
            allowed = sorted(f for f,v in MARKED.items() if v['group']!=search)
            spec = MARKED[allowed[0]]['image']
            image = _read_array(Path(config['data_root']),spec,tuple(MANIFEST['shape_yx']))
            start = time.monotonic()
            result = validate_submission(store,revision,directory,image=image,pitch=spec['axis_i_step_nm'])
            cost = dict(brief=binding['id'],revision=revision,stage=result['stage'],backend='builtin',
                        wall_seconds=time.monotonic()-start,reported_tokens=0,
                        boundary={k:v for k,v in boundary.items() if k.endswith('_seconds')})
            with store.db:
                store.record(binding['scope'],'agent_usage',cost)
                if not result['passed']:
                    store.record(binding['scope'],'build_failed',dict(brief=binding['id'],result=result))
                    store.db.execute("UPDATE briefs SET state='failed' WHERE id=?",(binding['id'],))
            if not result['passed']:
                raise ValueError('Operator check failed at '+result['stage']+' '+result['log'][-1000:])
            result['artifact'] = str(Path(result['artifact']).relative_to(root).as_posix())
            store.accept(revision,result)
            update(4,'Independent checks passed. Two implementations across four splits.')
        finally:
            store.close()
