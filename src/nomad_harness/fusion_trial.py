"""Frozen-block spatial selection with individual, average, alternate-depth and shuffled controls."""
from pathlib import Path

import numpy as np

from . import (contour_decisions, depth_features, encoder, fusion_features as feature, grid_features,
               matrix_trial, methods, model_state, trial_measure)
from .data import MARKED, ROOT, study_field
from .discontinuity import archive
from .refinement_trial import Comparison
from .trial_control import digest, sha256


def native_rows(image,pitch,ids):
    channels = methods._native(image,pitch,'W')
    return channels.reshape(-1,channels.shape[-1])[ids]


def fused_scores(model,image,pitch,tokens,weight,second,stride=encoder.CORE):
    """Linear projection commutes with the scalar gate. Add the common native term only once."""
    if model.method!='W+E':
        raise ValueError('Changed classifier')
    coef = model.head.coef_[0]/model.scaler.scale_
    learned = coef[-encoder.CHANNELS:]
    a,b = [grid_features.project(tokens[k],image.shape,learned,stride=stride) for k in ('middle',second)]
    result = feature.fuse(a,b,weight)
    result += np.einsum('c,yxc->yx',coef[:-encoder.CHANNELS],methods._native(image,pitch,'W'),
                        optimize=False).astype(np.float32)
    result += np.float32(model.head.intercept_[0]-np.dot(coef,model.scaler.mean_))
    return result


def layers(arm):
    return ('middle','late' if arm=='adjacent' else 'final')


