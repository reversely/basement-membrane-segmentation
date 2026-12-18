"""Count-matched foreground supervision on the five original lung partitions."""
from contextlib import nullcontext
from pathlib import Path
from statistics import mean

import numpy as np
from threadpoolctl import threadpool_limits

from . import (course_trial, encoder, five_trial, fixed_coding, geometry, head_models, loss_fitting,
               loss_inputs, loss_transport, loss_trial, matrix_trial, methods, specificity_design,
               tensor_boundary, trial_control, trial_measure)
from .data import GROUPS, MARKED, study_field
from .five_trial import GRIDS, key
from .ledger import digest_bytes
from .trial_control import PUBLIC, digest, read, slug, source


def support(field,mask,offset):
    painted = np.flatnonzero(mask)
    center = np.flatnonzero(geometry.thin(mask))
    if (len(painted)!=MARKED[field]['drawing']['painted_pixels'] or not len(center)
            or not np.all(mask.ravel()[center])):
        raise ValueError('Drawing or training skeleton changed')
    seed = int(field[1:])+offset
    rng = np.random.Generator(np.random.PCG64(seed))
    positions = np.sort(rng.choice(painted,size=len(center),replace=False))
    if np.any(np.diff(positions)<=0) or not np.all(mask.ravel()[positions]):
        raise ValueError('Only distinct painted training sites are eligible')
    return positions,dict(seed=seed,count=len(center),population=len(painted),
        shared=len(np.intersect1d(positions,center,assume_unique=True)),digest=digest_bytes(positions.tobytes()),
        centerline=digest_bytes(center.tobytes()))


class Inputs(loss_inputs.Inputs):
    def training_field(self,g,f):
        if f not in self.folds[g]['train'] or MARKED[f]['group']==g:
            raise ValueError('Only training drawings may supply supervision')
        return study_field(f,Path(self.config['data_root']))

    def sample(self,g,f,directory):
        _,mask,_ = self.training_field(g,f)
        positions,record = support(f,mask,self.design['seed_offset'])
        np.save(directory/'positions.npy',positions,allow_pickle=False)
        return record

    def drawing(self,group,field):
        image,mask,pitch = self.training_field(group,field)
        path,r = self.samples[group,field]
        idx = np.load(path/'positions.npy',allow_pickle=False)
        if len(idx)!=r['count'] or digest_bytes(idx.tobytes())!=r['digest'] or not np.all(mask.ravel()[idx]):
            raise ValueError('Inconsistent foreground sample')
        ids = methods.sample_indices(mask,'study',int(field[1:])+self.design['seed_offset'])
        native = methods._native(image,pitch,'W')
        tokens,h = self.features(field,image)
        def rows(i):
            return np.column_stack((native.reshape(-1,native.shape[-1])[i],encoder.sample_features(tokens,image.shape,i)))
        return rows(ids),mask.ravel()[ids],ids,h,rows(idx),idx

    def training(self,group):
        batch,scaler,model,details = super().training(group)
        old = self.original[group]
        for k in ('feature_hashes','coordinate_digest','train_fields','validation_fields'):
            if details[k]!=old[k]:
                raise ValueError('Changed source '+k)
        for k,h in details['training_hashes'].items():
            if k!='skeleton' and h!=old['training_hashes'][k]:
                raise ValueError('Only the penalty support can change')
        for f,r in details['training'].items():
            s = self.samples[group,f][1]
            if (old['training'][f]!=dict(count=s['count'],digest=s['centerline'])
                    or r!=dict(count=s['count'],digest=s['digest'])):
                raise ValueError('Unmatched training counts or positions')
        return batch,scaler,model,details


def omissions(fields,grid):
    """The registered effect here is centerline minus foreground, in nm."""
    changes = {f:r['extra'][key('centerline',grid)]-r['extra'][key('foreground',grid)] for f,r in fields.items()}
    if set(changes)!=set(MARKED):
        raise ValueError('Every annotated field must contribute')
    regions = {g:mean(z for f,z in changes.items() if MARKED[f]['group']==g) for g in GROUPS}
    return dict(fields=changes,regions=regions,field_mean=mean(changes.values()),region_mean=mean(regions.values()),
                without={g:mean(z for h,z in regions.items() if g!=h) for g in GROUPS})


