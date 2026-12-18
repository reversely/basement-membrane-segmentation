"""Measure the protected workflow on a real development split before admitting a study."""
from contextlib import closing
import json
import math
from pathlib import Path
import time

from . import encoder, study_build, study_dispatch, study_policy, study_process, study_queue, study_runtime
from .data import GROUPS, MANIFEST, MARKED, ROOT, preflight
from .ledger import Ledger
from .research import digest
from .study_recipe import BASES, Procedure
from .study_roles import Split, blas_threads, seal, verify
from .supervision import lock_controller


HOME = ROOT/'.nomad'/'measurements'
KERNELS = ('study_products','study_roles','study_review','study_evidence','study_assessment','study_process',
           'study_executor','study_runtime','windows_numeric','study_dispatch','study_queue')


def prepare(config):
    """Resolve the pinned download used by prepare-encoder and check every acquisition."""
    spec = json.loads((ROOT/'config/encoder.json').read_text(encoding='utf-8'))
    default = ROOT/'.nomad'/'weights'/spec['url'].rsplit('/',1)[-1]
    path = Path(config.get('encoder_checkpoint') or default).resolve()
    expected = config.get('encoder_sha256') or spec['sha256']
    if expected != spec['sha256']:
        raise ValueError('This study requires the encoder identified in config/encoder.json')
    data = Path(config['data_root']) if config.get('data_root') else None
    problems = preflight('study', data, path, expected)
    if problems:
        raise ValueError('\n'.join(problems))
    build = study_build.identity(study_build.package())
    measurement = {k:encoder.sha256(Path(__file__).with_name(k+'.py')) for k in KERNELS}
    measurement.update(masks=digest(MANIFEST), build=build, metrics=encoder.sha256(Path(__file__).with_name('metrics.py')))
    return dict(config, encoder_checkpoint=str(path), encoder_sha256=expected,
                encoder_identity=encoder.identity(path,expected), encoder_cache=str(ROOT/'.nomad'/'features'),
                blas_threads=blas_threads(config), numeric_build=build, measurement_version=digest(measurement),
                measurement_sources=measurement)


def representative():
    """One drawing with a registered repeat. Prefer the largest training partition, then stable IDs."""
    options = [Split(s,g) for s in GROUPS for g in GROUPS if g != s]
    return min((v for v in options if len(set(v.targets)&set(MARKED)) == 1
                and len(v.targets) > 1), key=lambda v:(-len(v.training),v.search,v.fold))


def identity(config):
    return digest({key:config[key] for key in ('runtime','encoder_identity','blas_threads','measurement_version')})


def jobs(split, config):
    return [study_queue.procedure(split,method,Procedure(method),config['numeric_build']) for method in BASES]


def receipts(queue):
    """Only runtime, resource counters and identifiers leave the calibration ledger."""
    samples = []
    for r in queue.db.execute("""SELECT s.id,s.role,s.job,s.field,s.result_hash,a.usage,s.result
                                 FROM steps s JOIN attempts a ON a.fence=s.fence
                                 WHERE s.state='committed' AND s.role!='assess' ORDER BY s.id"""):
        row = json.loads(r['result'])
        verify(row)
        if digest(row) != r['result_hash']:
            raise ValueError('Changed timing result')
        usage = json.loads(r['usage'])
        if usage['cpu_seconds'] <= 0 or usage['wall_seconds'] <= 0:
            raise ValueError('Missing timing or CPU accounting')
        samples.append(dict(id=r['id'],role=r['role'],method=queue.spec(r['job'])['method'] if r['job'] else None,
                            field=r['field'],cost=usage,product=row['receipt'],worker=row.get('usage')))
    return samples


def _envelope(rows):
    return {k:max(row['cost'][k] for row in rows) for k in study_policy.RESOURCES}


def _sum(rows):
    return {k:sum(r[k] for r in rows) for k in study_policy.RESOURCES}


def _times(cost, n):
    return {k:math.ceil(v*n) if k in ('storage_bytes','agent_tokens') else v*n for k,v in cost.items()}


def forecast(profile):
    verify(profile)
    example = representative()
    rows = profile['samples']
    expected = {(method,role,field) for method in BASES for role,fields in
                [('fit',[None]),('infer',example.targets),('evaluate',[None])] for field in fields}
    expected |= {(None,'observe',f) for f in example.targets if f in MARKED}
    if (len(rows) != len(expected) or {(r['method'],r['role'],r['field']) for r in rows} != expected
            or profile['train_fields'] != list(example.training)):
        raise ValueError('Timing ledger lacks a complete matched workflow')
    high = {k:_envelope([v for v in rows if v['role']==k]) for k in ('fit','infer','evaluate','observe')}
    # Retain a full runtime provision per logical fit in the forecast. The live supervisor
    # amortizes a provision only while the remaining read-only grants stay available.
    protected = {}
    for phase in study_policy.PHASES:
        outer = phase in ('outer','locked')
        tasks = []
        for s in GROUPS:
            for g in GROUPS:
                if (s==g) != outer:
                    continue
                split = Split(s,g,'outer' if outer else 'inner')
                marked = len(set(split.targets)&set(MARKED))
                components = [profile['provision'], _times(high['fit'],max(1,len(split.training)/len(example.training))),
                              _times(high['infer'],len(split.targets)), _times(high['evaluate'],marked)]
                if phase == 'inner':
                    components.append(_times(high['observe'],marked/len(BASES)))
                if phase == 'confirmation':
                    # A transformed challenger can require its own recalibration
                    # and inference after fitting its head. Hold a full measured
                    # split for that work across the two members of each pair.
                    components.append(_times(_sum(components),0.5))
                    components.append(high['infer'])
                tasks.append(dict(cost=_sum(components)))
        protected[phase] = _envelope(tasks)
    return dict(phases=protected, roles=high)


