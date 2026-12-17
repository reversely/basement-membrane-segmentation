"""Training-only, field- and region-balanced reference matching for the fixed TEM panel."""
from pathlib import Path
from statistics import mean

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import (controls, course_trial, encoder, fixed_board, fixed_coding, frontier_fitting,
                           frontier_measure, frontier_prediction, frontier_trial, head_models,
                           matrix_trial, metrics, trial_measure)
from nomad_harness.data import GROUPS, MANIFEST, MARKED, study_field
from nomad_harness.trial_control import PUBLIC, digest, read, source

from . import reference_maps as fusion, reference_projection as matching


def key(arm):
    return 'overlap-'+arm


def dependencies(d):
    """Recreate both scientific registrations before accessing their local products."""
    previous,q,assignment,root,parent = frontier_trial.setup(d['latest'])
    patch = read(root/'implementations'/q['implementation']/'submission.json')['patch']
    with fixed_coding.store_for(root,assignment) as (store,scope):
        for alias in fixed_coding.aliases(assignment).values():
            if store.fit_source(scope+'-objective/penalty/'+alias)!=patch:
                raise ValueError('Changed supervision implementation')
    if (read(PUBLIC/d['latest']/'registration.json')!=previous or previous['design']['baseline']!=d['baseline']
            or digest(previous)!=d['origin'][d['latest']]['registration']
            or previous['parent']!=d['origin'][d['source_trial']]['registration']
            or digest(parent)!=d['origin'][d['source_trial']]['result']
            or d['limits']['max_fits'] or d['search']!='all'):
        raise ValueError('Different panel, models, reference or fit allowance')
    sources = previous['sources'].copy()
    for file in (__file__,fusion.__file__,matching.__file__,controls.__file__):
        sources[Path(file).name] = source(file)
    inputs = dict(inputs=previous['inputs'],encoder=previous['encoder'],sources=sources)
    return inputs,(q,patch,parent)


