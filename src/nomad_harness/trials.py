"""Reserve and execute controlled, built-in development refits from paired evidence."""
import json
import os
import shutil
import time

from .confirmation import validated_arm
from .data import GROUPS, MARKED
from .encoder import sha256
from .engine import _run_job, root_for, verify_committed_artifacts
from .ledger import Ledger, canonical, digest_bytes
from .losses import summarize
from .provenance import verify_runtime
from .smoothing import write_record
from .supervision import lock_controller, stop_stale_worker


def brightness_plan(root, ledger, search, parent):
    from . import losses
    if parent not in ('W','W+E'):
        raise ValueError('Brightness requires a native parent')
    path = root/'losses'/search/'results.json'
    report = json.loads(path.read_text())
    folds = sorted(set(GROUPS)-{search})
    if (report['implementation']!=sha256(losses.__file__) or report['search']!=search
            or set(report['fields'])!=set(folds) or summarize(report['fields'])!=report['evidence']):
        raise ValueError('Recall evidence failed replay')
    rows = ledger.rows('inner')
    control = 'L' if parent=='W' else 'W'
    source = validated_arm(rows,search,parent)
    comparator = validated_arm(rows,search,control)
    for fold,records in report['fields'].items():
        if (set(records)!={f for f,v in MARKED.items() if v['group']==fold}
                or source[fold]['coordinates']!=comparator[fold]['coordinates']):
            raise ValueError('Unmatched recall comparison')
        for field,record in records.items():
            if (record['details']!=sha256(path.parent/(field+'.npz'))
                    or record['sources'][parent]!=source[fold]['parent']
                    or record['sources'][control]!=comparator[fold]['parent']):
                raise ValueError('Unbound site record')
    eligible = report['evidence'][parent+' vs '+control]['recurring'].get('B',[])
    methods = ['B-local','B-global'] if parent=='W' else ['B-local+E','B-global+E']
    return dict(search=search,family='B',parent=parent,source=source,backend='builtin',
                trigger=eligible,evidence=sha256(path),folds=folds,methods=methods if eligible else [],
                check='Greater native faint reach and a smaller half-contrast penalty than global scaling',
                alternatives=['Native benefit without robustness','Edited-input benefit only',
                              'No advantage over global scaling'])


def reserve(config, ledger, plans):
    """Reserve every arm and split together, leaving room for confirmation and outer work."""
    rows = ledger.rows()
    existing = {r['key'] for r in rows}
    new = [(p['search'],f,m) for p in plans for f in p['folds'] for m in p['methods']
           if f"adaptive/{p['search']}/{f}/{m}/0" not in existing]
    protected = len(GROUPS)*(len(config['methods'])+1)
    protected += max(0,2*len(GROUPS)*(len(GROUPS)-1)-len(ledger.rows('confirmation')))
    if len(existing)+len(new)+protected>config['max_successful_fits']:
        raise ValueError('Insufficient room for all matched arms and protected fits')
    for search in GROUPS:
        charged = sum(r['search']==search and r['phase']=='adaptive' for r in rows)
        if charged+sum(s==search for s,_,_ in new)>24:
            raise ValueError('Adaptive fit allowance exhausted')
    elapsed = time.time()-ledger.db.execute('SELECT started FROM study').fetchone()[0]
    costs = [json.loads(r['receipt']) for r in rows if r['state']=='committed']
    outstanding = len(new)+protected+sum(r['state']!='committed' for r in rows)
    wall = outstanding*max(r['seconds'] for r in costs)
    cpu = sum(r['cpu_seconds'] for r in costs)+outstanding*max(r['cpu_seconds'] for r in costs)
    root = ledger.path.parent
    budget = config['max_storage_gb']*10**9
    used = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
    peak = max(p.stat().st_size for p in (root/'objects').glob('*.npz'))
    if elapsed+wall>config['max_wall_seconds'] or cpu>config['max_cpu_hours']*3600:
        raise ValueError('Projected protected time exceeds the study allocation')
    if outstanding*peak*2>min(budget-used,shutil.disk_usage(root).free):
        raise ValueError('Insufficient storage for protected fits')
    with ledger.db:
        for s,fold,method in new:
            ledger.db.execute("INSERT INTO jobs(key,phase,search,fold,method,seed_offset,state) "
                              "VALUES(?,'adaptive',?,?,?,0,'queued')",
                              (f'adaptive/{s}/{fold}/{method}/0',s,fold,method))
        if new:
            event = dict(plans=digest_bytes(canonical(plans).encode()),jobs=new,
                         protected=protected,estimated_pending_seconds=wall,estimated_total_fit_cpu=cpu)
            ledger.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,'reserved',?)",
                              (time.time(),canonical(event)))