class Fusion(Comparison):
    def features(self,g,f,directory):
        image,_ = trial_measure.clean(self.config,f)
        hashes,zeros = {},{}
        for k in self.blocks:
            tokens,hashes[k] = self.tokens(f,image,k)
            print('    Measuring eight-neighbor feature contrast',f,k,flush=True)
            values = feature.contrast(tokens,image.shape)
            zeros[k] = 1.-np.count_nonzero(values)/values.size
            np.save(directory/(k+'.npy'),values,allow_pickle=False)
        return dict(hashes=hashes,zero_fraction=zeros)

    def tokens(self,f,image,k):
        if k=='final':
            tokens,meta = encoder.open_cache(self.config['encoder_cache'],image,self.config['encoder_identity'])
            return tokens,meta['sha256']
        path = self.inputs['feature',MARKED[f]['group'],f][0]
        return depth_features.open_tokens(self.config,image,self.d['search'],f,k,path)

    def grids(self,f,image,arms):
        raw = self.contrasts[MARKED[f]['group'],f][1]['hashes']
        data = {}
        for k in arms:
            tokens,h = self.tokens(f,image,k)
            if h!=raw[k]:
                raise ValueError('Contrasts and features refer to different inputs')
            data[k] = tokens
        return data

    def contrast(self,f):
        path = self.contrasts[MARKED[f]['group'],f][0]
        return {k:np.load(path/(k+'.npy'),mmap_mode='r',allow_pickle=False) for k in self.blocks}

    def samples(self,g,f):
        if f not in self.training[g] or MARKED[f]['group'] in (self.d['search'],g):
            raise ValueError('Nontraining field in percentile estimation')
        image,mask,pitch = study_field(f,Path(self.config['data_root']))
        ids = methods.sample_indices(mask,'study',int(f[1:])+self.d['seed_offset'])
        return image,mask,pitch,ids

    def distribution(self,g,task,directory):
        parts = {k:[] for k in self.blocks}
        coords = {}
        for f in self.training[g]:
            _,_,_,ids = self.samples(g,f)
            coords[f] = ids.tolist()
            for k,c in self.contrast(f).items():
                parts[k].append(c.ravel()[ids])
        if digest(coords)!=self.plan['inputs'][g]['receipt']['coordinate_digest']:
            raise ValueError('Ranks require the exact same training coordinates')
        arrays = {k:np.sort(np.concatenate(v)) for k,v in parts.items()}
        np.savez(directory/'distributions.npz',**arrays)
        return dict(training=self.training[g],coordinates=digest(coords),size=len(arrays['middle']))

    def gates(self,g,f,directory):
        folder,receipt = self.ranks[g,'training']
        if receipt['training']!=self.training[g]:
            raise ValueError('Changed percentile source')
        contrasts = self.contrast(f)
        result = {}
        with np.load(folder/'distributions.npz',allow_pickle=False) as distributions:
            for arm in ('gate','adjacent'):
                w = feature.weighting(arm,f,contrasts,distributions)
                if not np.isfinite(w).all() or w.min()<0 or w.max()>1 or np.ptp(w)<=0:
                    raise ValueError('Invalid or constant spatial gate')
                np.save(directory/(arm+'.npy'),w,allow_pickle=False)
                result[arm] = dict(mean=float(w.mean()),std=float(w.std()),
                                   equal_half=float(np.count_nonzero(w==.5)/w.size))
        return result

    def weights(self,g,f,arm):
        if arm=='uniform':
            return .5
        name = 'gate' if arm=='shuffled' else arm
        w = np.load(self.weights_by_field[g,f][0]/(name+'.npy'),allow_pickle=False,mmap_mode='r')
        return contour_decisions.shuffled(w,f) if arm=='shuffled' else w

    def training_rows(self,g,f,arm):
        image,mask,pitch,ids = self.samples(g,f)
        raw = self.grids(f,image,layers(arm))
        w = self.weights(g,f,arm)
        a,b = [encoder.sample_features(raw[k],image.shape,ids) for k in layers(arm)]
        learned = feature.fuse(a,b,w if np.isscalar(w) else w.ravel()[ids,None])
        rows = np.column_stack((native_rows(image,pitch,ids),learned))
        if rows.shape!=(len(ids),methods.features_dim('W+E','study')):
            raise ValueError('Native feature width changed')
        return rows,mask.ravel()[ids].astype(int),ids

    def fit(self,g,arm,directory):
        parts,coords = [],{}
        for f in self.training[g]:
            x,y,ids = self.training_rows(g,f,arm)
            parts.append((x,y))
            coords[f] = ids.tolist()
        if digest(coords)!=self.ranks[g,'training'][1]['coordinates']:
            raise ValueError('Training samples differ across arms')
        model = methods.fit(parts,'W+E')
        if model.head.n_iter_[0]>=model.head.max_iter:
            raise ValueError('Unconverged logistic head')
        path = directory/'state.npz'
        model_state.save_fitted(path,model)
        return dict(training=self.training[g],coordinate_digest=digest(coords),
                    held=self.folds[g],fitted_state_hash=sha256(path),iterations=int(model.head.n_iter_[0]))

    def model(self,g,arm):
        if arm=='final':
            receipt = self.plan['inputs'][g]['receipt']
            path = archive(ROOT/'.nomad'/self.d['study'],receipt['fitted_state_hash'])
        elif arm=='middle':
            loc,receipt = self.archive['fit',g,arm]
            path = loc/'state.npz'
        else:
            loc,receipt = self.fits[g,arm]
            path = loc/'state.npz'
        if (sha256(path)!=receipt['fitted_state_hash']
                or receipt['coordinate_digest']!=self.ranks[g,'training'][1]['coordinates']):
            raise ValueError('Unmatched projection model')
        return model_state.load_fitted(path,'study'),receipt

    def scores(self,g,f,arm,model):
        image,pitch = trial_measure.clean(self.config,f)
        if arm in self.expected:
            tokens = self.grids(f,image,[arm])[arm]
            return encoder.predict_from_tokens(tokens,image,pitch,model)
        raw = self.grids(f,image,layers(arm))
        w = self.weights(g,f,arm)
        return fused_scores(model,image,pitch,raw,w,layers(arm)[1])

    def calibrate(self,g,arm,directory):
        model,record = self.model(g,arm)
        scores,masks,errors = {},{},{}
        for f in self.training[g]:
            print('    Training calibration',arm,f,flush=True)
            scores[f] = self.scores(g,f,arm,model)
            masks[f] = study_field(f,Path(self.config['data_root']))[1]
            if arm not in self.expected:
                x,_,ids = self.training_rows(g,f,arm)
                direct = model.head.decision_function(model.scaler.transform(x))
                predicted = scores[f].ravel()[ids]
                errors[f] = float(np.max(np.abs(direct-predicted)))
                if not np.allclose(direct,predicted,atol=2e-5,rtol=2e-5):
                    raise ValueError('Native fusion and the sampled feature path disagree')
        anchor = self.recipe['anchor']
        target = None if arm==anchor else self.anchor[g,anchor][1]['target']
        result = feature.sweep(scores,masks,target)
        if arm in self.expected and result['original']['threshold']!=record['threshold']:
            raise ValueError('Original calibration did not reproduce on '+arm)
        return dict(result,fitted_state_hash=record['fitted_state_hash'],projection_max_error=errors,
                    coordinate_digest=record['coordinate_digest'])

    def prepare(self,trial):
        self.expected = dict(middle='middle',final='parent')
        self.blocks = [*depth_features.BLOCKS,'final']
        if [*depth_features.BLOCKS.values(),depth_features.FINAL]!=self.recipe['blocks']:
            raise ValueError('Changed block identity')
        base = self.plan['design'].get('repeat_of',self.d['source_trial'])
        self.inputs = matrix_trial.committed(base,{'feature'})
        self.contrasts = trial.stage('contrast',self.jobs,self.features)
        self.ranks = trial.stage('percentiles',[(g,'training') for g in self.folds],self.distribution)
        self.weights_by_field = trial.stage('gate',[(g,f) for g in self.folds for _,f in self.jobs],self.gates)
        jobs = [(g,a) for g in self.folds for a in self.d['arms']]
        self.fits = trial.stage('fit',[(g,a) for g,a in jobs if a not in self.expected],self.fit)
        anchor = self.recipe['anchor']
        self.anchor = trial.stage('anchor',[(g,anchor) for g in self.folds],self.calibrate)
        self.cal = dict(self.anchor)
        self.cal.update(trial.stage('calibrate',[(g,a) for g,a in jobs if a!=anchor],self.calibrate))
        return {g:dict(arms={a:self.cal[g,a][1] for a in self.d['arms']},
                       percentiles=self.ranks[g,'training'][1],
                       gates={f:self.weights_by_field[g,f][1] for _,f in self.jobs}) for g in self.folds}

    def predict(self,g,f,directory):
        image,pitch = trial_measure.clean(self.config,f)
        thresholds,matched = {},{}
        for a in self.d['arms']:
            model,record = self.model(g,a)
            r = self.cal[g,a][1]
            if f in r['training'] or r['fitted_state_hash']!=record['fitted_state_hash']:
                raise ValueError('Wrong fold or fit for held-out projection')
            values = self.scores(g,f,a,model)
            if a in self.expected:
                previous = self.archive['predict',g,a+'-'+f][0]/'score.npy' if a=='middle' else (
                           self.archive['reference',g,f][0]/'parent.npy')
                if not np.array_equal(values,np.load(previous,allow_pickle=False)):
                    raise ValueError('Single-block logits changed')
            trial_measure.seal(directory,a,image,pitch,values)
            thresholds[a] = r['original']['threshold']
            matched[a] = r['matched']['threshold']
        return dict(thresholds=thresholds,matched=matched)
