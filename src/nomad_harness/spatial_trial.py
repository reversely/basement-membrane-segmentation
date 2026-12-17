"""Common-region transfer of a two-draw spatial intervention with the source models held fixed."""
from pathlib import Path
from statistics import mean

import numpy as np
from threadpoolctl import threadpool_limits

from . import (contour_decisions, course_trial, depth_features, encoder, five_models, five_trial, fixed_board,
               fusion_features, fusion_trial, grid_evaluation, grid_features, head_models, map_evidence,
               matrix_trial, metrics, model_state, proposals, refinement_design, refinement_trial, spatial_design,
               trial_control, trial_measure)
from .comparisons import compare
from .data import GROUPS, MARKED, study_field
from .trial_control import PUBLIC, Trial, digest, read, sha256, slug, source


def key(grid,arm):
    return grid+'-'+('linear' if arm=='final' else arm)


class Fixed:
    def __init__(self,d,base,root,config,benchmark):
        self.d,self.base,self.root,self.config = d,base,root,config
        self.recipe = d['recipe']
        self.folds = {g:f['test'] for g,f in benchmark['plan']['folds'].items()}
        self.training = {g:f['train'] for g,f in benchmark['plan']['folds'].items()}
        self.jobs = [(g,f) for g in sorted(self.folds) for f in self.folds[g]]
        self.benchmark = benchmark
        self.previous = read(PUBLIC/base['proposal']/'results.json')['results']
        self.archive = matrix_trial.committed(base['proposal'],{'fit','refit','feature','calibrate','predict'})
        self.source = {}
        for g in GROUPS:
            for a in base['arms']:
                stage = 'refit' if base['factor']=='head' and a=='linear' else 'fit'
                path,r = self.archive[stage,g,a]
                _,c = self.archive['calibrate',g,a]
                if (dict(r,calibration=c)!=self.previous['fits'][g][a]
                        or r['coordinate_digest']!=benchmark['plan']['folds'][g]['coordinate_digest']
                        or r['fitted_state_hash']!=sha256(path/'state.npz') or c['fitted_state_hash']!=r['fitted_state_hash']
                        or r['train_fields']!=self.training[g] or r['validation_fields']!=self.folds[g]):
                    raise ValueError('A fixed model or its coordinate draw changed')
                self.source[g,a] = path,r

    def training_masks(self,g):
        if any(MARKED[f]['group']==g for f in self.training[g]):
            raise ValueError('Calibration received a held-out image')
        return {f:study_field(f,Path(self.config['data_root']))[1] for f in self.training[g]}

    def verify_source(self,g,f,a,grid,values,t):
        old = key(grid,a)
        path,r = self.archive['predict',g,a+'-'+f]
        if (r['thresholds'][grid]!=t or self.previous['fields'][f]['thresholds'][old]!=t
                or not np.array_equal(np.load(path/(grid+'.npy'),allow_pickle=False),values)):
            raise ValueError('Fixed model or unadjusted cutoff changed')

    def evaluate(self,g,task,directory):
        grid,f = task.split('-')
        path,prediction = self.predictions[g,f]
        group = prediction[grid]
        maps = {key(grid,k):(path,key(grid,k),t) for k,t in group['thresholds'].items()}
        if len(maps)!=len(self.d['arms']):
            raise ValueError('Incomplete paired prediction')
        baseline = {}
        for k in ('archive','linear'):
            label = key(grid,k)
            location,r = self.archive['predict',g,k+'-'+f]
            if label not in maps:
                maps[label] = location,grid,r['thresholds'][grid]
            baseline[label] = self.previous['fields'][f]['metrics'][label]['whole']
        for k,old in self.expected.items():
            baseline[key(grid,k)] = self.previous['fields'][f]['metrics'][key(grid,old)]['whole']
        data = trial_measure.evaluate(self.config,f,directory,maps,key(grid,self.d['primary']),baseline,
                                      course_trial.longest_missed)
        if 'matched' in group:
            _,truth,_ = study_field(f,Path(self.config['data_root']))
            data['matched'] = {k:metrics.binary_metrics(np.load(path/(key(grid,k)+'.npy'),allow_pickle=False)>=v,truth)
                               for k,v in group['matched'].items()}
        return data

    def summarize(self,grid,fields):
        primary = key(grid,self.d['primary'])
        comparisons = trial_measure.summarize(fields,'all',primary,
                              [k for k in next(iter(fields.values()))['scores'] if k!=primary])
        for other,v in comparisons.items():
            lengths = {g:mean(fields[f]['extra'][primary]-fields[f]['extra'][other] for f in test)
                       for g,test in self.folds.items()}
            v.update(omission_regions=lengths,omissions_nm=mean(lengths.values()))
        matched = {}
        if self.base['factor']=='depth':
            def adjusted(k):
                return {f:v['matched'][k] for f,v in fields.items()}
            matched = {a:compare(adjusted(a),adjusted(self.d['primary']),GROUPS)
                       for a in self.d['arms'] if a!=self.d['primary']}
        original = {a:comparisons[key(grid,a)] for a in self.d['arms'] if a!=self.d['primary']}
        scoped = {f:dict(metrics={a:v['scores'][key(grid,a)] for a in self.d['arms']}) for f,v in fields.items()}
        mechanism = refinement_trial.decide(self.d,original,matched,scoped)
        gains = {key(grid,k):comparisons[key(grid,k)]['estimate']['delta']['dice'] for k in self.d['controls']}
        ref = key(grid,'archive')
        return dict(candidate=primary,reference=ref,control=key(grid,self.d['control']),gains=gains,
                    comparisons=comparisons,mechanism=mechanism,matched=matched,
                    mask_gain=gains[ref]>0,prediction_met=min(gains.values())>0)

    def run(self,trial):
        fits = self.prepare(trial)
        self.predictions = trial.stage('predict',self.jobs,self.predict)
        jobs = [(g,grid+'-'+f) for g,f in self.jobs for grid in self.d['grids']]
        assessed = trial.stage('evaluate',jobs,self.evaluate)
        regions = {grid:{f:assessed[g,grid+'-'+f][1] for g,f in self.jobs} for grid in self.d['grids']}
        fields = {}
        for g,f in self.jobs:
            r = dict(metrics={},thresholds={},details={},extra={},matched={},applied=self.predictions[g,f][1])
            for grid,group in regions.items():
                s = trial_measure.field_report(group[f])
                for k in ('metrics','thresholds','extra'):
                    r[k].update(s[k])
                r['details'][grid] = s['details']
                if 'matched' in group[f]:
                    r['matched'][grid] = group[f]['matched']
            fields[f] = r
        main = self.summarize('overlap',regions['overlap'])
        original = self.summarize('original',regions['original'])
        print('Common controls',main['gains'],flush=True)
        return dict(main,fields=fields,fits=fits,original_grid=original,
                    grid_interactions={a:main['gains'][key('overlap',a)]-original['gains'][key('original',a)]
                                       for a in self.d['controls']})


