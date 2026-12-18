"""Fit native local evidence in five exclusions and lock scores before joining contacts."""
import gzip
import json
from pathlib import Path
import sys
import time

import numpy as np
import psutil
import scipy

from nomad_harness import data, directional_filter, evidence, matrix_trial, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read, sha256, slug, source
from . import (boundary, curved_routes, denominator_study, directional_gaps as seals,
               evidence_design, paths, preference_assessment as assessment, preference_design as design,
               route_coefficients as model, route_denominators as gate, route_features as features,
               route_preference, route_provenance, route_review, route_trial, successor)


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d!=design.authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned path ranking')
    public = gate._public()
    proof = public['proof']
    inputs = design.partitions(proof)
    modules = (boundary,curved_routes,denominator_study,seals,evidence_design,paths,assessment,design,model,
               gate,features,route_preference,route_provenance,route_review,route_trial,successor,
               data,directional_filter,evidence,matrix_trial)
    files = [__file__,*(m.__file__ for m in modules)]
    reg = dict(design=d,inputs=inputs,geometry=proof['fields'],manifest=digest(data.MANIFEST),
               versions=dict(numpy=np.__version__,scipy=scipy.__version__),
               protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
               sources={Path(f).name:source(f) for f in files})
    return reg,public


def native_access(d):
    """Recheck clean files and the independent published native transition assessment.

    This is an availability prerequisite only. It supplies no training feature,
    selected window, contour or outcome to a new fit or a held prediction.
    """
    root = paths.locations()['microscopy']
    reg,r = evidence_design.parent(d['native']['trial'])
    inputs = reg['inputs']
    if (digest(reg)!=d['native']['registration'] or digest(r)!=d['native']['result']
            or r['seal']!=digest(r['predictions']) or inputs!=boundary.inventory(root)):
        raise ValueError('Native evidence source changed')
    receipts = {}
    for f,meta in MARKED.items():
        if inputs['fields'][f]['sha256']!=meta['image']['sha256_uint8_c_order']:
            raise ValueError('Edge source differs from the registered acquisition')
        v = boundary.evaluate(root,inputs,f,r['predictions'][f])
        if v!=r['outcomes'][f]:
            raise ValueError('Cannot verify the drawing-free native edge assessment')
        receipts[f] = v['receipt']
    return receipts


def field_statistics(root,identity,field):
    image,truth,pitch = data.study_field(field,root)
    prepared = features.prepare(image,pitch)
    matrix,weights,meta = features.training(prepared,image,truth,pitch,identity,field)
    return dict(statistics=model.statistics(matrix,weights),metadata=meta)


def _peak():
    if sys.platform=='win32':
        return psutil.Process().memory_info().peak_wset
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)


def forecast(d,measurement):
    """Two passes per field including the pilot. Round up for scoring, I/O and assessment."""
    limits,settings = d['limits'],d['settings']
    multiplier = settings['forecast_factor']
    factor = 2*len(MARKED)*multiplier
    projected = dict(seconds=measurement['wall']*factor,cpu_hours=measurement['cpu']*factor/3600,
                     memory_gib=measurement['peak_bytes']*multiplier/(2**30),
                     storage_gb=(measurement['bytes']*factor+measurement['scores']*len(model.ARMS)*32)/1e9)
    ceilings = dict(seconds=limits['max_seconds'],cpu_hours=limits['max_cpu_hours'],
                    memory_gib=settings['max_memory_gib'],storage_gb=limits['max_gb'])
    checks = {k:0<v<=ceilings[k] for k,v in projected.items()}
    return dict(measurement=measurement,projected=projected,ceilings=ceilings,checks=checks,eligible=all(checks.values()))