class Comparison:
    def __init__(self,active,data,patch):
        self.active,self.data,self.patch = active,data,patch
        self.d = active.design
        self.scorer = five_trial.Comparison(data.design,data.root,data.config,data.b)
        self.base = matrix_trial.committed(self.d['implementation'],{'predict'})
        self.loss = matrix_trial.committed(self.d['source_trial'],{'predict'})
        self.outcome = read(PUBLIC/self.d['source_trial']/'results.json')['results']
        self.data.original = {g:self.outcome['fits'][g]['penalty'] for g in GROUPS}

    def fit(self,g,arm,directory):
        r = loss_fitting.train_one(self.data,self.d,self.active,'penalty',g,directory,self.invoke,self.patch)
        target,wire = directory/'state.npz',directory/'wire.npz'
        target.rename(wire)
        template,_ = self.data.parent(g)
        restored = loss_transport.decode(head_models.load(wire),template)
        np.savez_compressed(target,**restored)
        final = head_models.load(target)
        if any(final[k].strides!=v.strides or final[k].tobytes()!=v.tobytes() for k,v in restored.items()):
            raise ValueError('Unfaithful parameter transport')
        return dict(r,sites=arm,wire=r['fitted_state_hash'],fitted_state_hash=encoder.sha256(target))

    def calibrate(self,g,arm,directory):
        return self.scorer.calibrate(g,self.data.arm,directory)

    def predict(self,g,method,directory):
        arm,f = method.split('-')
        if arm!=self.d['primary']:
            raise ValueError('Unexpected arm')
        return self.scorer.predict(g,self.data.arm+'-'+f,directory)

    def evaluate(self,g,f,directory):
        maps = {}
        original = self.outcome['fields'][f]
        for arm in self.d['required']+self.d['arms']:
            method = ('penalty' if arm=='centerline' else arm)+'-'+f
            if arm==self.d['primary']:
                path,r = self.predictions[g,method]
            else:
                jobs = self.base if arm in ('archive','linear') else self.loss
                path,r = jobs['predict',g,method]
            for grid in GRIDS:
                maps[key(arm,grid)] = path,grid,r['thresholds'][grid]
        ref = self.data.b['results']['fields'][f]
        expected = {'original-archive':ref['parent'],'overlap-archive':ref['changed']}
        record = trial_measure.evaluate(self.data.config,f,directory,maps,key(self.d['primary'],'overlap'),
                                        expected,course_trial.longest_missed)
        for arm in self.d['required']:
            for grid in GRIDS:
                a,b = key(arm,grid),key('penalty' if arm=='centerline' else arm,grid)
                if (record['scores'][a]['whole']!=original['metrics'][b]['whole']
                        or any(record[k][a]!=original[k][b] for k in ('thresholds','extra'))):
                    raise ValueError('Changed comparator prediction, threshold or omission')
        return record

    def run(self):
        active,data = self.active,self.data
        sample = [(g,f) for g in GROUPS for f in data.folds[g]['train']]
        data.samples = active.stage('sample',sample,data.sample)
        samples = {}
        for (_,f),(_,s) in data.samples.items():
            if samples.setdefault(f,s)!=s:
                raise ValueError('Sampling depends on the held-out group')
        arm = self.d['primary']
        jobs = [(g,arm) for g in GROUPS]
        if len(jobs)!=self.d['limits']['max_fits'] or set(samples)!=set(MARKED):
            raise ValueError('Incomplete site comparison')
        need = len(jobs)-sum(r['state']=='committed' for r in active.ledger.rows('fit'))
        with (tensor_boundary.provision(need) if need and not active.replay else nullcontext()) as invoke:
            self.invoke = invoke
            fits = active.stage('fit',jobs,self.fit)
        for (g,a),(path,r) in fits.items():
            old = data.original[g]
            if (r['sites']!=a or r['fold']!=g or r['fitted_state_hash']!=encoder.sha256(path/'state.npz')
                    or any(r[k]!=old[k] for k in ('source','revision','variant','seed','initialization',
                                                 'permutations','iterations','objective_arm'))):
                raise ValueError('Mismatch in the matched training procedure')
        self.scorer.fits = {(g,data.arm):fits[g,arm] for g in GROUPS}
        cal = active.stage('calibrate',jobs,self.calibrate)
        self.scorer.calibration = {(g,data.arm):cal[g,arm] for g in GROUPS}
        fields = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
        self.predictions = active.stage('predict',[(g,arm+'-'+f) for g,f in fields],self.predict)
        records = active.stage('evaluate',fields,self.evaluate)
        rows = {f:r for (_,f),(_,r) in records.items()}
        a = key(arm,'overlap')
        scores = trial_measure.summarize(rows,'all',a,[k for k in next(iter(rows.values()))['scores'] if k!=a])
        second = trial_measure.summarize(rows,'all',key(arm,'original'),[key(c,'original') for c in self.d['required']])
        lengths = {grid:omissions(rows,grid) for grid in GRIDS}
        gains = {k:scores[k]['estimate']['delta']['dice'] for k in active.registration['controls']}
        print('Overlap Dice changes',gains,'centerline minus foreground (nm)',lengths['overlap']['region_mean'],flush=True)
        return dict(candidate=a,control=key(self.d['control'],'overlap'),reference='overlap-archive',
            comparisons=scores,original_grid=second,mask_gain=gains['overlap-archive']>0,
            prediction_met=min(gains.values())>0,centerline_specific=lengths['overlap']['region_mean']<0,
            omissions=lengths,samples=samples,fields={f:trial_measure.field_report(r) for f,r in rows.items()},
            fits={g:dict(fits[g,arm][1],calibration=cal[g,arm][1]) for g in GROUPS})


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    prev = read(PUBLIC/slug(d['source_trial'])/'registration.json')
    original = prev['design'].get('decode_from',d['source_trial'])
    reg,assignment,repo = loss_trial.setup(original)
    if (d!=specificity_design.design(root,d['implementation']) or name!=d['proposal'] or root!=repo
            or reg!=read(PUBLIC/original/'registration.json') or prev['design']['revision']!=d['revision']
            or loss_fitting.recipe(d)!=prev['recipe'] or prev['inputs']!=reg['inputs']
            or any(source(Path(__file__).with_name(k))!=h for k,h in prev['sources'].items())):
        raise ValueError('Changed training, source code or investigator assignment')
    sources = dict(prev['sources'])
    for f in (__file__,specificity_design.__file__,loss_transport.__file__,methods.__file__,encoder.__file__,
              course_trial.__file__,fixed_coding.__file__):
        sources[Path(f).name] = source(f)
    registration = dict(design=d,controller=source(trial_control.__file__),protocol=source(folder/'protocol.md'),
        parent=digest(prev),inputs=reg['inputs'],sources=sources,recipe=reg['recipe'],
        controls=[key(a,'overlap') for a in d['required']])
    def execute(active):
        data = Inputs(d['implementation'])
        if data.folds!=reg['inputs'] or not data.head or data.arm!=d['recipe']['activation']:
            raise ValueError('Changed inputs')
        patch = read(root/'implementations'/d['implementation']/'submission.json')['patch']
        with fixed_coding.store_for(root,assignment) as (store,scope):
            for alias in fixed_coding.aliases(assignment).values():
                job = scope+'-objective/penalty/'+alias
                if store.fit_source(job)!=patch:
                    raise ValueError('Unexpected objective revision')
        return Comparison(active,data,patch).run()
    with threadpool_limits(limits=2,user_api='blas'):
        loss_fitting.NumericTrial(name,registration).perform(action,execute)
