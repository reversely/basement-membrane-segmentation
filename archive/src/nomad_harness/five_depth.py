"""Five-region transformer readouts with paired final-layer verification at both strides."""
from pathlib import Path
import sqlite3

import numpy as np
from threadpoolctl import threadpool_limits

from . import (course_trial, depth_features, depth_trial, encoder, five_models, five_trial, grid_features,
               map_evidence, methods, metrics, model_state, proposals, trial_control, trial_measure)
from .comparisons import compare
from .data import GROUPS, MARKED, ROOT, study_field
from .five_trial import GRIDS, key
from .trial_control import PRIVATE, PUBLIC, Trial, digest, read, slug, source


def source_cache(name):
    """Retrieve only verified label-free maps at their original origins."""
    registration = read(PUBLIC/name/'registration.json')
    if registration['sources']['depth_features.py']!=source(depth_features.__file__):
        raise ValueError('Depth extraction method changed')
    trial = Trial(name,registration)
    db = sqlite3.connect((PRIVATE/name/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        return {r['method']:trial.validated(r) for r in db.execute("SELECT * FROM jobs WHERE phase='feature'")}
    finally:
        db.close()


def run(name,action):
    d,root,config,benchmark,assignment = five_trial.setup(name)
    if (d['factor']!='depth' or set(d['arms'])!={'linear',*depth_features.BLOCKS}
            or d['primary']=='linear' or d['control']=='linear'):
        raise ValueError('Unregistered depth readout')
    prior = source_cache(d['source_trial'])
    config['encoder_checkpoint'] = read(ROOT/'.nomad'/slug(d['grid_study'])/'config.json')['encoder_checkpoint']
    files = [__file__,*(m.__file__ for m in (five_models,five_trial,depth_features,depth_trial,
            course_trial,grid_features,map_evidence,proposals,trial_measure))]
    reg = dict(design=d,controller=source(trial_control.__file__),protocol=source(PUBLIC/name/'protocol.md'),
               assignment=digest(assignment),reference=digest(benchmark),inputs=benchmark['plan']['folds'],
               encoder=digest(config['encoder_identity']),reused={f:r['hashes'] for f,(_,r) in prior.items()},
               sources={Path(f).name:source(f) for f in files})
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,Depth(d,root,config,benchmark,prior).run)


class Depth(five_trial.Comparison):
    def __init__(self,design,root,config,benchmark,prior):
        self.d,self.root,self.config,self.b = design,root,config,benchmark
        self.folds = benchmark['plan']['folds']
        self.arms,self.kind = design['arms'],design['factor']
        self.primary,self.control = design['primary'],design['control']
        self.jobs = [(g,f) for g,p in sorted(self.folds.items()) for f in p['test']]
        self.prior = prior

    def extract(self,group,field,directory):
        import torch
        image,_ = trial_measure.clean(self.config,field)
        spec = self.config['encoder_identity']
        checkpoint = Path(self.config['encoder_checkpoint'])
        if group!=MARKED[field]['group'] or encoder.identity(checkpoint,spec['checkpoint_sha256'])!=spec:
            raise ValueError('Mismatched identity at depth extraction')
        model = depth_features._load(str(checkpoint),spec['checkpoint_sha256'])
        base,final,hashes = five_models.features(self.config,field,image)
        prior = {}
        if field in self.prior:
            path,receipt = self.prior[field]
            if receipt['final_cache']!=hashes['original']:
                raise ValueError('Different reference tokens at shared origins')
            for arm in depth_features.BLOCKS:
                prior[arm],_ = depth_features.open_tokens(self.config,image,receipt['inputs']['search'],field,arm,path)
        origins = {k:i for i,k in enumerate(encoder.tile_origins(image.shape))}
        positions = grid_features.origins(image.shape,0,self.config['stride'])
        lookup = {k:i for i,k in enumerate(positions)}
        indices = [lookup[k] for k in origins]
        halo,core,tile = encoder.HALO,encoder.CORE,encoder.TILE
        padded = np.pad(image,((halo,halo+core),(halo,halo+core)),mode='reflect')
        start,stop = encoder.RECIPE['token_crop']
        width = tile//model.patch_size
        layers = [b-1 for b in (*depth_features.BLOCKS.values(),depth_features.FINAL)]
        views = {arm:np.lib.format.open_memmap(directory/(arm+'.npy'),mode='w+',shape=final.shape,dtype=final.dtype)
                 for arm in depth_features.BLOCKS}
        mean = torch.tensor([.485,.456,.406]).reshape(1,3,1,1)
        std = torch.tensor([.229,.224,.225]).reshape(1,3,1,1)
        reused = 0
        with torch.inference_mode():
            for i,(y,x) in enumerate(positions):
                if prior and (y,x) in origins:
                    j = origins[y,x]
                    if not np.array_equal(final[i],base[j]):
                        raise ValueError('Shared origin differs between grids')
                    for arm in prior:
                        views[arm][i] = prior[arm][j]
                    reused += 1
                else:
                    tile_data = padded[y:y+tile,x:x+tile]
                    pixels = torch.from_numpy(tile_data.copy()).float()[None,None]/255
                    blocks = model.get_intermediate_layers((pixels.expand(-1,3,-1,-1)-mean)/std,n=layers,norm=True)
                    for arm,array in zip((*depth_features.BLOCKS,'final'),blocks,strict=True):
                        if array.shape!=(1,width**2,encoder.CHANNELS) or not torch.isfinite(array).all():
                            raise ValueError('Invalid patch tensor')
                        patch = array.reshape(width,width,encoder.CHANNELS).permute(2,0,1)
                        crop = patch[:,start:stop,start:stop].numpy()
                        if arm=='final':
                            if not np.array_equal(crop,final[i]):
                                raise ValueError('Final block does not reproduce the paired overlap cache')
                        else:
                            views[arm][i] = crop
                if (i+1)%20==0 or i+1==len(positions):
                    print(f"  {field}  paired tiles {i+1}/{len(positions)}  reused {reused}",flush=True)
        for view in views.values():
            view.flush()
        return dict(field=field,indices=indices,reused=reused,encoded=len(positions)-reused,
                    baseline=hashes,hashes={a:encoder.sha256(directory/(a+'.npy')) for a in views})

    def read_tokens(self,field,arm):
        path,r = self.features[MARKED[field]['group'],field]
        tokens = np.load(path/(arm+'.npy'),mmap_mode='r',allow_pickle=False)
        return tokens[r['indices']],tokens,r['hashes'][arm]

    def fit(self,group,arm,directory):
        if arm=='linear':
            return super().fit(group,arm,directory)
        fp = self.folds[group]
        rows,coords,hashes = [],{},{}
        for field in fp['train']:
            print('  Sampling',arm,field,flush=True)
            image,truth,pitch = study_field(field,Path(self.config['data_root']))
            original,_,hashes[field] = self.read_tokens(field,arm)
            ids = methods.sample_indices(truth,'study',int(field[1:])+self.d['seed_offset'])
            coords[field] = ids.tolist()
            native = methods._native(image,pitch,'W')
            x = np.column_stack((native.reshape(-1,native.shape[-1])[ids],
                                 encoder.sample_features(original,image.shape,ids)))
            rows.append((x,truth.ravel()[ids].astype(int)))
            del native
        if digest(coords)!=fp['coordinate_digest']:
            raise ValueError('Changed fixed training coordinates')
        model = methods.fit(rows,'W+E')
        if model.head.n_iter_[0]>=model.head.max_iter:
            raise ValueError('The depth head did not converge')
        path = directory/'state.npz'
        model_state.save_fitted(path,model)
        return dict(variant=arm,fold=group,train_fields=fp['train'],validation_fields=fp['test'],
                    coordinate_digest=digest(coords),feature_hashes=hashes,iterations=int(model.head.n_iter_[0]),
                    block=depth_features.BLOCKS[arm],fitted_state_hash=encoder.sha256(path))

    def scores(self,group,arm,field,training):
        if arm=='linear':
            return super().scores(group,arm,field,training)
        path,receipt = self.fits[group,arm]
        if (encoder.sha256(path/'state.npz')!=receipt['fitted_state_hash'] or receipt['fold']!=group
                or receipt['variant']!=arm or field not in receipt['train_fields' if training else 'validation_fields']):
            raise ValueError('Wrong model or field role')
        model = self.model(arm,path)
        image,pitch = trial_measure.clean(self.config,field)
        original,dense,h = self.read_tokens(field,arm)
        if training and receipt['feature_hashes'][field]!=h:
            raise ValueError('Changed block input')
        maps = dict(original=encoder.predict_from_tokens(original,image,pitch,model),
                    overlap=grid_features.predict(model,image,pitch,dense,stride=self.config['stride']))
        return maps,dict(block=depth_features.BLOCKS[arm],tokens=h)

    def run(self,trial):
        self.features = trial.stage('feature',self.jobs,self.extract)
        self.fits = trial.stage('fit',[(g,a) for g in GROUPS for a in self.arms],self.fit)
        self.calibration = trial.stage('calibrate',list(self.fits),self.calibrate)
        jobs = [(g,a+'-'+f) for g,f in self.jobs for a in ['archive',*self.arms]]
        self.predictions = trial.stage('predict',jobs,self.predict)
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        primary = key(self.primary,'overlap')
        comparators = [k for k in next(iter(fields.values()))['scores'] if k!=primary]
        comparisons = trial_measure.summarize(fields,self.d['search'],primary,comparators)
        def masks(k):
            return {f:r['scores'][k]['whole'] for f,r in fields.items()}
        effects = {arm:compare(masks(key(arm,'original')),masks(key(arm,'overlap')),GROUPS)
                   for arm in ['archive',*self.arms]}
        interactions = {arm:effects[self.primary]['delta']['dice']-effects[arm]['delta']['dice']
                        for arm in effects if arm!=self.primary}
        gains = {arm:comparisons[key(arm,'overlap')]['estimate']['delta']['dice']
                 for arm in effects if arm!=self.primary}
        print('Five-region Dice changes',gains,flush=True)
        return dict(candidate=primary,control=key(self.control,'overlap'),comparisons=comparisons,
                    grid_effects=effects,interactions=interactions,reference='overlap-archive',
                    mask_gain=gains['archive']>0,prediction_met=min(gains.values())>0,
                    fits={g:{a:dict(self.fits[g,a][1],calibration=self.calibration[g,a][1]) for a in self.arms}
                          for g in GROUPS},fields={f:trial_measure.field_report(r) for f,r in fields.items()})