def training(active,root,identity):
    d = active.design
    first = d['first']
    def probe(g,f,out):
        if g!=GROUPS[0] or f not in model.sources(g) or f!=first:
            raise ValueError('Timing uses a training field only')
        start,cpu = time.monotonic(),time.process_time()
        access = native_access(d)
        entry = field_statistics(root,identity,f)
        cost = dict(field=f,wall=time.monotonic()-start,cpu=time.process_time()-cpu,peak_bytes=_peak(),
                    bytes=len(json.dumps(entry).encode()),scores=sum(e['competing']
                    for fields in active.registration['geometry'].values() for e in fields.values()))
        return dict(field=entry,access=access,measurement=cost)
    pilot = active.stage('measure',[(GROUPS[0],first)],probe)[GROUPS[0],first][1]
    timed = forecast(d,pilot['measurement'])
    if active.replay and (native_access(d)!=pilot['access'] or field_statistics(root,identity,first)!=pilot['field']):
        raise ValueError('Different native evidence or pilot training summary')
    if not timed['eligible']:
        return timed,pilot['access'],{first:pilot['field']},{}
    jobs = [(MARKED[f]['group'],f) for f in sorted(MARKED) if f!=first]
    isolated = active.stage('extract',jobs,lambda g,f,out:field_statistics(root,identity,f))
    fields = {first:pilot['field']}
    for (g,f),(_,value) in isolated.items():
        if g!=MARKED[f]['group'] or active.replay and field_statistics(root,identity,f)!=value:
            raise ValueError('Changed station statistics or source field')
        fields[f] = value
    for f,row in fields.items():
        meta = row['metadata']
        if (meta['field']!=f or meta['registration']!=identity or meta['rows']!=row['statistics']['rows']
                or meta['image_sha256']!=MARKED[f]['image']['sha256_uint8_c_order']
                or len(meta['permutations'])!=features.REPS):
            raise ValueError('Incomplete or different station evidence')
    tasks = [(g,'coefficients') for g in GROUPS]
    if len(tasks)*len(model.ARMS)!=d['fits'] or d['fits']!=d['limits']['max_fits']:
        raise ValueError('Full coefficient budget must be reserved')
    def train(g,method,out):
        allowed = active.registration['inputs'][g]['train']
        return model.fit(g,{f:fields[f]['statistics'] for f in allowed})
    fitted = active.stage('fit',tasks,train)
    folds = {g:value for (g,_),(_,value) in fitted.items()}
    for g,entry in folds.items():
        if active.replay and entry!=train(g,'coefficients',None):
            raise ValueError('Coefficient panel changed')
    return timed,pilot['access'],fields,folds


def geometry(public,field,grid,reader):
    packet = public['release']['predictions'][field][grid]
    row = reader(field,grid,packet)
    frozen = public['replay']['fields'][field][grid]
    if row['receipt']!=packet['geometry'] or any(row[k]!=frozen[k] for k in ('score_sha256','mask_sha256','competing')):
        raise ValueError('Different frozen pre-reveal geometry')
    return row


def predictions(active,root,identity,public,folds):
    proof = public['proof']
    src = proof['source']
    reader = gate._reader(proof['trial'],proof['registration'],proof['result'],'predict')
    source,previous = evidence_design.parent(src['trial'])
    archive = matrix_trial.committed(src['trial'],{'predict'})
    if digest(source)!=src['registration'] or digest(previous)!=src['result']:
        raise ValueError('Different late prediction archive')
    def predict(g,f,out):
        if f not in active.registration['inputs'][g]['test']:
            raise ValueError('Wrong held partition')
        clean = data._read_array(root,MARKED[f]['image'],tuple(data.MANIFEST['shape_yx']))
        directory,packet = archive['predict',g,f]
        if packet!=previous['predictions'][f]:
            raise ValueError('Changed late map inputs')
        pools,masks = {},{}
        for b,expected in proof['fields'][f].items():
            p = pools[b] = geometry(public,f,b,reader)
            path = directory/(b+'-late.npy')
            if path.resolve(strict=True)!=path or sha256(path)!=expected['map'] or p['threshold']!=expected['threshold']:
                raise ValueError('Changed route mask or threshold')
            scores = np.load(path,mmap_mode='r',allow_pickle=False)
            if seals._hash(scores)!=p['score_sha256']:
                raise ValueError('Wrong frozen late scores')
            masks[b] = scores>=p['threshold']
        grids,diagnostics = route_preference.score(clean,MARKED[f]['image']['axis_i_step_nm'],
                                                  identity,f,folds[g],pools,masks)
        return dict(field=f,fold=g,fit=digest(folds[g]),permutations=digest(diagnostics),
                    repetitions=len(diagnostics),sha256=route_trial._save(out,grids),
                    grids={b:p['receipt'] for b,p in grids.items()})
    jobs = [(meta['group'],f) for f,meta in MARKED.items()]
    locked = active.stage('predict',jobs,predict)
    records = {}
    for (g,f),(out,entry) in locked.items():
        if (entry['field']!=f or entry['fold']!=g or entry['fit']!=digest(folds[g])
                or set(entry['grids'])!=set(GRIDS) or active.replay and predict(g,f,out)!=entry):
            raise ValueError('Different held path prediction')
        records[f] = entry
    if set(records)!=set(MARKED):
        raise ValueError('All native fields must be sealed together')
    return reader,locked,records


