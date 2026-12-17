"""Prespecified second-generation comparisons using immutable development products."""
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import (contour_decisions, grid_evaluation, head_models, head_trial, map_evidence, matrix_trial,
               metrics, proposals, refinement_design, score_review, trial_control, trial_measure)
from .comparisons import compare
from .data import MARKED, ROOT, study_field
from .encoder import sha256
from .provenance import verify_runtime
from .trial_control import PUBLIC, Trial, digest, read, slug, source


def decide(d,comparisons,matched,fields):
    recipe = d['recipe']
    gains = {k:comparisons[k]['estimate']['delta']['dice'] for k in recipe['required']}
    if any(x is None or not np.isfinite(x) for x in gains.values()):
        raise ValueError('Missing primary comparison')
    target = d['region']
    def regional(k,metric):
        return comparisons[k]['estimate']['regions'][target]['delta'][metric]
    def region_mean(k,metric):
        return float(np.mean([v['metrics'][k]['whole'][metric] for f,v in fields.items()
                              if MARKED[f]['group']==target]))
    if recipe['operator']=='contour':
        gap = max(0.,region_mean('original-identity','recall')-region_mean('original-tanh','recall'))
        remaining = max(0.,-regional('contour-identity','recall'))
        tests = dict(global_dice=gains['global-tanh']>0,
                     regional_dice=regional('global-tanh','dice')>0,
                     recall_deficit=remaining<gap,activation=gains['contour-identity']>0,
                     localization=gains['shuffled-tanh']>0)
        observations = dict(original_deficit=gap,remaining_deficit=remaining)
    elif recipe['operator']=='fusion':
        named = ['middle','final','uniform','shuffled']
        f = d['fields'][0]
        row = fields[f]['metrics']
        route = comparisons['middle']['metrics']['P']
        tests = dict(native_dice=all(gains[k]>0 for k in named),
                     recall_matched=all(matched[k]['delta']['dice']>0 for k in named),
                     regional_recall=regional('middle','recall')>0,
                     field_dice=row['gate']['whole']['dice']>row['middle']['whole']['dice'],
                     route=route is not None and route>=0)
        observations = dict(target_field=f,block_specific=gains['adjacent']>0 and matched['adjacent']['delta']['dice']>0)
    else:
        raise ValueError('Unknown refinement')
    return dict(gains=gains,tests=tests,observations=observations,
                mask_gain=min(gains.values())>0,prediction_met=all(tests.values()))


