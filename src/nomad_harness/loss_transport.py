"""Decode the required C-order worker wire format into the fitted model's own parameter layout."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

import numpy as np
from threadpoolctl import threadpool_limits

from . import (fixed_coding, head_models, loss_inputs, loss_trial, matrix_trial, role_dispatch,
               role_numeric, trial_measure)
from .comparisons import compare
from .data import GROUPS
from .encoder import sha256
from .five_trial import GRIDS, key
from .trial_control import PRIVATE, PUBLIC, Trial, digest, read, slug, source


def decode(arrays,reference):
    """The template supplies dtype, shape and strides only. Each value comes from the numeric worker."""
    if set(arrays)!=set(reference) or set(reference)!=set(head_models.SHAPES):
        raise ValueError('Incomplete head parameters')
    state = {}
    for k,template in reference.items():
        value = arrays[k]
        if (value.dtype!=template.dtype or value.shape!=template.shape or not np.isfinite(value).all()
                or not value.flags.c_contiguous or not (template.flags.c_contiguous or template.flags.f_contiguous)):
            raise ValueError('Incompatible parameter schema')
        restored = np.empty_like(template,order='K')
        np.copyto(restored,value,casting='no')
        if restored.strides!=template.strides or restored.tobytes()!=value.tobytes():
            raise ValueError('Head decoding changed parameters or strides')
        state[k] = restored
    return state


def inspect(name,prior):
    """Accept only a blocked validation control with all scoped fits committed and no evaluation."""
    trial = Trial(name,prior)
    d = prior['design']
    if d['factor']!='head' or (PUBLIC/name/'results.json').exists():
        raise ValueError('Only a blocked unreleased neural comparison can be decoded')
    db = sqlite3.connect((PRIVATE/name/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN')
        study = db.execute('SELECT * FROM study').fetchone()
        blocked = db.execute("SELECT * FROM jobs WHERE state='blocked'").fetchall()
        if (study['state']!='blocked' or json.loads(study['manifest'])!=prior or len(blocked)!=1
                or blocked[0]['phase']!='predict' or db.execute("SELECT 1 FROM jobs WHERE phase='evaluate'").fetchone()):
            raise ValueError('Expected one blocked prediction before any evaluation')
        failed = blocked[0]
        arm,field = failed['method'].split('-')
        if arm!=d['control'] or failed['attempt']!=d['limits']['max_attempts']:
            raise ValueError('No exhausted matched control')
        fits = {(r['fold'],r['method']):trial.validated(r)
                for r in db.execute("SELECT * FROM jobs WHERE phase='fit'")}
        match = db.execute("SELECT * FROM jobs WHERE phase='calibrate' AND fold=? AND method=?",
                           (failed['fold'],arm)).fetchone()
        thresholds = trial.validated(match)[1]['thresholds']
        events = [json.loads(r[0]) for r in db.execute("SELECT detail FROM events WHERE kind='cost'")]
        cpu = sum(json.loads(r[0])['cpu'] for r in db.execute("SELECT detail FROM events WHERE kind='isolated_cpu'"))
    finally:
        db.close()
    if set(fits)!={(g,a) for g in GROUPS for a in d['arms']}:
        raise ValueError('Incomplete committed fit stage')
    old = matrix_trial.committed(d['source_trial'],{'fit','predict'})
    group = failed['fold']
    head = fits[group,arm][1]['variant']
    target,receipt = old['predict',group,head+'-'+field]
    if receipt['thresholds']!=thresholds:
        raise ValueError('A threshold mismatch is outside the layout repair')
    attempts = []
    for number in range(1,failed['attempt']+1):
        path = trial.root/'work'/failed['key']/str(number)/'artifacts'
        diff = {}
        for grid in GRIDS:
            a,b = [np.load(p/(grid+'.npy'),allow_pickle=False) for p in (target,path)]
            if a.dtype!=b.dtype or a.shape!=b.shape or not np.isfinite(b).all():
                raise ValueError('Invalid original failure evidence')
            diff[grid] = dict(differing=int(np.count_nonzero(a!=b)),max_absolute=float(np.max(np.abs(a-b))),
                              reference=sha256(target/(grid+'.npy')),attempt=sha256(path/(grid+'.npy')))
        if not any(x['differing'] for x in diff.values()):
            raise ValueError('No reproducibility failure')
        attempts.append(diff)
    layouts = {}
    for (g,a),(path,r) in fits.items():
        original = old['fit',g,head]
        template = head_models.load(original[0]/'state.npz')
        arrays = head_models.load(path/'state.npz')
        decoded = decode(arrays,template)
        changed = {k:dict(wire=list(arrays[k].strides),model=list(t.strides))
                   for k,t in template.items() if arrays[k].strides!=t.strides}
        if (not changed or sha256(path/'state.npz')!=r['fitted_state_hash'] or r['variant']!=head
                or r['objective_arm']!=a or r['fold']!=g or r['revision']!=d['revision']
                or r['training_hashes']!=fits[g,d['control']][1]['training_hashes']
                or (a==d['control'] and any(decoded[k].tobytes()!=t.tobytes() for k,t in template.items()))):
            raise ValueError('Unsupported model discrepancy')
        layouts.setdefault(g,{})[a] = dict(wire=r['fitted_state_hash'],receipt=digest(r),
                          template=original[1]['fitted_state_hash'],changed=changed)
    proof = dict(registration=digest(prior),layouts=layouts,field=field,fold=group,failed=attempts,
                 stopped=datetime.fromtimestamp(study['updated'],timezone.utc).isoformat(),
                 cpu_seconds=cpu+sum(e['cpu'] for e in events),elapsed_seconds=sum(e['elapsed'] for e in events))
    return proof,fits


def design(d,proof):
    return dict(d,proposal=slug(d['proposal']+'-layout'),decode_from=d['proposal'],
                transport=digest(proof),limits=dict(d['limits'],max_fits=0))


class Comparison(loss_trial.Comparison):
    def restore(self,g,arm,directory):
        path,receipt = self.imports[g,arm]
        template,ref = self.data.parent(g)
        arrays = head_models.load(path/'state.npz')
        model = decode(arrays,template)
        target = directory/'state.npz'
        np.savez_compressed(target,**model)
        actual = head_models.load(target)
        if any(actual[k].strides!=t.strides or actual[k].tobytes()!=arrays[k].tobytes() for k,t in template.items()):
            raise ValueError('Serialized state does not preserve layout and values')
        identity = sha256(target)
        if arm==self.d['control'] and identity!=ref['fitted_state_hash']:
            raise ValueError('Control failed full checkpoint reproduction')
        return dict(receipt,wire=receipt['fitted_state_hash'],fitted_state_hash=identity)

    def evaluate_states(self):
        active = self.trial
        jobs = sorted(self.imports)
        fits = active.stage('decode',jobs,self.restore)
        for arm,reader in self.scorers.items():
            reader.fits = {(g,self.data.arm):fits[g,arm] for g in GROUPS}
        cal = active.stage('calibrate',jobs,self.calibrate)
        for arm,reader in self.scorers.items():
            reader.calibration = {(g,self.data.arm):cal[g,arm] for g in GROUPS}
        cases = [(g,a+'-'+f) for g,f in self.jobs for a in self.arms]
        self.predictions = active.stage('predict',cases,self.predict)
        rows = active.stage('evaluate',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in rows.items()}
        primary = key(self.d['primary'],'overlap')
        comparisons = trial_measure.summarize(fields,'all',primary,
                            [k for k in next(iter(fields.values()))['scores'] if k!=primary])
        def masks(k):
            return {f:r['scores'][k]['whole'] for f,r in fields.items()}
        effects = {a:compare(masks(key(a,'original')),masks(key(a,'overlap')),GROUPS) for a in self.all_arms}
        gains = {k:comparisons[k]['estimate']['delta']['dice'] for k in active.registration['controls']}
        print('Training objective Dice changes',gains,flush=True)
        return dict(candidate=primary,control=key(self.d['control'],'overlap'),comparisons=comparisons,
            reference='overlap-archive',mask_gain=gains['overlap-archive']>0,prediction_met=min(gains.values())>0,
            grid_effects=effects,interactions={k:effects[self.d['primary']]['delta']['dice']-v['delta']['dice']
                                             for k,v in effects.items() if k!=self.d['primary']},
            fits={g:{a:dict(fits[g,a][1],calibration=cal[g,a][1]) for a in self.arms} for g in GROUPS},
            fields={f:trial_measure.field_report(r) for f,r in fields.items()})


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    old = slug(d['decode_from'])
    prior,assignment,root = loss_trial.setup(old)
    proof,fits = inspect(old,prior)
    if (prior!=read(PUBLIC/old/'registration.json') or proof!=read(folder/'transport.json')
            or d!=design(prior['design'],proof) or d['proposal']!=name):
        raise ValueError('Changed source trial or layout declaration')
    sources = dict(prior['sources'])
    for file in (__file__,loss_trial.__file__,role_numeric.__file__):
        sources[Path(file).name] = source(file)
    reg = dict(prior,design=d,sources=sources,protocol=source(folder/'protocol.md'),imported=digest(prior))
    def execute(active):
        inputs = loss_inputs.Inputs(d['source_trial'])
        if inputs.folds!=reg['inputs']:
            raise ValueError('Changed training fold, grid or original coordinates')
        with fixed_coding.store_for(root,assignment) as (store,scope):
            aliases = fixed_coding.aliases(assignment)
            for (g,a),(_,r) in fits.items():
                job = scope+'-objective/'+a+'/'+aliases[g]
                row = store.db.execute('SELECT state FROM fit_jobs WHERE id=?',(job,)).fetchone()
                if (not row or row['state']!='committed' or r['source']!=digest(store.fit_source(job))
                        or role_dispatch.read_parts(store,job)['model']!=r):
                    raise ValueError('Prior training receipt does not reproduce')
            work = Comparison(active,inputs,store,assignment)
            work.imports = fits
            return work.evaluate_states()
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,execute)
