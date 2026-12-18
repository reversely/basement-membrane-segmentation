"""Fit just the two residual heads. Reuse the admitted first fold without refitting it."""
from contextlib import nullcontext
import json
from pathlib import Path
import sys

import psutil
from threadpoolctl import threadpool_limits

from nomad_harness import (frontier_prediction, ledger, loss_fitting, matrix_trial, tensor_boundary,
                           trial_control)
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, digest, read, sha256, slug, source

from . import (evidence_design, interruption_assessment, orientation_design, paired_design,
               paired_scoring, spatial_assessment as assessment, spatial_design as design,
               spatial_fit, spatial_projection as projection, verified_panel)


def sources(panel):
    files = dict(panel['sources'])
    modules = (design,assessment,projection,spatial_fit,verified_panel,orientation_design,interruption_assessment,
               evidence_design,paired_design,paired_scoring,frontier_prediction,ledger,matrix_trial,
               tensor_boundary,trial_control)
    current = {Path(file).name:source(file) for file in (__file__,*(m.__file__ for m in modules))}
    for name,h in (current|spatial_fit.sources()).items():
        if files.setdefault(name,h)!=h:
            raise ValueError('A dependency of the frozen parents changed')
    return files


def setup(name):
    root = PUBLIC/slug(name)
    d = read(root/'design.json')
    folder = PROGRAMS/slug(d['cycle'])
    if d['proposal']!=name or d!=design.authorized(folder,d['branch']):
        raise ValueError('Uncommissioned spatial comparison')
    panel,previous,context = verified_panel.load(d['source_trial'])
    if d['panel']!=digest(panel) or d['outcome']!=digest(previous):
        raise ValueError('Changed frozen training source')
    reg = dict(design=d,protocol=source(root/'protocol.md'),parent=digest(panel),outcome=digest(previous),
               inputs=panel['inputs'],encoder=panel['encoder'],recipe=panel['recipe'],sources=sources(panel))
    pilot = None
    if d['branch']==design.MAIN:
        p = d['pilot']
        first,pilot = evidence_design.parent(p['trial'])
        if (p['registration']!=digest(first) or p['result']!=digest(pilot) or not pilot['forecast']['eligible']
                or any(reg[k]!=first[k] for k in ('sources','inputs','parent','outcome','encoder','recipe'))):
            raise ValueError('Reusing a fold requires identical dependencies and training inputs')
    return reg,(panel,previous,context,pilot,folder)


def validate_fold(row,g,prior,fold,parents):
    if (row['fold']!=g or row['parents']!=parents or digest(parents)!=prior['fitted_state_hash']
            or set(row['projections'])!=set(fold['train']) or set(row['fits'])!=set(spatial_fit.ARMS)
            or set(row['policies'])!=set(GRIDS)):
        raise ValueError('Wrong fold, parent or training field census')
    for f,r in row['projections'].items():
        if (r['fold']!=g or r['field']!=f or r['parents']!=parents or MARKED[f]['group']==g
                or r['spacing']!=projection.spacing(f) or r['errors']!=prior['projection_errors'][f]
                or set(r['files'])!={key(k,b)+'.npy' for k in projection.DEPTHS for b in GRIDS}):
            raise ValueError('Unpaired projection or changed training receipt')
    for arm,r in row['fits'].items():
        if (r['arm']!=arm or r['fold']!=g or r['train_fields']!=fold['train'] or r['validation_fields']!=fold['test']
                or r['coordinate_digest']!=fold['coordinate_digest'] or r['parents']!=parents
                or digest({k:v for k,v in r.items() if k!='receipt'})!=r['receipt']):
            raise ValueError('Wrong residual fit')
    a,b = row['fits'].values()
    if (a['fitted_state_hash']==b['fitted_state_hash'] or a['raw_hashes']==b['raw_hashes']
            or any(a[k]!=b[k] for k in ('source','revision','registration','recipe','rows','sites','weights',
                                         'initialization','seed','iterations','permutations'))):
        raise ValueError('Unmatched objectives or indistinguishable residual states')
    for grid,policies in row['policies'].items():
        assessment._policies(policies,prior,grid)
        if any(set(v['logits'])!=set(fold['train']) for v in policies.values()):
            raise ValueError('Incomplete calibration fields')