class Comparison:
    def __init__(self,d,config,plan,previous):
        self.d,self.config,self.plan,self.previous = d,config,plan,previous
        self.recipe = d['recipe']
        self.folds = {g:sorted(p['receipt']['fields']) for g,p in plan['inputs'].items()}
        self.jobs = [(g,f) for g,fields in self.folds.items() for f in fields]
        self.expected = {}
        self.archive = matrix_trial.committed(d['source_trial'],{'fit','predict','reference'})
        for g,fits in previous['fits'].items():
            for k,receipt in fits.items():
                path,actual = self.archive['fit',g,k]
                if receipt!=actual or sha256(path/'state.npz')!=receipt['fitted_state_hash']:
                    raise ValueError('Changed source fit '+g+' '+k)
        self.training = {g:list(p['receipt']['train_fields']) for g,p in plan['inputs'].items()}

    def evaluate(self,g,f,directory):
        path,r = self.predictions[g,f]
        if set(r['thresholds'])!=set(self.d['arms']):
            raise ValueError('Incomplete native map barrier')
        maps = {k:(path,k,t) for k,t in r['thresholds'].items()}
        parent = self.previous['fields'][f]['metrics']
        baseline = {k:parent[old]['whole'] for k,old in self.expected.items()}
        value = trial_measure.evaluate(self.config,f,directory,maps,self.d['primary'],baseline)
        if 'matched' in r:
            _,mask,_ = study_field(f,Path(self.config['data_root']))
            value['matched'] = {k:metrics.binary_metrics(np.load(path/(k+'.npy'),allow_pickle=False)>=v,mask)
                                for k,v in r['matched'].items()}
        return value

    def run(self,trial):
        fits = self.prepare(trial)
        self.predictions = trial.stage('predict',self.jobs,self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        data = {f:value for (_,f),(_,value) in rows.items()}
        primary = self.d['primary']
        controls = [k for k in self.d['arms'] if k!=primary]
        comparisons = trial_measure.summarize(data,self.d['search'],primary,controls)
        fields = {f:dict(trial_measure.field_report(r),
                         diagnostics={k:r['assessment']['comparisons'][k]['effects'] for k in controls},
                         applied=self.predictions[MARKED[f]['group'],f][1]) for f,r in data.items()}
        matched = {}
        if self.recipe['operator']=='fusion':
            for f,row in fields.items():
                row['matched'] = data[f]['matched']
            def adjusted(k):
                return {f:r['matched'][k] for f,r in fields.items()}
            matched = {k:compare(adjusted(k),adjusted(primary),self.folds) for k in controls}
        decision = decide(self.d,comparisons,matched,fields)
        print('Required contrasts',decision['gains'],'mechanism',decision['tests'],flush=True)
        return dict(candidate=primary,control=self.d['control'],reference=self.recipe['parent'],fits=fits,
                    fields=fields,comparisons=comparisons,matched=matched,**decision)


class Contour(Comparison):
    def calibrate(self,g,task,directory):
        masks = {f:study_field(f,Path(self.config['data_root']))[1] for f in self.training[g]}
        rows = {}
        for arm in self.plan['design']['arms']:
            path,receipt = self.archive['fit',g,arm]
            state = head_models.load(path/'state.npz')
            scores = {}
            for f in masks:
                print('    Projecting',arm,'on training field',f,flush=True)
                scores[f],identity = head_trial._predict(self.config,f,state,arm)
                if identity!=receipt['feature_cache_hashes'][f]:
                    raise ValueError('Changed fit features')
            target = None if arm==self.recipe['anchor'] else rows[self.recipe['anchor']]['target']
            rows[arm] = dict(contour_decisions.calibrate(scores,masks,receipt['threshold'],self.recipe,target),
                             fitted_state_hash=receipt['fitted_state_hash'],coordinates=receipt['coordinate_digest'])
        return rows

    def prepare(self,trial):
        self.expected = {'original-'+a:a for a in self.plan['design']['arms']}
        self.cal = trial.stage('calibrate',[(g,'heads') for g in self.folds],self.calibrate)
        return {g:self.cal[g,'heads'][1] for g in self.folds}

    def predict(self,g,f,directory):
        training = self.cal[g,'heads'][1]
        image,pitch = trial_measure.clean(self.config,f)
        thresholds,bands = {},{}
        for arm,r in training.items():
            path,receipt = self.archive['predict',g,arm+'-'+f]
            if (receipt['fitted_state_hash']!=r['fitted_state_hash'] or receipt['field']!=f
                    or r['rules']['original']['outer']!=self.previous['fields'][f]['thresholds'][arm]
                    or f in r['training'] or receipt['variant']!=arm
                    or receipt['score_hash']!=sha256(path/'score.npy')):
                raise ValueError('Changed original prediction or fold')
            score = np.load(path/'score.npy',allow_pickle=False)
            decisions,bands[arm] = contour_decisions.decisions(score,r,f)
            for name,(values,threshold) in decisions.items():
                key = name+'-'+arm
                trial_measure.seal(directory,key,image,pitch,values)
                thresholds[key] = threshold
        return dict(thresholds=thresholds,bands=bands)


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    assignment = read(root/'refinements'/slug(d['reviewed'])/'assignment.json')
    if d!=refinement_design.design(root,assignment,d['source_trial']) or d['proposal']!=name:
        raise ValueError('Invalid paired test')
    plan,result = score_review.outcome(d['source_trial'])
    config = read(ROOT/'.nomad'/slug(d['study'])/'config.json')
    verify_runtime(config['runtime'])
    if (config['scope']!='development' or config['profile']!='study'
            or digest(config['encoder_identity'])!=plan['encoder'] or plan['controller']!=source(trial_control.__file__)
            or any(source(Path(__file__).with_name(k))!=h for k,h in plan['sources'].items())):
        raise ValueError('Source study or scope changed')
    modules = [refinement_design,score_review,trial_measure,grid_evaluation,map_evidence,matrix_trial,
               contour_decisions,head_models,head_trial,metrics,proposals]
    if d['recipe']['operator']=='contour':
        worker = Contour
    else:
        from . import fusion_trial, fusion_features, depth_features
        modules.extend([fusion_trial,fusion_features,depth_features])
        worker = fusion_trial.Fusion
    sources = {Path(m.__file__).name:source(m.__file__) for m in modules}
    sources[Path(__file__).name] = source(__file__)
    reg = dict(design=d,sources=sources,protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
               parent=digest(plan),outcome=result['result_digest'],inputs=plan['inputs'],encoder=plan['encoder'])
    def execute(active):
        return worker(d,config,plan,result['results']).run(active)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,execute)