def check_draws(ledger, plans):
    for plan in plans:
        for method in plan['methods']:
            records = validated_arm(ledger.rows('adaptive'),plan['search'],method)
            for fold,record in records.items():
                if record['coordinates']!=plan['source'][fold]['coordinates']:
                    raise ValueError('Adaptive trial changed training coordinates')


def run(study_id, parent='W'):
    root = root_for(study_id)
    config = json.loads((root/'config.json').read_text())
    if config.get('scope')!='development' or config['agent_backend']!='builtin':
        raise ValueError('Development runs using trusted built-ins only')
    verify_runtime(config['runtime'])
    directory = root/'trials'
    directory.mkdir(exist_ok=True)
    with (root/'controller.lock').open('a+b') as lock:
        lock_controller(lock)
        ledger = Ledger(root/'ledger.sqlite')
        try:
            ledger.init(study_id,config)
            active = directory/'active.json'
            if active.exists() and json.loads(active.read_text())['parent']!=parent:
                raise ValueError('Resume the interrupted comparison before starting another parent')
            if ledger.decisions() or ledger.rows('outer'):
                raise ValueError('Cannot modify a locked investigation')
            verify_committed_artifacts(ledger)
            plans = [brightness_plan(root,ledger,s,parent) for s in GROUPS]
            dispatch = _run_job
            if parent=='W+E':
                from .joint_runner import implementation, recover, run_job
                config['joint_revision'] = implementation()
                for plan in plans:
                    plan['revision'] = config['joint_revision']
                dispatch = run_job
                recover(root)
            path = directory/f'{parent}-brightness.json'
            if path.exists() and json.loads(path.read_text())!=plans:
                raise ValueError('Changed intervention plan')
            if not path.exists():
                write_record(path,plans)
            methods = {m for p in plans for m in p['methods']}
            if not methods:
                print('No recurring brightness loss for',parent,flush=True)
                return
            reserve(config,ledger,plans)
            stale = root/'worker.pid'
            if stale.exists():
                stop_stale_worker(root,int(stale.read_text()))
                stale.unlink()
            for row in ledger.rows('adaptive'):
                if row['state']=='leased':
                    ledger.fail(row['key'],row['token'],'Interrupted supervisor',config['max_attempts_per_job'])
            (root/'controller.pid').write_text(str(os.getpid()))
            write_record(directory/'active.json',dict(parent=parent))
            ledger.set_state('running',f'Comparing local and global brightness standardization on {parent}.')
            with (root/'supervisor.log').open('a',buffering=1) as log:
                while True:
                    state = ledger.state()['state']
                    if state in ('pausing','stopping'):
                        ledger.set_state('paused' if state=='pausing' else 'stopped','Operator request')
                        return
                    rows = [r for r in ledger.rows('adaptive') if r['method'] in methods]
                    job = next((r for r in rows if r['state']=='queued'),None)
                    if job is None:
                        if any(r['state']!='committed' for r in rows):
                            raise ValueError('Incomplete matched comparison')
                        break
                    elapsed = time.time()-ledger.db.execute('SELECT started FROM study').fetchone()[0]
                    if elapsed>config['max_wall_seconds']:
                        raise TimeoutError('Development deadline exceeded')
                    print('Starting',job['key'],flush=True)
                    verify_runtime(config['runtime'])
                    dispatch(ledger,job,root,config,log)
            verify_committed_artifacts(ledger)
            check_draws(ledger,plans)
            ledger.set_state('complete',f'{parent} brightness fits verified. Outer results remain sealed.')
            (directory/'active.json').unlink(missing_ok=True)
        except Exception as exc:
            ledger.set_state('blocked',str(exc))
            raise
        finally:
            (root/'controller.pid').unlink(missing_ok=True)
            ledger.close()
