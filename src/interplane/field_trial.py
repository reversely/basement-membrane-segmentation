"""Use the exact saved fold projections to calibrate and seal four field transformations."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import (comparisons, course_trial, data as native, evidence, fixed_board, frontier_measure,
                           frontier_prediction, geometry, ledger, loss_fitting, map_evidence, matched_rate,
                           matrix_trial, metrics, paired_grids, trial_control, trial_measure)
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED, study_field
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PUBLIC, digest, read, sha256, slug, source
from . import (evidence_design, field_assessment as assessment, field_centering as transform,
               field_design as design, spatial_assessment, spatial_design, spatial_projection as projection,
               verified_panel)


def setup(name):
    root = PUBLIC/slug(name)
    d = read(root/'design.json')
    if d['proposal']!=name or design.authorized(PROGRAMS/slug(d['cycle']))!=d:
        raise ValueError('Unapproved field calibration')
    panel,previous,context = verified_panel.load(d['source_trial'])
    cache,bank = design.bank(d)
    if cache!=d['cache'] or digest(panel)!=d['panel'] or digest(previous)!=d['outcome']:
        raise ValueError('Different published training sources')
    sources = panel['sources'].copy()
    modules = (assessment,transform,design,spatial_assessment,spatial_design,projection,evidence_design,
               verified_panel,comparisons,course_trial,native,evidence,fixed_board,frontier_measure,
               frontier_prediction,geometry,ledger,map_evidence,matched_rate,matrix_trial,metrics,
               paired_grids,trial_measure)
    for f in (__file__,*(m.__file__ for m in modules)):
        h = source(f)
        if sources.setdefault(Path(f).name,h)!=h:
            raise ValueError('Changed dependency '+Path(f).name)
    reg = dict(design=d,inputs=panel['inputs'],encoder=panel['encoder'],manifest=digest(native.MANIFEST),
               protocol=source(root/'protocol.md'),controller=source(trial_control.__file__),sources=sources)
    return reg,(panel,previous,context,bank)


def open_bank(data,previous,d,bank):
    records = {}
    for trial in d['sources']:
        jobs = matrix_trial.committed(trial,{'project'})
        expected = {('project',g,f):v for g,row in bank.items() if d['cache']['folds'][g]['trial']==trial
                    for f,v in row['projections'].items()}
        if not expected or {k:v[1] for k,v in jobs.items()}!=expected:
            raise ValueError('Cached training projections disagree with their released jobs')
        for (_,g,f),(directory,record) in jobs.items():
            if (record['parents']!=projection.parent(data,previous,g,f,True)
                    or set(record['files'])!={key(a,b)+'.npy' for a in projection.DEPTHS for b in GRIDS}
                    or any((directory/k).is_symlink() or sha256(directory/k)!=v for k,v in record['files'].items())):
                raise ValueError('Changed native logits or fitted parents')
            records[g,f] = directory,record
    if set(records)!={(g,f) for g in GROUPS for f in data.folds[g]['train']}:
        raise ValueError('Missing held-group training source')
    return records


def certify(folder):
    """Give the reviewer a durable verification of the missing inputs before any new sweep."""
    from nomad_harness.cycle import pin
    from nomad_harness.trial_control import stamp
    plan,branch,_ = design.specification(folder)
    prior = PROGRAMS/slug(plan['policy']['review_of'])
    q = design.question(prior)
    referral = design.prior_review(plan,q)
    panel,previous,context = verified_panel.load(q['source_trial'])
    cache,bank = design.bank(q)
    if digest(panel)!=q['panel'] or digest(previous)!=q['outcome']:
        raise ValueError('Changed late control')
    training = verified_panel.training(panel,context)
    opened = open_bank(training,previous,dict(sources=q['sources'],cache=cache),bank)
    report = design.projection_summary(q)
    if len(opened)!=report['pairs']:
        raise ValueError('Projection ledger coverage mismatch')
    path = folder/branch/'projection-check.json'
    pin(path,dict(audit=report,review=referral['assignment'],
                  completed=read(path)['completed'] if path.is_file() else stamp()))


def calibrate(data,previous,bank,projected,g,grid,arm):
    expected = bank[g]['policies'][grid]['late']
    scores,truth,groups = {},{},{}
    for f in data.folds[g]['train']:
        pair = projection.reopen(data,previous,g,f,projected,grid)
        raw = projection.score(pair,f,'late',{})
        if ledger.digest_bytes(raw.tobytes())!=expected['logits'][f]:
            raise ValueError('Projection did not reproduce the training logit field')
        scores[f] = transform.transform(raw,arm)
        _,truth[f],_ = study_field(f,Path(data.config['data_root']))
        groups[f] = MARKED[f]['group']
    cutoff = metrics.calibrate(scores,truth,groups)
    policy = dict(threshold=cutoff,training=matched_rate.at_cutoff(scores,truth,groups,cutoff),
                  logits={f:ledger.digest_bytes(z.tobytes()) for f,z in scores.items()})
    if arm=='late' and policy!={k:expected[k] for k in policy}:
        raise ValueError('The complete raw training sweep must reproduce')
    return policy


def predict(data,previous,g,f,trained,archive,out):
    identity = projection.parent(data,previous,g,f,False)
    directory,packet = archive['predict',g,'late-'+f]
    if (trained['fold']!=g or identity!=trained['parents'] or digest(identity)!=packet['fitted_state_hash']
            or packet['thresholds']!=previous['calibration'][g]['late']['thresholds']):
        raise ValueError('Changed held native projection')
    image,pitch = trial_measure.clean(data.config,f)
    products = {}
    for grid in GRIDS:
        path = directory/(grid+'.npy')
        if path.is_symlink():
            raise ValueError('Redirected frozen logit field')
        raw = np.load(path,allow_pickle=False,mmap_mode='r')
        products[grid] = {}
        for arm in transform.ARMS:
            label = key(arm,grid)
            values = transform.transform(raw,arm)
            trial_measure.seal(out,label,image,pitch,values)
            h = sha256(out/(label+'.npy'))
            if arm=='late' and h!=sha256(path):
                raise ValueError('Changed raw native field')
            products[grid][arm] = dict(map=h,proposals=sha256(out/(label+'.proposals.json')))
    return dict(field=f,fold=g,training=digest(trained),parents=identity,features=packet['features'],products=products)


def lock(training,records,bank,previous):
    if set(training)!=set(GROUPS) or set(records)!=set(MARKED):
        raise ValueError('Expected all five training groups and all nine predictions')
    for g,t in training.items():
        if (t['fold']!=g or t['parents']!=bank[g]['parents'] or t['projection']!=digest(bank[g]['projections'])
                or set(t['policies'])!=set(GRIDS)):
            raise ValueError('Changed training fold')
        for grid,row in t['policies'].items():
            assessment._policies(row,previous['calibration'][g]['late'],grid)
            if row['late']['logits']!=bank[g]['policies'][grid]['late']['logits']:
                raise ValueError('Unverified training logit sweep')
    for f,row in records.items():
        g = MARKED[f]['group']
        if (row['fold']!=g or row['field']!=f or row['parents']!=training[g]['parents']
                or row['training']!=digest(training[g]) or set(row['products'])!=set(GRIDS)
                or any(set(v)!=set(transform.ARMS) for v in row['products'].values())):
            raise ValueError('Missing method or different training provenance')
    return digest(records)


def release(bank,previous,training,records,barrier,evaluations):
    if lock(training,records,bank,previous)!=barrier:
        raise ValueError('Field transformation lock changed')
    for f,rows in evaluations.items():
        for grid,row in rows.items():
            if (row['products']!=records[f]['products'][grid]
                    or row['policies']!=training[MARKED[f]['group']]['policies'][grid]):
                raise ValueError('Field maps or cutoffs changed after sealing')
    return dict(training=training,predictions=records,barrier=barrier,evaluations=evaluations,
                **assessment.summarize(evaluations,previous))


def execute(active,panel,previous,context,bank):
    data = verified_panel.training(panel,context)
    data.active = active
    projected = open_bank(data,previous,active.design,bank)
    sweeps = [(g,key(a,b)) for g in GROUPS for b in GRIDS for a in transform.ARMS]

    def sweep(g,method,out):
        grid,arm = method.split('-')
        return calibrate(data,previous,bank,projected,g,grid,arm)

    cal = active.stage('calibrate',sweeps,sweep)
    training = {g:dict(fold=g,parents=bank[g]['parents'],projection=digest(bank[g]['projections']),
                       policies={b:{a:cal[g,key(a,b)][1] for a in transform.ARMS} for b in GRIDS})
                for g in GROUPS}
    archive = matrix_trial.committed(active.design['source_trial'],{'predict'})
    jobs = [(m['group'],f) for f,m in MARKED.items()]
    sealed = active.stage('predict',jobs,lambda g,f,out:predict(data,previous,g,f,training[g],archive,out))
    records = {f:sealed[g,f][1] for g,f in jobs}
    barrier = lock(training,records,bank,previous)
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
            raise ValueError('Assessment used a different prediction lock')
        evaluations[f][grid] = entry['measurement']
    return release(bank,previous,training,records,barrier,evaluations)


def run(name,action):
    reg,params = setup(name)
    with threadpool_limits(limits=2,user_api='blas'):
        return loss_fitting.NumericTrial(name,reg).perform(action,lambda active:execute(active,*params))