def train(active,data,previous,folds):
    train_fields = [(g,f) for g in folds for f in data.folds[g]['train']]
    projected = active.stage('project',train_fields,lambda g,f,out:projection.project(data,previous,g,f,out))
    for (g,f),(directory,r) in projected.items():
        if any(sha256(directory/k)!=v for k,v in r['files'].items()):
            raise ValueError('Projection is detached from the training artifact')
    jobs = [(g,a) for g in folds for a in spatial_fit.ARMS]
    if len(jobs)!=active.limits['max_fits']:
        raise ValueError('The complete paired fit allowance is required')

    def fit(g,arm,out):
        arrays = projection.rows(data,previous,g,arm,projected)
        return spatial_fit.fit(active,data,g,arm,*arrays,out)

    count = len(jobs)-sum(row['state']=='committed' for row in active.ledger.rows('fit'))
    with (tensor_boundary.provision(count) if count and not active.replay else nullcontext()) as invoke:
        data.invoke = invoke
        fits = active.stage('fit',jobs,fit)
    data.invoke = None
    states = {g:{arm:spatial_fit.restore(*fits[g,arm]) for arm in spatial_fit.ARMS} for g in folds}
    views = [(g,key(a,b)) for g in folds for b in GRIDS for a in assessment.ARMS]

    def sweep(g,method,out):
        grid,arm = method.split('-')
        return projection.calibrate(data,previous,g,grid,arm,projected,states[g])

    cal = active.stage('calibrate',views,sweep)
    training = {}
    for g in folds:
        parents = frontier_prediction.late_state(data,g)
        training[g] = dict(fold=g,parents=parents,
            projections={f:projected[g,f][1] for f in data.folds[g]['train']},
            fits={arm:fits[g,arm][1] for arm in spatial_fit.ARMS},
            policies={b:{a:cal[g,key(a,b)][1] for a in assessment.ARMS} for b in GRIDS})
        validate_fold(training[g],g,previous['calibration'][g]['late'],data.folds[g],parents)
    return training,states


def measure(active,training):
    """This is a committed measurement job so replays never substitute current process costs."""
    def phase(name):
        keys = {r['key'] for r in active.ledger.rows(name)}
        events = [json.loads(r[0]) for r in active.ledger.db.execute("SELECT detail FROM events WHERE kind='cost'")]
        rows = [e for e in events if e['job'] in keys]
        if {e['job'] for e in rows}!=keys:
            raise ValueError('Incomplete cost records')
        return dict(cpu_seconds=sum(r['cpu'] for r in rows),wall_seconds=sum(r['elapsed'] for r in rows))
    if sys.platform=='win32':
        peak = psutil.Process().memory_info().peak_wset
    else:
        import resource
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)
    cpu,wall = active.cost()
    m = dict(role='training',fold=training['fold'],training=digest(training),
             fields=len(training['projections']),fits=len(training['fits']),
             cutoffs=sum(map(len,training['policies'].values())),project=phase('project'),calibrate=phase('calibrate'),
             cpu_seconds=cpu,wall_seconds=wall,bytes=active.bytes_used(),controller_peak_bytes=peak,
             worker_peak_bytes=max(v['worker_peak_bytes'] for v in training['fits'].values()))
    return dict(m,receipt=digest(m))


def reuse(data,previous,design_info,pilot):
    """Recheck each projection, fit and cutoff against the first trial's local signed ledger."""
    g = design_info['fold']
    items = matrix_trial.committed(design_info['pilot']['trial'],{'project','fit','calibrate','measure'})
    row = pilot['training'][g]
    validate_fold(row,g,previous['calibration'][g]['late'],data.folds[g],frontier_prediction.late_state(data,g))
    expected = {('project',g,f):r for f,r in row['projections'].items()}
    expected.update({('fit',g,a):r for a,r in row['fits'].items()})
    expected.update({('calibrate',g,key(a,b)):r for b,v in row['policies'].items() for a,r in v.items()})
    expected['measure',g,'training'] = pilot['measurement']
    if ({k:v for k,(_,v) in items.items()}!=expected or pilot['measurement']['training']!=digest(row)):
        raise ValueError('The pilot artifacts do not match the released fold')
    return row,{arm:spatial_fit.restore(*items['fit',g,arm]) for arm in spatial_fit.ARMS}