def evaluate(active,public,reader,locked,records,barrier):
    if barrier!=digest(records) or set(records)!=set(MARKED):
        raise ValueError('Incomplete score barrier')
    d = active.design
    _,result = evidence_design.parent(d['denominators']['trial'])
    counts = denominator_study.validate(result)
    if not counts['eligible'] or counts['receipt']!=d['denominators']['receipt']:
        raise ValueError('Missing common coverage')
    coverage = gate._reader(d['source_trial'],d['panel'],d['outcome'],'evaluate')
    def assess(g,job,out):
        f,b = job.split('-')
        directory,packet = locked[g,f]
        path = directory/'record.json.gz'
        if sha256(path)!=packet['sha256'] or path.resolve(strict=True)!=path or packet!=records[f]:
            raise ValueError('Changed score before joining counts')
        prediction = json.loads(gzip.decompress(path.read_bytes()))[b]
        if prediction['receipt']!=packet['grids'][b]:
            raise ValueError('Wrong score packet')
        pool = geometry(public,f,b,reader)
        row = public['release']['evaluations'][f][b]
        measured = coverage(f,b,row)
        value = assessment.evaluate(pool,measured,row,prediction,counts['fields'][f][b])
        return dict(barrier=barrier,measurement=value)
    jobs = [(m['group'],f+'-'+b) for f,m in MARKED.items() for b in GRIDS]
    evaluated = active.stage('evaluate',jobs,assess)
    fields = {f:{} for f in MARKED}
    for (g,job),(_,value) in evaluated.items():
        if value['barrier']!=barrier or active.replay and value!=assess(g,job,None):
            raise ValueError('Different coverage or pre-reveal score barrier')
        f,b = job.split('-')
        fields[f][b] = value['measurement']
    return fields


def specificity(fields,predicted):
    specific = True
    for f,record in predicted.items():
        permutations = fields[f]['metadata']['permutations']
        if not record['repetitions']:
            specific = False
            continue
        if (record['permutations']!=digest(permutations) or record['repetitions']!=features.REPS
                or [v['rep'] for v in permutations]!=list(range(features.REPS))):
            raise ValueError('Different full-field angle permutations at fit and score time')
        if not all(v['changed']>0 for v in permutations):
            specific = False
    return specific


def execute(active,public):
    identity = digest(active.registration)
    root = Path(read(PRIVATE.parent/slug(active.design['study'])/'config.json')['data_root'])
    timed,access,fields,folds = training(active,root,identity)
    results = dict(forecast=timed,access=access,stations=fields,training=folds,
                   fits=sum(len(entry['models']) for entry in folds.values()))
    if not timed['eligible']:
        return dict(**results,status='unresolved',prediction_met=False,checks=timed['checks'],
                    reason='Training-only projection exceeded reservation',predictions={},evaluations={})
    reader,locked,records = predictions(active,root,identity,public,folds)
    barrier = digest(records)
    specific = specificity(fields,records)
    evaluations = evaluate(active,public,reader,locked,records,barrier)
    return dict(**results,predictions=records,barrier=barrier,evaluations=evaluations,specific=specific,
                **assessment.summarize(evaluations,specific))


def review(r):
    if not r['forecast']['eligible']:
        if r['fits'] or r['training'] or r['predictions'] or r['evaluations'] or r['prediction_met']:
            raise ValueError('Unfunded fit or evaluation')
        return {k:r[k] for k in ('forecast','fits','reason','status','prediction_met')}
    if (not set(r['stations'])==set(r['predictions'])==set(MARKED)
            or r['barrier']!=digest(r['predictions']) or set(r['training'])!=set(GROUPS)
            or specificity(r['stations'],r['predictions'])!=r['specific']
            or any(v['prediction']!=r['predictions'][f]['grids'][b] for f,values in r['evaluations'].items()
                   for b,v in values.items())):
        raise ValueError('Different model, permutation or score decision')
    report = assessment.summarize(r['evaluations'],r['specific'])
    if any(r[k]!=v for k,v in report.items()):
        raise ValueError('The region-balanced decision changed')
    return dict(assessment.evidence(report),fits=r['fits'])


def run(name,action):
    reg,public = setup(name)
    return Trial(name,reg).perform(action,lambda active:execute(active,public))
