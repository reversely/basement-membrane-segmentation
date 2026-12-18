"""Test whether axis complementarity survives three equal-area selections."""
from pathlib import Path

import numpy as np

from nomad_harness import course_trial, data, evidence, fixed_board, geometry, matrix_trial, metrics, trial_control
from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.data import MARKED
from nomad_harness.five_trial import GRIDS, key
from nomad_harness.trial_control import PRIVATE, PUBLIC, Trial, digest, read, sha256, slug, source
from . import axis_budget as budget, directional_gaps as seals, evidence_design, internal_gaps, orientation_design, successor


BRANCH = 'allocation'
OPERATOR = 'axis-budget'
SOURCE = 'five-axis-exchange'


def specification(folder):
    plan = read(folder/'plan.json')
    policy = plan['policy']
    branch, = policy['experiments']
    spec = policy['experiments'][branch]
    if (plan['id']!=folder.name or plan['seeds']!=[SOURCE] or policy['kind']!=evidence_design.KIND
            or branch!=BRANCH or spec['operator']!=OPERATOR or spec['primary']!=budget.PRIMARY
            or spec['controls']!=list(budget.CONTROLS) or spec['area']!='representation'
            or spec['settings']!=dict(budgets=list(budget.BUDGETS),ties='row-column',transform='cube')
            or Path(spec['evidence']).name!=spec['evidence'] or spec['limits']['max_fits']!=0
            or plan['limits']['additional_fits']!=0):
        raise ValueError('Use both frozen views and all three budgets. No additional fits.')
    return plan,branch,spec


def parent():
    reg,r = evidence_design.parent(SOURCE)
    d = reg['design']
    if (d!=orientation_design.authorized(PROGRAMS/slug(d['cycle'])) or d['operator']!='axis-exchange'
            or d['arms']!=list(budget.ARMS) or r['barrier']!=digest(r['predictions'])
            or reg['manifest']!=digest(data.MANIFEST) or set(r['fields'])!=set(MARKED)):
        raise ValueError('Different parent orientation release')
    inputs = {}
    for f,m in MARKED.items():
        g = m['group']
        p,rates = r['predictions'][f],r['fields'][f]
        if (p['field']!=f or p['fold']!=g or p['training']!=digest(r['training'][g])
                or f in r['training'][g]['fields'] or set(p['products'])!=set(GRIDS)):
            raise ValueError('Incorrect held acquisition or calibration')
        inputs[f] = {}
        for b in GRIDS:
            label = key('acquired',b)
            row = r['evaluations'][f][b]
            counts = rates['metrics'][label]['whole']
            fixed_board.counts(counts)
            cutoff = rates['thresholds'][label]
            products = p['products'][b]
            if (row['products']!=products or set(products['arms'])!=set(budget.ARMS)
                    or row['thresholds'][label]!=cutoff or not float(np.float32(cutoff))==cutoff
                    or counts!=row['scores'][label]['whole'] or counts['pixels']!=budget.PIXELS
                    or counts['painted']!=m['drawing']['painted_pixels']
                    or float(rates['extra'][label])<0):
                raise ValueError('Different original threshold or image support')
            inputs[f][b] = dict(fold=g,threshold=cutoff,prediction=digest(p),budgets=budget.budgets(counts['predicted']),
                               maps={a:v['map'] for a,v in products['arms'].items()})
    return reg,r,inputs