def prediction_lock(training,records):
    if set(training)!=set(GROUPS) or set(records)!=set(MARKED):
        raise ValueError('Require all predictions before revealing any evaluation label')
    for f,row in records.items():
        g = MARKED[f]['group']
        if (row['field']!=f or row['fold']!=g or row['training']!=digest(training[g])
                or row['parents']!=training[g]['parents'] or row['spacing']!=projection.spacing(f)
                or set(row['products'])!=set(GRIDS)
                or any(set(v)!=set(assessment.ARMS) for v in row['products'].values())):
            raise ValueError('Changed prediction inputs or missing readout')
    return digest(records)


def release(previous,training,records,barrier,evaluations):
    if prediction_lock(training,records)!=barrier:
        raise ValueError('Different prediction barrier')
    for f,views in evaluations.items():
        for grid,row in views.items():
            if (row['products']!=records[f]['products'][grid]
                    or row['policies']!=training[MARKED[f]['group']]['policies'][grid]):
                raise ValueError('Held scores changed after training')
    summary = assessment.summarize(evaluations,previous)
    return dict(training=training,predictions=records,barrier=barrier,evaluations=evaluations,**summary)


def execute(active,panel,previous,context,pilot,folder):
    data = verified_panel.training(panel,context)
    data.active = active
    d = active.design
    first = d['fold']
    if d['branch']==design.PILOT:
        training,_ = train(active,data,previous,[first])
        def estimate(g,method,out):
            return measure(active,training[g])
        request = first,'training'
        m = active.stage('measure',[request],estimate)[request][1]
        if m['training']!=digest(training[first]):
            raise ValueError('Changed first training fold')
        plan,_ = design.specification(folder)
        forecast = design.forecast(plan,design.trigger(folder),m)
        print('Training-only reservation',forecast['request'],'failed criteria',forecast['failed'],flush=True)
        return dict(training=training,measurement=m,forecast=forecast,prediction_met=forecast['eligible'])

    reused,frozen = reuse(data,previous,d,pilot)
    training,states = train(active,data,previous,[g for g in GROUPS if g!=first])
    training[first],states[first] = reused,frozen
    archive = matrix_trial.committed(d['source_trial'],{'predict'})
    jobs = [(row['group'],field) for field,row in MARKED.items()]
    def predict(g,f,out):
        return projection.predict(data,previous,g,f,training[g],states[g],archive,assessment.ARMS,out)
    sealed = active.stage('predict',jobs,predict)
    records = {f:sealed[g,f][1] for g,f in jobs}
    barrier = prediction_lock(training,records)
    scoring = [(g,f+'-'+grid) for g,f in jobs for grid in GRIDS]
    def evaluate(g,method,out):
        f,grid = method.split('-')
        row = assessment.evaluate(data,previous,f,grid,out,sealed[g,f][0],training[g]['policies'][grid])
        return dict(barrier=barrier,measurement=row)
    computed = active.stage('evaluate',scoring,evaluate)
    evaluations = {f:{} for f in MARKED}
    for g,method in scoring:
        f,grid = method.split('-')
        entry = computed[g,method][1]
        if entry['barrier']!=barrier:
            raise ValueError('Changed pre-assessment prediction lock')
        evaluations[f][grid] = entry['measurement']
    return release(previous,training,records,barrier,evaluations)


def run(name,action):
    reg,params = setup(name)
    with threadpool_limits(limits=2,user_api='blas'):
        return loss_fitting.NumericTrial(name,reg).perform(action,lambda active:execute(active,*params))