class Contour(Fixed):
    def calibrate(self,g,task,directory):
        masks = self.training_masks(g)
        rules = {k:{} for k in self.d['grids']}
        for arm in (self.base['control'],self.base['primary']):
            maps = {grid:{} for grid in rules}
            for f in masks:
                print('    Restoring training maps',arm,f,flush=True)
                scores,_ = self.reader.scores(g,arm,f,True)
                for grid in maps:
                    maps[grid][f] = scores[grid]
            for grid,x in maps.items():
                cut = self.archive['calibrate',g,arm][1]['thresholds'][grid]
                target = None if arm==self.recipe['anchor'] else rules[grid][self.recipe['anchor']]['target']
                rules[grid][arm] = contour_decisions.calibrate(x,masks,cut,self.recipe,target)
        return rules

    def prepare(self,trial):
        self.reader = five_trial.Comparison(self.base,self.root,self.config,self.benchmark)
        self.reader.fits = self.source
        self.expected = {'original-'+a:a for a in (self.base['control'],self.base['primary'])}
        self.cal = trial.stage('calibrate',[(g,'heads') for g in self.folds],self.calibrate)
        return {g:self.cal[g,'heads'][1] for g in self.folds}

    def predict(self,g,f,directory):
        image,pitch = trial_measure.clean(self.config,f)
        result = {}
        for grid,models in self.cal[g,'heads'][1].items():
            thresholds,bands = {},{}
            for arm,cut in models.items():
                if f in cut['training']:
                    raise ValueError('Validation leakage')
                path = self.archive['predict',g,arm+'-'+f][0]
                logits = np.load(path/(grid+'.npy'),allow_pickle=False)
                self.verify_source(g,f,arm,grid,logits,cut['rules']['original']['outer'])
                transformed,bands[arm] = contour_decisions.decisions(logits,cut,f)
                for method,(values,t) in transformed.items():
                    k = method+'-'+arm
                    trial_measure.seal(directory,key(grid,k),image,pitch,values)
                    thresholds[k] = t
            result[grid] = dict(thresholds=thresholds,bands=bands)
        return result


