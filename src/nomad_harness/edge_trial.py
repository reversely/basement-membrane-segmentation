"""Compare unblended predictions before authorizing the central and reversed Hann controls."""
from pathlib import Path

import numpy as np

from . import core_views, diagnose, grid_inference, trial_measure
from .data import MARKED, study_field
from .discontinuity import archive
from .metrics import calibrate
from .model_state import load_fitted
from .trial_control import PUBLIC, Trial, bind, digest, read, source, write


def run(name,action):
    design = read(PUBLIC/name/'design.json')
    previous,_,root,config,comparison,base = diagnose.prepare(design['predecessor'])
    observed = read(previous/'results.json')
    if (digest(base)!=observed['registration'] or digest(observed['results'])!=observed['result_digest']
            or observed['results']['changes']['added']['pattern']!='recurring increase'):
        raise ValueError('Missing registered redistribution evidence')
    plan = comparison['plan']
    if (design['search']!=plan['search'] or design['study']!=base['design']['study']
            or design['parent']!=plan['parent'] or design['seed_offset']!=base['design']['seed_offset']
            or design['arms']!=['center','edge'] or design['conditional']!=['central','reversed']
            or plan['stride']!=core_views.STRIDE):
        raise ValueError('Changed parent, control set or grid')
    registration = bind(name,dict(predecessor=observed['result_digest'],inputs=base['inputs'],
        original_plan=observed['registration'],sources={Path(path).name:source(path)
        for path in (__file__,core_views.__file__,grid_inference.__file__,trial_measure.__file__)}))
    study = Trial(name,registration)
    workflow = PairedViews(root,config,comparison,base['inputs'])
    study.perform(action,workflow.run)


class PairedViews:
    def __init__(self,root,config,comparison,inputs):
        self.root,self.config = root,config
        self.folds = comparison['plan']['folds']
        self.outputs = comparison['calibration']
        self.pairs = comparison['fields']
        self.inputs = inputs
        self.jobs = [(g,f) for g,fields in self.folds.items() for f in fields]

    def projected(self,group,field):
        output = self.outputs[group]
        expected = output['fields'].get(field) or output['training'][field]
        model = load_fitted(archive(self.root,output['head']),'study')
        image,pitch = trial_measure.clean(self.config,field)
        tokens,features = grid_inference.read_grid(self.config,self.root/'grid'/'features',
                                                  image,0,core_views.STRIDE)
        if [features]!=expected['features']:
            raise ValueError('Changed projection input for '+field)
        views = core_views.project(image,pitch,tokens,model)
        original = core_views.blend(views,'uniform')
        if grid_inference.digest_bytes(original.tobytes())!=expected['score_bytes']:
            raise ValueError('Contributor mean differs from original uniform blend for '+field)
        return views

    def seal(self,group,field,directory):
        views = self.projected(group,field)
        np.savez(directory/'views.npz',**views)
        return dict(head=self.outputs[group]['head'],field=field,tiles=len(views)-2,
                    threshold=self.pairs[group][field]['parents'][self.inputs['parent']]['threshold'],
                    uniform=self.outputs[group]['fields'][field]['score_bytes'])

    def open(self,group,field):
        path,meta = self.sealed[group,field]
        with np.load(path/'views.npz',allow_pickle=False) as archive:
            return {k:archive[k] for k in archive.files},meta

    def compare(self,group,field,directory):
        views,meta = self.open(group,field)
        _,truth,_ = study_field(field,Path(self.config['data_root']))
        counts = core_views.compare(views,meta['threshold'],truth)
        write(directory/'pairs.json',counts)
        return counts

    def calibrate(self,group,method,directory):
        # A separate training-only threshold per arm on the exact original fields.
        training = sorted(self.outputs[group]['training'])
        scores = {m:{} for m in self.methods}
        labels,groups = {},{}
        for field in training:
            views = self.projected(group,field)
            for m in self.methods:
                scores[m][field] = core_views.blend(views,m)
            _,labels[field],_ = study_field(field,Path(self.config['data_root']))
            groups[field] = MARKED[field]['group']
        cutoffs = {m:calibrate(values,labels,groups) for m,values in scores.items()}
        if cutoffs['uniform']!=self.outputs[group]['threshold']:
            raise ValueError('Different threshold for the original overlap arm')
        return dict(thresholds=cutoffs,training=training)

    def predict(self,group,field,directory):
        image,pitch = trial_measure.clean(self.config,field)
        views,_ = self.open(group,field)
        for method in self.methods:
            trial_measure.seal(directory,method,image,pitch,core_views.blend(views,method))
        return self.thresholds[group,'paired'][1]['thresholds']

    def evaluate(self,group,field,directory):
        path,thresholds = self.predictions[group,field]
        original = self.pairs[group][field]
        maps = {k:(path,k,thresholds[k]) for k in self.methods}
        return trial_measure.evaluate(self.config,field,directory,maps,'central',
                                      {'uniform':original['scores'][original['method']]['whole']})

    def run(self,study):
        self.sealed = study.stage('unblended',self.jobs,self.seal)
        rows = study.stage('paired-error',self.jobs,self.compare)
        field_rows = {f:r for (_,f),(_,r) in rows.items()}
        measured = core_views.summarize(field_rows,self.folds)
        result = dict(evidence=measured,fields=field_rows,weighting=None)
        print('Contained pairs',measured['scopes']['contained']['mean'],flush=True)
        print('All pairs',measured['scopes']['all']['mean'],flush=True)
        if not measured['release_weighting']:
            print('No consistent central advantage. Both weighting controls withheld.',flush=True)
            return result
        self.methods = ['uniform',*study.design['conditional']]
        self.thresholds = study.stage('calibration',[(g,'paired') for g in self.folds],self.calibrate)
        self.predictions = study.stage('weighted',self.jobs,self.predict)
        scores = study.stage('evaluation',self.jobs,self.evaluate)
        fields = {f:r for (_,f),(_,r) in scores.items()}
        contrasts = trial_measure.summarize(fields,self.inputs['search'],'central',['uniform','reversed'])
        result['weighting'] = dict(contrasts=contrasts,fields={f:trial_measure.field_report(r) for f,r in fields.items()})
        return result
