"""Compare trained interventions, an active control and the original W+E draws."""
import json
from pathlib import Path
import sqlite3
from statistics import mean

import numpy as np
from threadpoolctl import threadpool_limits

from . import proposals, trial_measure
from .comparisons import compare
from .data import GROUPS, MARKED, ROOT
from .discontinuity import archive
from .encoder import sha256
from .provenance import verify_runtime
from .trial_control import PUBLIC, Trial, bind, digest, read, slug, source, write


def progress(text):
    print('    '+text,flush=True)


def original(root,design):
    """Read only the four pre-existing original-grid parents for the chosen development search."""
    search,parent,offset = (design[k] for k in ('search','parent','seed_offset'))
    if search not in GROUPS or parent!='W+E' or offset!=0:
        raise ValueError('Expected a first-draw W+E development comparison')
    report = ROOT/'artifacts'/'reports'/root.name
    published = read(report/'inner-receipts.json')
    parents = {}
    db = sqlite3.connect((root/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    try:
        for fold in sorted(set(GROUPS)-{search}):
            key = f'inner/{search}/{fold}/{parent}/{offset}'
            record = published[key]
            identity,raw = db.execute("SELECT artifact_hash,receipt FROM jobs WHERE key=? AND state='committed'",
                                      (key,)).fetchone()
            train = sorted(k for k,v in MARKED.items() if v['group'] not in (search,fold))
            valid = sorted(k for k,v in MARKED.items() if v['group']==fold)
            if (digest(json.loads(raw))!=record['receipt_digest']
                    or digest(json.loads(raw)['training_coordinates'])!=record['coordinate_digest']
                    or sorted(record['train_fields'])!=train or sorted(record['fields'])!=valid
                    or record['method']!=parent or record['seed_offset']!=offset):
                raise ValueError('Different training coordinates or folds for '+key)
            archive(root,identity)
            parents[fold] = dict(receipt=record,archive=identity)
    finally:
        db.close()
    if design['operator']=='course':
        overlap = read(report/'grid-interventions.json')[search+'/overlap/results.json']
        for group,base in parents.items():
            other = overlap['calibration'][group]
            if (sorted(base['receipt']['fields'])!=sorted(other['fields'])
                    or other['head']!=base['receipt']['fitted_state_hash']
                    or sorted(other['training'])!=sorted(base['receipt']['train_fields'])):
                raise ValueError('Different head or coverage on overlap')
            base['overlap'] = dict(threshold=other['threshold'],fields={})
            for f,v in overlap['fields'][group].items():
                if (v['parents'][parent]['artifact']!=base['archive'] or v['inputs']!=digest(other)):
                    raise ValueError('Changed original grid comparator')
                artifact = other['fields'][f]['artifact']
                archive(root,artifact)
                base['overlap']['fields'][f] = dict(archive=artifact,metrics=v['scores'][v['method']]['whole'])
    return parents


def run(name,action):
    design = read(PUBLIC/slug(name)/'design.json')
    root = ROOT/'.nomad'/slug(design['study'])
    config = read(root/'config.json')
    verify_runtime(config['runtime'])
    if config['scope']!='development':
        raise ValueError('A training comparison requires development data')
    if design['operator']=='intensity':
        from . import intensity_trial as operator, intensity_reference as method
        arms = ['affine','histogram']
    elif design['operator']=='course':
        from . import course_trial as operator, course_weights as method
        arms = ['permuted','course']
        config['grid_features'] = str(root/'grid'/'features')
    else:
        raise ValueError('Unknown controlled training operator')
    parents = original(root,design)
    if design['arms']!=arms or len(arms)*len(parents)>design['limits']['max_fits']:
        raise ValueError('Reserve every matched arm and fold')
    registration = bind(name,dict(inputs=parents,encoder=digest(config['encoder_identity']),
        sources={Path(f).name:source(f) for f in (__file__,operator.__file__,method.__file__,
                                                trial_measure.__file__,proposals.__file__)}))
    trial = Trial(name,registration)
    workflow = TrainingComparison(config,root,design,operator,parents)
    with threadpool_limits(limits=config['encoder_identity']['threads'],user_api='blas'):
        trial.perform(action,workflow.run)


class TrainingComparison:
    def __init__(self,config,root,design,operator,parents):
        self.config,self.root,self.design = config,root,design
        self.search,self.op,self.parents = design['search'],operator,parents
        self.control,self.candidate = design['arms']
        self.course = design['operator']=='course'
        self.folds = {g:sorted(p['receipt']['fields']) for g,p in parents.items()}
        self.jobs = [(g,f) for g,fields in self.folds.items() for f in fields]
        self.offset = design['seed_offset']

    def extract(self,group,task,directory):
        arm,field = task.split('-')
        return self.op.features(self.config,self.search,group,arm,field,directory,progress)

    def fit(self,group,arm,directory):
        parent = self.parents[group]['receipt']
        training = parent['train_fields']
        features = None if self.course else {f:self.features[group,arm+'-'+f][0] for f in training}
        result = self.op.fit(self.config,self.search,group,arm,self.offset,features,directory,progress)
        if (result['coordinate_digest']!=parent['coordinate_digest'] or result['method']!=self.design['parent']
                or sorted(result['train_fields'])!=sorted(training)
                or sorted(result['validation_fields'])!=self.folds[group]
                or result['fitted_state_hash']!=sha256(directory/'state.npz')
                or not np.isfinite(result['threshold'])):
            raise ValueError('Unmatched fit '+group+' '+arm)
        return result

    def predict(self,group,task,directory):
        arm,field = task.split('-')
        fit,receipt = self.fits[group,arm]
        feature = None if self.course else self.features[group,task][0]
        prediction = self.op.predict(self.config,field,fit,feature,directory)
        if prediction['fitted_state_hash']!=receipt['fitted_state_hash'] or prediction['field']!=field:
            raise ValueError('Unmatched predicted field')
        image,pitch = trial_measure.clean(self.config,field)
        for key in (('score','native') if self.course else ('score',)):
            path = directory/(key+'.npy')
            h = key+'_sha256' if self.course else 'score_hash'
            if sha256(path)!=prediction[h]:
                raise ValueError('Unmatched score archive')
            score = np.load(path,allow_pickle=False)
            if score.dtype!=np.float32 or score.shape!=image.shape or not np.isfinite(score).all():
                raise ValueError('Invalid validation map')
            write(directory/(key+'.proposals.json'),proposals.propose(image,score,pitch))
        return prediction

    def baseline(self,group,field,directory):
        image,pitch = trial_measure.clean(self.config,field)
        base = self.parents[group]
        result = {}
        def seal(name,identity,threshold):
            with np.load(archive(self.root,identity),allow_pickle=False) as arrays:
                trial_measure.seal(directory,name,image,pitch,arrays[field])
            result[name] = threshold
        seal('original' if self.course else 'parent',base['archive'],base['receipt']['threshold'])
        if self.course:
            other = base['overlap']
            seal('parent',other['fields'][field]['archive'],other['threshold'])
        return result

    def evaluate(self,group,field,directory):
        base,thresholds = self.baselines[group,field]
        maps = {k:(base,k,v) for k,v in thresholds.items()}
        parent = self.parents[group]
        expected = {'original' if self.course else 'parent':parent['receipt']['fields'][field]}
        if self.course:
            expected['parent'] = parent['overlap']['fields'][field]['metrics']
        for arm in self.design['arms']:
            path,_ = self.predictions[group,arm+'-'+field]
            head = self.fits[group,arm][1]
            maps[arm] = (path,'score',head['threshold'])
            if self.course:
                maps['original-'+arm] = (path,'native',head['native_threshold'])
        return trial_measure.evaluate(self.config,field,directory,maps,self.candidate,expected,
                                      self.op.longest_missed if self.course else None)

    def run(self,trial):
        if not self.course:
            jobs = [(g,arm+'-'+field) for g in self.folds for arm in self.design['arms']
                    for _,field in self.jobs]
            self.features = trial.stage('feature',jobs,self.extract)
        pairs = [(g,a) for g in self.folds for a in self.design['arms']]
        self.fits = trial.stage('fit',pairs,self.fit)
        self.baselines = trial.stage('reference',self.jobs,self.baseline)
        cases = [(g,a+'-'+f) for g,f in self.jobs for a in self.design['arms']]
        self.predictions = trial.stage('predict',cases,self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        comparisons = trial_measure.summarize(fields,self.search,self.candidate,['parent',self.control])
        def masks(key):
            return {f:r['scores'][key]['whole'] for f,r in fields.items()}
        result = dict(candidate=self.candidate,control=self.control,comparisons=comparisons,
            control_effect=compare(masks('parent'),masks(self.control),self.folds),
            fields={f:trial_measure.field_report(r) for f,r in fields.items()},
            fits={g:{a:self.fits[g,a][1] for a in self.design['arms']} for g in self.folds})
        dice = all(v['estimate']['delta']['dice']>0 for v in comparisons.values())
        if self.course:
            lengths = {}
            changes = {}
            for before in ('parent',self.control):
                lengths[before] = {g:mean(fields[f]['extra'][self.candidate]-fields[f]['extra'][before]
                                          for f in ids) for g,ids in self.folds.items()}
                changes[before] = mean(lengths[before].values())
            native = {a:compare(masks('original'),masks('original-'+a),self.folds) for a in self.design['arms']}
            overlap = {self.candidate:comparisons['parent']['estimate'],self.control:result['control_effect']}
            interactions = {a:overlap[a]['delta']['dice']-native[a]['delta']['dice'] for a in self.design['arms']}
            native_control = compare(masks('original-'+self.control),masks('original-'+self.candidate),self.folds)
            interactions['course_vs_permuted'] = comparisons[self.control]['estimate']['delta']['dice']-native_control['delta']['dice']
            result.update(omission_regions_nm=lengths,omission_mean_nm=changes,original_grid=native,
                          original_control=native_control,
                          interactions=interactions,grid_effects={a:compare(masks('original-'+a),masks(a),self.folds)
                                                                 for a in self.design['arms']})
            mechanism = all(v<0 for v in changes.values())
        else:
            result['appearance'] = {f:{a:self.features[g,a+'-'+f][1] for a in self.design['arms']}
                                    for g,f in self.jobs}
            mechanism = all(v['metrics']['F'] is not None and v['metrics']['F']>0 for v in comparisons.values())
        result.update(mask_gain=dice,mechanism_gain=mechanism,prediction_met=dice and mechanism)
        for k,v in comparisons.items():
            print(self.candidate,'vs',k,v['estimate']['delta'],flush=True)
        return result