def question(folder):
    plan,branch,spec = specification(folder)
    panel,r,inputs = parent()
    d = panel['design']
    previous = PROGRAMS/slug(d['cycle'])/slug(d['branch'])
    authority = successor.require(previous,SOURCE)
    report = read(previous/'followup'/'review.json')
    if spec['source_review']!=digest(report) or spec['source_decision']!=authority:
        raise ValueError('Different orientation follow-up or input decision')
    facts = {}
    for b,v in r['grids'].items():
        arm = key('acquired',b)
        estimate = v['comparisons'][arm]['estimate']
        facts[b] = dict(delta=estimate['delta'],wins=estimate['wins'],
            shared=v['shared']['acquired']['estimate']['delta'],without=v['calibrated']['acquired']['without'],
            omission_nm=v['omissions']['acquired']['mean'],
            budgets={f:parts[b]['budgets'] for f,parts in inputs.items()})
    eligible = (not r['prediction_met'] and report['review']['action']=='propose'
                and all(x['delta']['dice']>0 and x['shared']['dice']<=0 for x in facts.values()))
    return dict(name=slug(spec['trial']),eligible=eligible,area=spec['area'],branch=branch,
                source_trial=SOURCE,panel=digest(panel),outcome=digest(r),review=digest(report),authority=authority,
                proposal={k:report['review'][k] for k in ('change','control','prediction','reject_if','prerequisites')},
                facts=facts,failed=r['failed'],barrier=r['barrier'],plan=digest(plan),protocol=source(folder/'protocol.md'),
                evidence=source(evidence_design.MAPS/spec['evidence']),
                **{k:d[k] for k in ('study','search','seed_offset')})


def authorized(folder):
    plan,branch,spec = specification(folder)
    approval = read(folder/branch/'assignment.json')
    screen = read(folder/branch/'screening.json')
    q = question(folder)
    evidence_design.validate(approval['review'])
    if (not q['eligible'] or q!=screen['question'] or approval['screening']!=digest(screen)
            or approval['review']['action']!='compare' or digest(approval['review'])!=approval['response_digest']):
        raise PermissionError('The matched-area comparison needs an independent decision')
    return dict(operator=OPERATOR,cycle=plan['id'],branch=branch,proposal=q['name'],assignment=digest(approval),
                screening=digest(screen),area=spec['area'],primary=budget.PRIMARY,controls=list(budget.CONTROLS),
                grids=list(GRIDS),arms=list(budget.ARMS),limits=spec['limits'],fits=0,settings=spec['settings'],
                **{k:q[k] for k in ('source_trial','panel','outcome','barrier','review','authority',
                                    'study','search','seed_offset')})


def setup(name):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    if d['proposal']!=name or d!=authorized(PROGRAMS/slug(d['cycle'])):
        raise ValueError('Uncommissioned pixel budget study')
    _,r,inputs = parent()
    modules = (budget,seals,evidence_design,internal_gaps,orientation_design,successor,course_trial,
               data,evidence,fixed_board,geometry,matrix_trial,metrics)
    files = [__file__,*(m.__file__ for m in modules)]
    return dict(design=d,inputs=inputs,manifest=digest(data.MANIFEST),protocol=source(folder/'protocol.md'),
                controller=source(trial_control.__file__),sources={Path(f).name:source(f) for f in files}),r

def predict(field,grid,binding,previous,job,out):
    directory,packet = job
    if (packet!=previous or binding['prediction']!=digest(packet)
            or packet['fold']!=MARKED[field]['group'] or packet['field']!=field):
        raise ValueError('Wrong native orientation products')
    scores = {}
    for a,expected in binding['maps'].items():
        path = directory/(key(a,grid)+'.npy')
        if path.resolve(strict=True)!=path or sha256(path)!=expected:
            raise ValueError('Different frozen orientation map')
        scores[a] = np.load(path,mmap_mode='r',allow_pickle=False)
    record,selections = budget.propose(field,grid,scores,binding['threshold'])
    for b,v in record['budgets'].items():
        if v['k']!=binding['budgets'][b]:
            raise ValueError('The original acquired cutoff must determine every allocation')
        for a,mask in selections[b].items():
            path = out/(a+'-'+b+'.bits')
            packed = np.packbits(mask,bitorder='little').tobytes()
            if not path.exists():
                path.write_bytes(packed)
            elif path.resolve(strict=True)!=path or path.read_bytes()!=packed:
                raise ValueError('Different ordered pixel selection on replay')
    return record


def pixels(folder,packet,b,a):
    if b not in budget.BUDGETS or a not in budget.ARMS:
        raise PermissionError('Unknown area or orientation')
    path = folder/(a+'-'+b+'.bits')
    if path.resolve(strict=True)!=path or path.stat().st_size!=(budget.PIXELS+7)//8:
        raise ValueError('Expected one packed native selection')
    bits = np.fromfile(path,dtype=np.uint8)
    value = np.unpackbits(bits,bitorder='little',count=budget.PIXELS).reshape(budget.SHAPE).view(bool)
    if seals._hash(value)!=packet['budgets'][b]['arms'][a]['mask_sha256']:
        raise ValueError('Selection does not match the locked prediction')
    return value