class Comparator:
    def __init__(self,d,inputs,context):
        self.d = d
        self.data = data = frontier_fitting.Training(d,*context)
        data.inherited = {}
        self.config = data.config
        self.folds = data.folds
        self.stride = data.config['stride']
        self.anchors = (d['baseline'],d['alternate'])
        if (data.folds!=inputs['inputs'] or digest(self.config['encoder_identity'])!=inputs['encoder']
                or self.stride!=encoder.CORE//2):
            raise ValueError('Different training split, feature grid or model')
        self.other = read(PUBLIC/d['latest']/'results.json')['results']
        if digest(self.other)!=d['origin'][d['latest']]['result']:
            raise ValueError('Changed late-average reference')
        self.late = matrix_trial.committed(d['latest'],{'predict'})

    def bank(self,g,f,out):
        if f not in self.folds[g]['train'] or MARKED[f]['group']==g:
            raise ValueError('Only training fields can contribute examples')
        folder, hashes = self.data.model.inputs[g,f]
        if any(hashes!=self.data.parent['fits'][g][a]['inputs'][f] for a in self.anchors):
            raise ValueError('The anchors disagree on training features')
        shape = tuple(MANIFEST['shape_yx'])
        pitch = MARKED[f]['image']['axis_i_step_nm']
        with np.load(folder/'rows.npz',allow_pickle=False) as rows:
            indices = rows['indices']
            x = rows['depth'][:,head_models.NATIVE:]
            bank = matching.make_bank(f,shape,pitch,indices,rows['labels'],x)
            _,truth,scale = study_field(f,Path(self.config['data_root']))
            if scale!=pitch or not np.array_equal(truth.ravel()[indices],rows['labels']):
                raise ValueError('Training labels or calibration changed')
            coordinates = digest(indices.tolist())
        path = out/'bank.npz'
        matching.save_bank(bank,path)
        return dict(name=f,group=MARKED[f]['group'],pitch_nm=pitch,features=hashes['depth'],
                    coordinates=coordinates,source=encoder.sha256(folder/'rows.npz'),bank=encoder.sha256(path),
                    rows=len(indices),painted=int(bank.labels.sum()),unmarked=int((~bank.labels).sum()))

    def sources(self,g,f,training):
        fields = fusion.exclusion(self.folds,g,f,training)
        groups = {s:MARKED[s]['group'] for s in fields}
        banks, identities = {},{}
        for s in fields:
            directory,receipt = self.banks[g,s]
            path = directory/'bank.npz'
            obj = matching.load_bank(path)
            if (obj.field!=s or receipt['name']!=s or receipt['group']!=groups[s]
                    or encoder.sha256(path)!=receipt['bank']):
                raise ValueError('Changed or exchanged reference bank')
            banks[s] = obj
            identities[s] = digest(receipt)
        return banks,groups,identities

    def project(self,g,f,out,training):
        banks,groups,identities = self.sources(g,f,training)
        image,pitch = trial_measure.clean(self.config,f)
        _,tokens,h = self.data.model.depth(f)
        nearest,average = matching.project(tokens,image.shape,self.stride,banks,groups,
                                          trace=None if training else out)
        scores,errors = {},{}
        for a in self.anchors:
            maps,feature,errors[a] = frontier_prediction.source(self.data,g,a,f,training)
            if feature!=h:
                raise ValueError('Native classifier and reference query use different tokens')
            scores[a] = maps['overlap']
        result = fusion.maps(*(scores[a] for a in self.anchors),nearest,average)
        if set(result)!=set(self.d['arms']):
            raise ValueError('Missing registered fusion or diagnostic')
        if training:
            for a,score in {**scores,**result}.items():
                np.save(out/(a+'.npy'),score,allow_pickle=False)
        else:
            for a,score in result.items():
                trial_measure.seal(out,key(a),image,pitch,score)
        return dict(field=f,fold=g,training=training,sources=identities,groups=groups,features=h,
                    stride=self.stride,query_pitch_nm=pitch,matched_pitch=[s for s,b in banks.items() if b.pitch_nm==pitch],
                    errors=errors,trace=encoder.sha256(out/'nearest.npz') if not training else None)

    def calibrate(self,g,arm,out):
        fields = self.folds[g]['train']
        scores,masks,groups = {},{},{}
        for f in fields:
            folder,row = self.training[g,f]
            if (not row['training'] or row['field']!=f or row['fold']!=g
                    or set(row['sources'])!=set(fusion.exclusion(self.folds,g,f,True))):
                raise ValueError('Contaminated training projection')
            scores[f] = np.load(folder/(arm+'.npy'),mmap_mode='r',allow_pickle=False)
            _,masks[f],_ = study_field(f,Path(self.config['data_root']))
            groups[f] = MARKED[f]['group']
        threshold = metrics.calibrate(scores,masks,groups)
        if not np.isfinite(threshold):
            raise ValueError('No operating point')
        if arm in self.anchors:
            expected = self.data.parent['fits'][g][arm]['calibration']
            if (threshold!=expected['thresholds']['overlap']
                    or expected['projection_errors']!={f:self.training[g,f][1]['errors'][arm] for f in fields}):
                raise ValueError('The original training-only threshold or projection failed replay')
        return dict(threshold=threshold,inputs={f:digest(self.training[g,f][1]) for f in fields})

    def predict(self,g,f,out):
        row = self.project(g,f,out,False)
        row['thresholds'] = {key(a):self.calibration[g,a][1]['threshold'] for a in self.d['arms']}
        return row

    def evaluate(self,g,f,out):
        directory,receipt = self.predictions[g,f]
        if (receipt['field']!=f or receipt['fold']!=g or receipt['training']
                or receipt['trace']!=encoder.sha256(directory/'nearest.npz')
                or receipt['sources']!=self.sources(g,f,False)[2]):
            raise ValueError('Unverified scored reference field')
        maps,expected = {},{}
        for arm in self.d['arms']:
            label = key(arm)
            value = self.calibration[g,arm][1]['threshold']
            if receipt['thresholds'][label]!=value:
                raise ValueError('Different operating point at evaluation')
            maps[label] = directory,label,value
        for arm in (*self.anchors,'late','archive'):
            label = key(arm)
            if arm=='late':
                folder,row = self.late['predict',g,arm+'-'+f]
                reference = self.other['fields'][f]
                if any(row[k]!=v for k,v in self.other['calibration'][g][arm].items()):
                    raise ValueError('Changed average prediction or cutoff')
            else:
                (folder,row),reference = frontier_measure.control(self.data,g,f,arm)
            threshold = row['thresholds']['overlap']
            if threshold!=reference['thresholds'][label]:
                raise ValueError('The archived control used a different cutoff')
            maps[label] = folder,'overlap',threshold
            expected[label] = reference['metrics'][label]['whole']
        return trial_measure.evaluate(self.config,f,out,maps,key(self.d['primary']),expected,course_trial.longest_missed)

    def pipeline(self,active):
        training = [(g,f) for g in GROUPS for f in self.folds[g]['train']]
        tests = self.data.model.jobs
        with threadpool_limits(limits=2,user_api='blas'):
            self.banks = active.stage('bank',training,self.bank)
            self.training = active.stage('project',training,lambda g,f,out:self.project(g,f,out,True))
            arms = [*self.anchors,*self.d['arms']]
            self.calibration = active.stage('calibrate',[(g,a) for g in GROUPS for a in arms],self.calibrate)
            self.predictions = active.stage('predict',tests,self.predict)
            scores = active.stage('evaluate',tests,self.evaluate)
        d = self.d
        fields = {f:scores[g,f][1] for g,f in tests}
        candidate = key(d['primary'])
        comparisons = trial_measure.summarize(fields,'all',candidate,[key(k) for k in d['controls']])
        rows = {f:trial_measure.field_report(v) for f,v in fields.items()}
        decision = decide(d,rows,comparisons)
        return dict(candidate=candidate,control=key(d['baseline']),reference=key('archive'),
                    fields=rows,comparisons=comparisons,decision=decision,prediction_met=decision['supported'],
                    references={g:{f:self.banks[g,f][1] for f in self.folds[g]['train']} for g in GROUPS},
                    calibration={g:{a:self.calibration[g,a][1] for a in arms} for g in GROUPS},
                    queries={f:self.predictions[g,f][1] for g,f in tests})


def decide(d,fields,comparisons):
    primary,base = key(d['primary']),key(d['baseline'])
    if (set(fields)!=set(MARKED) or set(comparisons)!={key(a) for a in d['controls']}
            or any(fixed_board.paired(fields,primary,k)!=v['estimate'] for k,v in comparisons.items())):
        raise ValueError('Invalid registered comparisons')
    failed = [k for k,v in comparisons.items() if v['estimate']['delta']['dice']<=0]
    groups = {}
    for g,x in comparisons[base]['estimate']['regions'].items():
        subset = [row for f,row in fields.items() if MARKED[f]['group']==g]
        route = mean(r['metrics'][primary]['whole']['P']-r['metrics'][base]['whole']['P'] for r in subset)
        omission = mean(r['extra'][primary]-r['extra'][base] for r in subset)
        groups[g] = dict(x['delta'],route=route,omission_nm=omission)
    recovered = [g for g in d['targets'] if groups[g]['recall']>0 and groups[g]['route']>0]
    return dict(failed=sorted(failed),recovered=recovered,regions=groups,required=d['required'],
                supported=not failed and len(recovered)>=d['required'])