class Fusion(Fixed,fusion_trial.Fusion):
    def pair(self,f,image,k):
        if k=='final':
            return five_models.features(self.config,f,image)
        path,r = self.archive['feature',MARKED[f]['group'],f]
        tokens = np.load(path/(k+'.npy'),mmap_mode='r',allow_pickle=False)
        return tokens[r['indices']],tokens,r['hashes'][k]

    def tokens(self,f,image,k):
        original,_,h = self.pair(f,image,k)
        return original,h

    def features(self,g,f,directory):
        image,_ = trial_measure.clean(self.config,f)
        hashes = {}
        for k in self.blocks:
            print('    Contrasts on both grids',f,k,flush=True)
            a,b,hashes[k] = self.pair(f,image,k)
            for grid,tokens,stride in [('original',a,encoder.CORE),('overlap',b,self.config['stride'])]:
                values = fusion_features.contrast(tokens,image.shape,stride)
                np.save(directory/((k if grid=='original' else key(grid,k))+'.npy'),values,allow_pickle=False)
        return dict(hashes=hashes)

    def distribution(self,g,task,directory):
        coords,parts = {},{k:[] for k in self.blocks}
        for f in self.training[g]:
            _,_,_,ids = self.samples(g,f)
            coords[f] = ids.tolist()
            for k,x in self.contrast(f).items():
                parts[k].append(x.ravel()[ids])
        if digest(coords)!=self.benchmark['plan']['folds'][g]['coordinate_digest']:
            raise ValueError('Percentiles use different training pixels')
        np.savez(directory/'distributions.npz',**{k:np.sort(np.concatenate(v)) for k,v in parts.items()})
        return dict(training=self.training[g],coordinates=digest(coords))

    def gates(self,g,f,directory):
        original = super().gates(g,f,directory)
        path = self.contrasts[MARKED[f]['group'],f][0]
        raw = {k:np.load(path/(key('overlap',k)+'.npy'),allow_pickle=False,mmap_mode='r') for k in self.blocks}
        overlap = {}
        with np.load(self.ranks[g,'training'][0]/'distributions.npz',allow_pickle=False) as rank:
            for arm in ('gate','adjacent'):
                w = fusion_features.weighting(arm,f,raw,rank)
                if not np.isfinite(w).all() or np.ptp(w)<=0:
                    raise ValueError('Invalid aligned spatial gate')
                np.save(directory/(key('overlap',arm)+'.npy'),w,allow_pickle=False)
                overlap[arm] = dict(mean=float(w.mean()),std=float(w.std()))
        return dict(original=original,overlap=overlap)

    def model(self,g,arm):
        if arm in self.expected:
            path,r = self.source[g,self.expected[arm]]
            return model_state.load_fitted(path/'state.npz','study'),r
        return super().model(g,arm)

    def both(self,g,f,arm,model):
        image,pitch = trial_measure.clean(self.config,f)
        if arm in self.expected:
            original,dense,_ = self.pair(f,image,arm)
            return dict(original=encoder.predict_from_tokens(original,image,pitch,model),
                        overlap=grid_features.predict(model,image,pitch,dense,stride=self.config['stride']))
        a,b = fusion_trial.layers(arm)
        native,dense = {},{}
        for k in (a,b):
            native[k],dense[k],_ = self.pair(f,image,k)
        w = .5
        if arm!='uniform':
            path = self.weights_by_field[g,f][0]
            k = 'gate' if arm=='shuffled' else arm
            w = np.load(path/(key('overlap',k)+'.npy'),allow_pickle=False,mmap_mode='r')
            if arm=='shuffled':
                w = contour_decisions.shuffled(w,f)
        return dict(original=fusion_trial.fused_scores(model,image,pitch,native,self.weights(g,f,arm),b),
                    overlap=fusion_trial.fused_scores(model,image,pitch,dense,w,b,self.config['stride']))

    def calibrate(self,g,arm,directory):
        scores = {k:{} for k in self.d['grids']}
        masks = self.training_masks(g)
        model,r = self.model(g,arm)
        for f in masks:
            print('    Projecting',arm,f,flush=True)
            pair = self.both(g,f,arm,model)
            for grid,values in pair.items():
                scores[grid][f] = values
            if arm not in self.expected:
                x,_,ids = self.training_rows(g,f,arm)
                direct = model.head.decision_function(model.scaler.transform(x))
                if not np.allclose(direct,pair['original'].ravel()[ids],atol=2e-5,rtol=2e-5):
                    raise ValueError('Gate does not reproduce sampled training projections')
        result = dict(fitted_state_hash=r['fitted_state_hash'])
        anchor = self.recipe['anchor']
        for grid,x in scores.items():
            target = None if arm==anchor else self.anchor[g,anchor][1][grid]['target']
            item = result[grid] = fusion_features.sweep(x,masks,target)
            if arm in self.expected:
                prior = self.archive['calibrate',g,self.expected[arm]][1]
                if item['original']['threshold']!=prior['thresholds'][grid]:
                    raise ValueError('Changed fixed training cutoff')
        return result

    def prepare(self,trial):
        self.expected = {'middle':'middle','final':'linear'}
        self.blocks = [*depth_features.BLOCKS,'final']
        self.contrasts = trial.stage('contrast',self.jobs,self.features)
        self.ranks = trial.stage('percentiles',[(g,'training') for g in self.folds],self.distribution)
        self.weights_by_field = trial.stage('gate',[(g,f) for g in self.folds for _,f in self.jobs],self.gates)
        jobs = [(g,a) for g in GROUPS for a in self.d['arms']]
        self.fits = trial.stage('fit',[(g,a) for g,a in jobs if a not in self.expected],self.fit)
        anchor = self.recipe['anchor']
        self.anchor = trial.stage('anchor',[(g,anchor) for g in GROUPS],self.calibrate)
        self.cal = dict(self.anchor)
        self.cal.update(trial.stage('calibrate',[(g,a) for g,a in jobs if a!=anchor],self.calibrate))
        return {g:{a:self.cal[g,a][1] for a in self.d['arms']} for g in GROUPS}

    def predict(self,g,f,directory):
        image,pitch = trial_measure.clean(self.config,f)
        report = {k:dict(thresholds={},matched={}) for k in self.d['grids']}
        for a in self.d['arms']:
            model,r = self.model(g,a)
            cal = self.cal[g,a][1]
            if cal['fitted_state_hash']!=r['fitted_state_hash']:
                raise ValueError('Different classifier')
            for grid,values in self.both(g,f,a,model).items():
                if f in cal[grid]['training']:
                    raise ValueError('Held-out region entered calibration')
                t = cal[grid]['original']['threshold']
                if a in self.expected:
                    self.verify_source(g,f,self.expected[a],grid,values,t)
                trial_measure.seal(directory,key(grid,a),image,pitch,values)
                report[grid]['thresholds'][a] = t
                report[grid]['matched'][a] = cal[grid]['matched']['threshold']
        return report


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    cycle = PUBLIC.parent/'cycles'/slug(d['cycle'])
    record = read(cycle/'spatial'/slug(d['reviewed'])/'screening.json')
    if d!=spatial_design.design(cycle,record['screening']) or d['proposal']!=name:
        raise ValueError('Unexpected common transfer')
    base,root,config,b = five_trial.setup(d['source_trial'])
    parent = read(PUBLIC/d['source_trial']/'registration.json')
    if (parent['inputs']!=b['plan']['folds'] or digest(parent)!=d['single']
            or any(source(Path(__file__).with_name(k))!=h for k,h in parent['sources'].items())):
        raise ValueError('A common parent changed')
    modules = (contour_decisions,course_trial,depth_features,encoder,five_models,five_trial,fixed_board,
               fusion_features,fusion_trial,grid_evaluation,grid_features,head_models,map_evidence,
               matrix_trial,metrics,model_state,proposals,refinement_design,refinement_trial,spatial_design,trial_measure)
    files = [__file__,*(m.__file__ for m in modules)]
    reg = dict(design=d,protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
               sources={Path(f).name:source(f) for f in files},inputs=parent['inputs'],reference=digest(b))
    def execute(trial):
        cls = Fusion if d['recipe']['operator']=='fusion' else Contour
        return cls(d,base,root,config,b).run(trial)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,execute)
