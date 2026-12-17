"""Verify and measure all sealed outputs of an interrupted site comparison on separate grids."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sqlite3

from threadpoolctl import threadpool_limits

from . import (attempt_usage, course_trial, matrix_trial, paired_grids, specificity_design,
               specificity_trial, trial_control, trial_measure)
from .data import GROUPS, MARKED
from .five_trial import GRIDS, key
from .trial_control import PRIVATE, PUBLIC, Trial, digest, read, slug, source


def inspect(root,parent):
    d = specificity_design.design(root,parent)
    name = d['proposal']
    old = PUBLIC/name
    reg = read(old/'registration.json')
    job = read(root/'specificity'/parent/'job.json')
    if (d!=read(old/'design.json') or d!=reg['design'] or (old/'results.json').exists()
            or job['registration']!=digest(reg) or reg['protocol']!=source(old/'protocol.md')
            or any(source(Path(__file__).with_name(k))!=h for k,h in reg['sources'].items())):
        raise ValueError('Only an unchanged, unreleased source comparison can be remeasured')
    trial = Trial(name,reg)
    arm = d['primary']
    targets = [(g,f) for g,v in reg['inputs'].items() for f in v['test']]
    expected = {('sample',g,f) for g,v in reg['inputs'].items() for f in v['train']}
    expected.update((phase,g,arm) for phase in ('fit','calibrate') for g in GROUPS)
    expected.update(('predict',g,arm+'-'+f) for g,f in targets)
    expected.update(('evaluate',g,f) for g,f in targets)
    db = sqlite3.connect((PRIVATE/name/'ledger.sqlite').as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN')
        study = db.execute('SELECT * FROM study').fetchone()
        pair = key(arm,'original')+' vs '+key('archive','original')
        if (json.loads(study['manifest'])!=reg or study['state']!='blocked' or study['reason']!=repr(pair)):
            raise ValueError('Outside the grid-assessment defect')
        records = {(row['phase'],row['fold'],row['method']):trial.validated(row)
                   for row in db.execute('SELECT * FROM jobs')}
        if set(records)!=expected:
            raise ValueError('The original ledger must have committed every stage')
        hashes = {r['key']:r['artifact_hash'] for r in db.execute('SELECT * FROM jobs')}
        cost = attempt_usage.totals(db,trial.root,study['manifest_hash'])
    finally:
        db.close()
    for g,f in targets:
        pred = records['predict',g,arm+'-'+f][1]
        cal = records['calibrate',g,arm][1]
        fit = records['fit',g,arm][1]
        measured = records['evaluate',g,f][1]
        if (pred['thresholds']!=cal['thresholds'] or pred['fitted_state_hash']!=fit['fitted_state_hash']
                or cal['fitted_state_hash']!=fit['fitted_state_hash'] or fit['fold']!=g
                or any(measured['thresholds'][key(arm,k)]!=pred['thresholds'][k] for k in GRIDS)
                or pair in measured['assessment']['losses']
                or any(key(arm,'overlap')+' vs '+key(k,'overlap') not in measured['assessment']['losses']
                       for k in d['required'])):
            raise ValueError('Missing original measurements or incompatible failure')
    proof = dict(prior=job,missing=pair,receipts=hashes,cost=cost,
                 stopped=datetime.fromtimestamp(study['updated'],timezone.utc).isoformat())
    return reg,proof,records


def design(reg,proof):
    d = reg['design']
    return dict(d,proposal=slug(d['proposal']+'-grids'),measure_from=d['proposal'],
                measurement=digest(proof),limits=dict(d['limits'],max_fits=0))


def actual(root,parent):
    """Return the active measurement and keep the original signed training identity."""
    folder = root/'specificity'/parent
    job = read(folder/'job.json')
    d = specificity_design.design(root,parent)
    path = folder/'measurement.json'
    if path.is_file():
        new = read(path)
        proof = read(PUBLIC/slug(new['name'])/'provenance.json')
        old = read(PUBLIC/slug(job['name'])/'registration.json')
        if (proof['prior']!=job or new['prior']!=job or d!=old['design'] or job['registration']!=digest(old)
                or new['proof']!=digest(proof)):
            raise ValueError('Broken registration chain')
        job,d = new,design(old,proof)
    if d['proposal']!=job['name']:
        raise ValueError('Wrong site comparison')
    return job,d


class Measurement:
    def __init__(self,active,records):
        self.active,self.records = active,records
        self.d = active.design
        self.data = specificity_trial.Inputs(self.d['implementation'])
        self.parent = matrix_trial.committed(self.d['implementation'],{'predict'})
        self.loss = matrix_trial.committed(self.d['source_trial'],{'predict'})
        self.arm = self.d['primary']

    def carry(self,phase,g,k,directory):
        folder,r = self.records[phase,g,k]
        # A new ledger owns its complete copy, so later readers never need permission to open a blocked trial.
        for path in folder.iterdir():
            if not path.is_file() or path.is_symlink():
                raise ValueError('Unsupported source product')
            shutil.copyfile(path,directory/path.name)
        if trial_control.files(folder)!=trial_control.files(directory):
            raise ValueError('Changed imported product')
        return r

    def evaluate(self,g,task,directory):
        grid,f = task.split('-')
        maps = {self.arm:self.predictions[g,self.arm+'-'+f]}
        for arm in self.d['required']:
            old = 'penalty' if arm=='centerline' else arm
            store = self.parent if arm in ('archive','linear') else self.loss
            maps[arm] = store['predict',g,old+'-'+f]
        prior = self.records['evaluate',g,f][1]
        baseline = {key(arm,grid):prior['scores'][key(arm,grid)]['whole'] for arm in maps}
        v = paired_grids.evaluate(self.data.config,f,directory,grid,self.arm,self.d['required'],maps,baseline)
        for arm in maps:
            a = key(arm,grid)
            if any(v[k][a]!=prior[k][a] for k in ('scores','thresholds','extra')):
                raise ValueError('Remeasurement changed the original field evidence')
        return v

    def run(self):
        active = self.active
        samples = [(g,f) for g,v in self.data.folds.items() for f in v['train']]
        fields = [(g,f) for g,v in self.data.folds.items() for f in v['test']]
        copies = active.stage('sample',samples,lambda *args:self.carry('sample',*args))
        sites = {}
        for (_,f),(_,r) in copies.items():
            if sites.setdefault(f,r)!=r:
                raise ValueError('Inconsistent support across folds')
        self.predictions = active.stage('predict',[(g,self.arm+'-'+f) for g,f in fields],
                                        lambda *args:self.carry('predict',*args))
        measured = active.stage('evaluate',[(g,k+'-'+f) for g,f in fields for k in GRIDS],self.evaluate)
        entries,scores = {},{}
        for grid in GRIDS:
            rows = {f:measured[g,grid+'-'+f][1] for g,f in fields}
            scores[grid] = paired_grids.summarize(rows,grid,self.arm,self.d['required'],entries)
        lengths = {k:specificity_trial.omissions(entries,k) for k in GRIDS}
        gains = {k:r['estimate']['delta']['dice'] for k,r in scores['overlap'].items()}
        fits = {g:dict(self.records['fit',g,self.arm][1],
                       calibration=self.records['calibrate',g,self.arm][1]) for g in GROUPS}
        if set(entries)!=set(MARKED) or set(gains)!=set(active.registration['controls']):
            raise ValueError('Incomplete original or overlap comparison')
        return dict(candidate=key(self.arm,'overlap'),control=key(self.d['control'],'overlap'),
                    reference='overlap-archive',comparisons=scores['overlap'],original_grid=scores['original'],
                    mask_gain=gains['overlap-archive']>0,prediction_met=min(gains.values())>0,
                    centerline_specific=lengths['overlap']['region_mean']<0,omissions=lengths,samples=sites,
                    fields=entries,fits=fits)


def run(name,action):
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    old,proof,records = inspect(root,d['implementation'])
    if d!=design(old,proof) or name!=d['proposal'] or proof!=read(folder/'provenance.json'):
        raise ValueError('Changed grid recovery provenance')
    sources = dict(old['sources'])
    for f in (__file__,paired_grids.__file__,trial_measure.__file__,course_trial.__file__,attempt_usage.__file__):
        sources[Path(f).name] = source(f)
    reg = dict(old,design=d,protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
               sources=sources,original=digest(old),imported_cost=proof['cost'])
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,lambda active:Measurement(active,records).run())
