"""Frozen paired test-time views, with separate extraction, calibration, lock and measurement."""
from pathlib import Path

from threadpoolctl import threadpool_limits

from nomad_harness import (comparisons, course_trial, data as native, encoder, five_models, fixed_board,
                           frontier_measure, frontier_prediction, grid_evaluation, grid_features,
                           head_models, matched_rate, matrix_trial, methods, metrics, paired_grids,
                           trial_control, trial_measure)
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source

from . import (evidence_design, orientation_assessment as assessment, orientation_design as design,
               orientation_projection as projection, orientation_training as training,
               paired_design, serial, transfer_heads, verified_panel)


def setup(name):
    path = PUBLIC/slug(name)
    d = read(path/'design.json')
    if d['proposal']!=name or d!=design.authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Independent authorization is required for this orientation experiment')
    panel,previous,context = verified_panel.load(d['source_trial'])
    frozen = transfer_heads.bind(d['models'],{int(k):v for k,v in d['heads'].items()})
    if (digest(previous)!=d['outcome'] or digest(panel)!=d['panel']
            or frozen.identity['release']!=panel['outcome'] or frozen.identity['encoder']!=panel['encoder']
            or d['fits'] or d['settings']['view_batch']!=projection.transform()['view_batch']):
        raise ValueError('Different trial, encoder, fit count or extraction batch')
    modules = (assessment,design,projection,training,verified_panel,paired_design,evidence_design,serial,
               transfer_heads,comparisons,course_trial,native,encoder,five_models,fixed_board,frontier_measure,
               frontier_prediction,grid_evaluation,grid_features,head_models,matched_rate,matrix_trial,methods,
               metrics,paired_grids,trial_measure)
    sources = panel['sources'].copy()
    for file in (__file__,*(m.__file__ for m in modules)):
        value = source(file)
        if sources.setdefault(Path(file).name,value)!=value:
            raise ValueError('Different scientific dependency '+Path(file).name)
    reg = dict(design=d,inputs=panel['inputs'],encoder=panel['encoder'],models=frozen.identity,
               transform=projection.transform(),manifest=digest(native.MANIFEST),sources=sources,
               protocol=source(path/'protocol.md'),controller=source(trial_control.__file__))
    return reg,(panel,previous,context,frozen)


def require_seal(features,trained,records,previous,encoder_digest):
    training.validate(trained,previous,features)
    if set(records)!=set(MARKED):
        raise ValueError('Incomplete orientation prediction lock')
    for f,record in records.items():
        g = MARKED[f]['group']
        bank = features[f]
        expected = projection.identity(f,encoder_digest)
        if (any(bank[k]!=v for k,v in expected.items())
                or set(bank['products'])!={f'block-{b}.npy' for b in serial.BLOCKS}
                or record['field']!=f or record['fold']!=g or record['transpose']!=digest(bank)
                or record['training']!=digest(trained[g]) or set(record['products'])!=set(GRIDS)
                or any(set(row['arms'])!=set(design.ARMS) or not row['disagreement']
                       for row in record['products'].values())):
            raise ValueError('Mismatch between acquired field, encoded bank, training and prediction')
    return digest(records)


def release(d,previous,features,trained,records,barrier,evaluations,encoder_digest):
    if barrier!=require_seal(features,trained,records,previous,encoder_digest):
        raise ValueError('The orientation lock changed before evaluation')
    for f,rows in evaluations.items():
        for grid,row in rows.items():
            if row['products']!=records[f]['products'][grid]:
                raise ValueError('Evaluation used products outside the prediction lock')
    summary = assessment.summarize(evaluations,trained,previous,d)
    return dict(**summary,comparisons=summary['grids']['overlap']['comparisons'],
                features=features,training=trained,predictions=records,barrier=barrier,
                evaluations=evaluations,encoder_digest=encoder_digest)


def execute(active,panel,previous,context,frozen):
    data = verified_panel.training(panel,context)
    jobs = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
    period = active.design['settings']['report_views']
    model = None

    def extract(fold,field,out):
        nonlocal model
        if MARKED[field]['group']!=fold:
            raise ValueError('Incorrect acquisition for extraction')
        if model is None:
            model = encoder.load_encoder(frozen.encoder_path,frozen.encoder_digest)

        def update(done,total):
            if done==total or done%period==0:
                print(f'  {field}    {done}/{total} transposed encoder views',flush=True)
        return projection.extract(data.config,frozen,model,field,out,update)

    banks = active.stage('extract',jobs,extract)
    del model
    extracted = {f:banks[g,f] for g,f in jobs}
    features = {f:record for f,(_,record) in extracted.items()}

    def calibrate(g,method,out):
        return training.calibrate(data,previous,frozen,extracted,g)

    folds = [(g,'orientations') for g in GROUPS]
    calibrated = active.stage('calibrate',folds,calibrate)
    trained = {g:calibrated[g,method][1] for g,method in folds}
    training.validate(trained,previous,features)
    archive = matrix_trial.committed(active.design['source_trial'],{'predict'})

    def predict(g,f,out):
        return training.predict(data,frozen,extracted[f],archive,previous,trained[g],g,f,out)

    predictions = active.stage('predict',jobs,predict)
    records = {f:predictions[g,f][1] for g,f in jobs}
    barrier = require_seal(features,trained,records,previous,frozen.encoder_digest)

    def evaluate(g,method,out):
        field,grid = method.split('-')
        directory,_ = predictions[g,field]
        row = assessment.evaluate(data,previous,field,grid,out,directory,trained[g]['policies'][grid])
        return dict(barrier=barrier,measurement=row)

    scoring = [(g,f+'-'+grid) for g,f in jobs for grid in GRIDS]
    measured = active.stage('evaluate',scoring,evaluate)
    evaluations = {f:{} for g,f in jobs}
    for g,method in scoring:
        field,grid = method.split('-')
        item = measured[g,method][1]
        if item['barrier']!=barrier:
            raise ValueError('Wrong pre-reveal lock')
        evaluations[field][grid] = item['measurement']
    return release(active.design,previous,features,trained,records,barrier,evaluations,frozen.encoder_digest)


def run(name,action):
    reg,params = setup(name)
    with threadpool_limits(limits=2,user_api='blas'):
        return Trial(name,reg).perform(action,lambda active:execute(active,*params))