def _measure(queue, split):
    planned = jobs(split,queue.config)
    name = 'measurement'
    queue.admit(name,split.search,split.phase,dict(evaluator='timing',fold=split.fold),planned)
    study_process.reconcile(queue)
    study_runtime.recover(queue.root)
    queue.ledger.set_state('running')
    remaining = sum(1+len(split.targets) for _ in planned) - queue.db.execute(
        "SELECT count(*) FROM steps WHERE role IN ('fit','infer') AND state='committed'").fetchone()[0]
    started, cpu = time.monotonic(), time.process_time()
    with study_runtime.provision(queue.root, max(1,remaining)) as grants:
        charge = study_queue.empty_cost()
        charge.update(wall_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu)
        queue.ledger.event('provision',charge)
        while True:
            lease = queue.lease()
            if lease is None:
                raise RuntimeError('Measurement stopped before completion')
            if lease['role'] == 'assess':
                break
            print('Measuring',lease['id'],flush=True)
            request = study_dispatch.request(queue,lease)
            runtime = next(grants) if lease['role'] in ('fit','infer') else None
            result = study_process.perform(queue,lease,request,runtime=runtime)
            print('Sealed',lease['id'],result['receipt'],flush=True)
        queue.audit()
        provision = _envelope([dict(cost=json.loads(r[0])) for r in queue.db.execute(
            "SELECT detail FROM events WHERE kind='provision'")])
        outcome = seal(dict(comparison=name,search=split.search,fold=split.fold,identity=identity(queue.config),
                            samples=receipts(queue),train_fields=list(split.training),provision=provision))
        forecast(outcome)
        if not queue.commit(lease,outcome,study_queue.empty_cost()):
            raise RuntimeError('Timing commit was fenced out')
    return outcome


def measure(config):
    config = dict(prepare(config), scope='timing')
    split = representative()
    root = HOME/identity(config)
    root.mkdir(parents=True,exist_ok=True)
    with (root/'controller.lock').open('a+b') as lock, closing(Ledger(root/'ledger.sqlite')) as ledger:
        lock_controller(lock)
        ledger.init(root.name,config)
        queue = study_queue.Queue(ledger,config)
        row = queue.db.execute("SELECT outcome FROM comparisons WHERE state='complete'").fetchone()
        if row:
            study_process.reconcile(queue)
            study_runtime.recover(root)
            queue.audit()
            report = json.loads(row[0])
        else:
            print('Timing one marked acquisition and its repeat.',split,flush=True)
            try:
                report = _measure(queue,split)
            except BaseException as exc:
                ledger.set_state('interrupted',str(exc)[:800])
                raise
        if report['samples'] != receipts(queue):
            raise ValueError('Changed measurement receipt')
        result = forecast(report)
        study_runtime.atomic(root/'timing.json',report)
        ledger.set_state('complete','Measured baseline roles, evaluation and matched review')
    print('Timing ledger',root,flush=True)
    print(json.dumps(result,indent=2))
    return 0


def allocation(config):
    key = identity(config)
    path = HOME/key/'timing.json'
    if not path.is_file():
        raise ValueError('Measure the protected roles first with nomad submit measure --profile study --data-root '
                         + str(config['data_root']))
    report = json.loads(path.read_text(encoding='utf-8'))
    if report['identity'] != key:
        raise ValueError('Measured operations differ from the requested runtime')
    estimates = forecast(report)
    return report['receipt'], study_policy.allocate(config,estimates['phases'])


def project(config):
    """List every fixed job without loading a fitted state or starting a worker."""
    receipt, budget = allocation(config)
    order = {}
    for search in GROUPS:
        order[search] = {}
        for phase in ('inner','outer'):
            order[search][phase] = [study_queue.identity(Split(search,g,phase),m)
                for g in GROUPS if (g == search) == (phase == 'outer') for m in BASES]
    return dict(measurement=receipt, jobs=order, protected_fits=budget['fixed_fits'],
                protected_resources=budget['total'], shortfall=budget['shortfall'],
                per_search_discretionary=budget['share'],
                barriers=['Matched methods and all development folds','At most one paired confirmation',
                          'Five locked or explicitly blocked decisions','All outer work terminal before release'])
