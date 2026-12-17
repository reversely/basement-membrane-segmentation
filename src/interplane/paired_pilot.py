"""Measure training costs and verify both depths under every original row exclusion."""
from pathlib import Path
import time

from threadpoolctl import threadpool_limits

from nomad_harness import (evidence, ledger, replication_design, replication_fit, review,
                           smoothing, trial_control)
from nomad_harness.data import GROUPS
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source

from . import (evidence_design, paired_assessment as assessment, paired_design as design,
               paired_heads as heads, paired_scoring as scoring, verified_panel)


def sources(reg):
    files = dict(reg['sources'])
    for module in (trial_control,ledger,replication_fit,replication_design,smoothing,review,evidence,
                   verified_panel,heads,scoring,assessment,design,evidence_design):
        path = Path(module.__file__)
        if path.name in files and files[path.name]!=source(path):
            raise ValueError('A published numeric dependency changed')
        files[path.name] = source(path)
    files[Path(__file__).name] = source(__file__)
    return files


def verify(data,fold,schedules):
    cpu,wall = time.process_time(),time.monotonic()
    count,records,stored = 0,{},0
    for arm in (data.primary,data.other):
        print('    Reopening '+fold+' '+arm,flush=True)
        path,receipt = data.committed['fit',fold,arm]
        original = data.parent['fits'][fold][arm]
        if dict(receipt,calibration=data.committed['calibrate',fold,arm][1])!=original:
            raise ValueError('Different original M or F classifier')
        batch = heads._prepare(data,fold,arm,receipt['seed'],original=True)
        loaded = heads._load(batch,path,receipt,original=True)
        b = batch.proof
        records[arm] = dict(identity=loaded.identity,rows=b['rows'],native=b['native'],
                            coordinate_digest=b['coordinate_digest'],initialization=b['initialization'],
                            permutations=b['permutations'],iterations=b['iterations'])
        count += len(ledger.canonical(receipt).encode('utf-8'))
        stored += sum((path/n).stat().st_size for n in ('wire.npz','state.npz'))
        del batch
    first,second = (records[k] for k in (data.primary,data.other))
    if first['identity']==second['identity'] or any(first[k]!=second[k] for k in first if k!='identity'):
        raise ValueError('Noncomparable rows, schedules or checkpoints in the two depths')
    expected = {pair:{tag:heads.schedule(seed,first['rows']) for tag,seed in s.items()}
                for pair,s in schedules.items()}
    for key in ('initialization','permutations'):
        hashes = {digest(first[key]),*(digest(v[key]) for row in expected.values() for v in row.values())}
        if len(hashes)!=1+2*len(schedules):
            raise ValueError('Duplicate schedule under a new seed')
    return dict(fold=fold,heads=records,expected=expected,rows=first['rows'],
                cpu_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,
                state_bytes=stored,record_bytes=count)


def expected(verification,schedules):
    if (verification['schedules']!=schedules or set(verification['folds'])!=set(GROUPS)
            or digest({k:v for k,v in verification.items() if k!='receipt'})!=verification['receipt']):
        raise ValueError('Different proof of available training schedules')
    schedules_by_count = {}
    for fold,row in verification['folds'].items():
        size = row['rows']
        if size not in schedules_by_count:
            schedules_by_count[size] = {p:{k:heads.schedule(v,size) for k,v in s.items()}
                                        for p,s in schedules.items()}
        if (row['fold']!=fold or row['expected']!=schedules_by_count[size]
                or any(h['rows']!=size for h in row['heads'].values())):
            raise ValueError('The preregistered optimizer schedule did not reproduce')
    return {g:v['expected'] for g,v in verification['folds'].items()}


def execute(active,original,context,q,spec):
    data = verified_panel.training(original,context)
    data.active = active
    schedules = active.registration['schedules']
    work = active.stage('verify',[(g,'parents') for g in GROUPS],
                        lambda g,k,out:verify(data,g,schedules))
    folds = {g:work[g,'parents'][1] for g in GROUPS}
    costs = {k:sum(r[k] for r in folds.values()) for k in ('cpu_seconds','wall_seconds','state_bytes','record_bytes')}
    proof = dict(folds=folds,schedules=schedules,**costs)
    verification = dict(proof,receipt=digest(proof))
    expected(verification,schedules)
    fold = GROUPS[0]
    job = fold,'training'
    path,m = active.stage('pilot',[job],lambda g,k,out:scoring.pilot(data,g,out))[job]
    _,a = active.stage('measure',[job],lambda g,k,out:assessment.measure_pilot(data,g,path,m,out))[job]
    forecast = design.forecast(spec,q,m,a,verification)
    print('Forecast including planning margin',forecast['request'],'within reservation',forecast['eligible'],flush=True)
    return dict(verification=verification,measurement=m,assessment=a,forecast=forecast)


def run(name,action):
    root = PUBLIC/slug(name)
    d = read(root/'design.json')
    folder = PUBLIC.parent/'cycles'/slug(d['cycle'])
    _,spec,pilot = design.specification(folder)
    q = design.trigger(folder)
    if d!=design.design(folder,True,q) or name!=pilot['trial']:
        raise ValueError('Different cost study')
    original,release,context = verified_panel.load(d['source_trial'])
    if digest(original)!=q['registration'] or digest(release)!=q['result']:
        raise ValueError('A different control motivated the rehearsal')
    reg = dict(design=d,protocol=source(root/'protocol.md'),parent=digest(original),outcome=digest(release),
               inputs=original['inputs'],encoder=original['encoder'],recipe=original['recipe'],
               pairing=q['paired'],schedules=q['schedules'],sources=sources(original))
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,lambda active:execute(active,original,context,q,spec))