def validate(r,previous):
    if (set(r['predictions'])!=set(MARKED) or r['barrier']!=digest(r['predictions'])
            or set(r['evaluations'])!=set(MARKED)):
        raise ValueError('Require the entire locked area panel')
    for f,predictions in r['predictions'].items():
        if set(predictions)!=set(GRIDS):
            raise ValueError('Prediction lost a grid')
        for b,p in predictions.items():
            seals._verify(p)
            row = r['evaluations'][f][b]
            label = key('acquired',b)
            old = previous['fields'][f]
            actual = row['budgets']['1.0']['arms']['acquired']
            if ((p['field'],p['fold'],p['grid'])!=(f,MARKED[f]['group'],b)
                    or p['threshold']!=old['thresholds'][label] or row['prediction']!=p['receipt']
                    or actual['omission_nm']!=old['extra'][label]
                    or any(old['metrics'][label]['whole'][k]!=v for k,v in actual['whole'].items())):
                raise ValueError('Original acquired mask or chain comparison did not reproduce')
            for level,amount in budget.budgets(p['acquired_count']).items():
                v = p['budgets'][level]
                if (v['k']!=amount or row['budgets'][level]['k']!=amount
                        or any(info['monotone'] is not True or info['above']+info['taken']!=amount
                               or not 1<=info['taken']<=info['tied']
                               or info['mask_sha256']!=row['budgets'][level]['arms'][a]['mask_sha256']
                               for a,info in v['arms'].items()) or set(v['arms'])!=set(budget.ARMS)):
                    raise ValueError('Changed ordering, tie handling or evaluation budget')
    rebuilt = budget.summarize(r['evaluations'])
    if any(v!=r[k] for k,v in rebuilt.items()):
        raise ValueError('Different equal-region comparison decision')
    return rebuilt['summary']


def execute(active,previous):
    inputs = active.registration['inputs']
    jobs = [(meta['group'],f+'-'+grid) for f,meta in MARKED.items() for grid in GRIDS]
    bank = matrix_trial.committed(SOURCE,{'predict'})
    def propose(g,job,out):
        f,b = job.split('-')
        return predict(f,b,inputs[f][b],previous['predictions'][f],bank['predict',g,f],out)
    locked = active.stage('predict',jobs,propose)
    records = {f:{} for f in MARKED}
    for (g,job),(folder,p) in locked.items():
        f,b = job.split('-')
        seals._verify(p)
        if ((p['field'],p['fold'],p['grid'])!=(f,g,b) or p['threshold']!=inputs[f][b]['threshold']
                or active.replay and propose(g,job,folder)!=p):
            raise ValueError('Different prediction before opening assessments')
        records[f][b] = p
    barrier = digest(records)
    root = Path(read(PRIVATE.parent/slug(active.design['study'])/'config.json')['data_root'])
    def assess(g,job,out):
        f,b = job.split('-')
        directory,p = locked[g,job]
        masks = {v:{a:pixels(directory,p,v,a) for a in budget.ARMS} for v in budget.BUDGETS}
        ref = internal_gaps.reference(f,root)
        return dict(barrier=barrier,measurement=budget.evaluate(p,masks,ref.truth,ref,ref.pitch_nm))
    rows = active.stage('evaluate',jobs,assess)
    evaluations = {f:{} for f in MARKED}
    for (g,job),(_,row) in rows.items():
        f,b = job.split('-')
        if row['barrier']!=barrier or active.replay and row!=assess(g,job,None):
            raise ValueError('Inconsistent held-out assessment or barrier')
        evaluations[f][b] = row['measurement']
    r = dict(predictions=records,barrier=barrier,evaluations=evaluations,**budget.summarize(evaluations))
    validate(r,previous)
    return r


def run(name,action):
    reg,previous = setup(name)
    return Trial(name,reg).perform(action,lambda active:execute(active,previous))
