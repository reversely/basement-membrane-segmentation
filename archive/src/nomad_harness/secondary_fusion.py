"""Paired development controls for the previously fitted block 6 + 9 contrast gate."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from . import (comparisons, contour_decisions, depth_features, encoder, fusion_features, fusion_trial, grid_evaluation,
               grid_features, map_evidence, matrix_trial, methods, metrics, model_state, proposals,
               refinement_cycle, refinement_design, refinement_trial, score_review, trial_control, trial_measure)
from .data import GROUPS, MARKED, ROOT, study_field
from .provenance import verify_runtime
from .trial_control import PUBLIC, Trial, digest, read, sha256, slug, source


LAYERS = ('middle','late')
REUSED = (*LAYERS,'adjacent')
NEW = ('uniform','shuffled')
ARMS = (*REUSED,*NEW)


@dataclass(frozen=True)
class Source:
    config: dict
    jobs: dict
    fusion: dict
    release: dict
    depth: dict
    single: dict


def inspect(name):
    """Verify one published development draw and its matching single-block study."""
    folder = PUBLIC/slug(name)
    plan,result = read(folder/'registration.json'),read(folder/'results.json')
    d = plan['design']
    root = PUBLIC.parent/'cycles'/slug(d['cycle'])
    prior = root/'refinements'/slug(d['reviewed'])
    assignment,jobs = read(prior/'assignment.json'),read(prior/'jobs.json')
    depth,single = score_review.outcome(d['source_trial'])
    draws = [v['trial'] for v in assignment['question']['draws']]
    if (d['proposal']!=name or d!=read(folder/'design.json') or plan['protocol']!=source(folder/'protocol.md')
            or d!=refinement_design.design(root,assignment,d['source_trial']) or d['recipe']['operator']!='fusion'
            or d['recipe']['blocks']!=[*depth_features.BLOCKS.values(),depth_features.FINAL]
            or tuple(depth_features.BLOCKS)!=LAYERS or d['recipe']['anchor']!='middle'
            or jobs['assignment']!=digest(assignment) or jobs['jobs'][name]!=digest(plan)
            or set(jobs['order'])!=set(jobs['jobs'])
            or [read(PUBLIC/slug(n)/'design.json')['source_trial'] for n in jobs['order']]!=draws
            or result['registration']!=digest(plan) or result['result_digest']!=digest(result['results'])
            or plan['parent']!=digest(depth) or plan['outcome']!=single['result_digest']
            or plan['inputs']!=depth['inputs'] or plan['encoder']!=depth['encoder']
            or set(plan['inputs'])!=set(GROUPS)-{d['search']}
            or set(result['results']['fields'])!=set(single['results']['fields'])):
        raise ValueError('Unbound fusion or single-block comparison')
    if 'repeat_of' in depth['design']:
        first,_ = score_review.outcome(depth['design']['repeat_of'])
        if depth['parent_registration']!=digest(first) or first['encoder']!=depth['encoder']:
            raise ValueError('Unbound source of cached blocks on the second draw')
    config = read(ROOT/'.nomad'/slug(d['study'])/'config.json')
    verify_runtime(config['runtime'])
    if (config['scope']!='development' or config['profile']!='study'
            or digest(config['encoder_identity'])!=plan['encoder']):
        raise ValueError('Development inputs or encoder changed')
    for reg in (plan,depth):
        if (reg['controller']!=source(trial_control.__file__)
                or any(source(Path(__file__).with_name(k))!=v for k,v in reg['sources'].items())):
            raise ValueError('Original implementation changed')
    return Source(config,jobs,plan,result,depth,single)


def registration(name, expected, src):
    """Require the controller's exact recipe and both contributing releases."""
    folder = PUBLIC/slug(name)
    d = read(folder/'design.json')
    original = src.fusion['design']
    histories = refinement_cycle.released(src.jobs)
    if (d!=expected or d['proposal']!=name or d['operator']!='secondary-fusion'
            or d['source_trial']!=original['proposal']
            or any(d[k]!=original[k] for k in ('search','seed_offset','study','parent','cycle','area'))
            or d['primary']!='adjacent' or d['control']!='uniform' or tuple(d['arms'])!=ARMS
            or d['limits']['max_fits']!=len(NEW)*len(src.fusion['inputs'])
            or not histories or len(histories)!=2 or histories[d['source_trial']]!=src.release):
        raise ValueError('Incomplete, mismatched or unauthorized secondary control')
    modules = (fusion_trial,refinement_trial,fusion_features,comparisons,contour_decisions,grid_features,
               grid_evaluation,depth_features,encoder,map_evidence,matrix_trial,methods,metrics,
               model_state,proposals,refinement_design,score_review,trial_measure)
    files = [__file__,*(m.__file__ for m in modules)]
    return dict(design=d,inputs=src.depth['inputs'],encoder=src.depth['encoder'],
                protocol=source(folder/'protocol.md'),controller=source(trial_control.__file__),
                sources={Path(f).name:source(f) for f in files},
                parent=digest(src.fusion),outcome=src.release['result_digest'],
                single=digest(src.depth),single_outcome=src.single['result_digest'],
                draws={k:v['result_digest'] for k,v in histories.items()},
                blocks=depth_features.BLOCKS,anchor='middle',new=list(NEW),reused=list(REUSED))


def prediction_source(reg, g, f, arm, entry, state):
    """Reference the exact original job and file, including the enclosing receipt."""
    path,record = entry
    d = reg['design']
    single = d['operator']=='depth'
    method = arm+'-'+f if single else f
    product = 'score.npy' if single else arm+'.npy'
    receipt_path = path.parent/'receipt.json'
    receipt = read(receipt_path)
    score_hash = sha256(path/product)
    pool = Path(product).stem+'.proposals.json'
    key = '/'.join(('predict',d['search'],g,method,str(d['seed_offset'])))
    if (MARKED[f]['group']!=g or g==d['search'] or receipt['key']!=key or receipt['result']!=record
            or receipt['registration']!=digest(reg) or score_hash!=receipt['products'][product]
            or sha256(path/pool)!=receipt['products'][pool]):
        raise ValueError('Unbound field prediction')
    if single and (record['fitted_state_hash']!=state or record['score_hash']!=score_hash
                   or record['field']!=f or record['variant']!=arm):
        raise ValueError('Changed single-block projection')
    return dict(trial=d['proposal'],registration=digest(reg),fold=g,method=method,product=product,
                receipt_digest=digest(receipt),receipt_sha256=sha256(receipt_path),
                fitted_state_hash=state,sha256=score_hash)


class Adjacent(fusion_trial.Fusion):
    """Share the original sampling, projection, fitting and recall sweep mechanics."""
    def __init__(self, src):
        self.src = src
        d = src.fusion['design']
        super().__init__(d,src.config,src.depth,src.single['results'])
        self.original = src.release['results']
        self.expected = {a:a for a in LAYERS}
        base = self.plan['design'].get('repeat_of',d['source_trial'])
        self.inputs = matrix_trial.committed(base,{'feature'})
        stored = matrix_trial.committed(d['proposal'],{'contrast','percentiles','gate','fit','anchor',
                                                       'calibrate','predict'})
        def stage(phase):
            return {(g,k):entry for (p,g,k),entry in stored.items() if p==phase}
        self.ranks = stage('percentiles')
        self.contrasts = stage('contrast')
        self.weights_by_field = stage('gate')
        self.anchor = stage('anchor')
        self.parents = stage('predict')
        self.cal = dict(self.anchor)
        self.fits = {}
        for g in self.folds:
            self.fits[g,'late'] = self.archive['fit',g,'late']
            self.fits[g,'adjacent'] = stored['fit',g,'adjacent']
            self.cal[g,'adjacent'] = stored['calibrate',g,'adjacent']
            self.verify_fold(g)
        self.origins = {(g,f):self.verify_maps(g,f) for g,f in self.jobs}

    def verify_fold(self,g):
        published = self.original['fits'][g]
        coord = self.plan['inputs'][g]['receipt']['coordinate_digest']
        ranks = self.ranks[g,'training'][1]
        if (ranks!=published['percentiles'] or ranks['coordinates']!=coord
                or ranks['training']!=self.training[g]):
            raise ValueError('Training percentiles or sampling draw changed')
        for _,f in self.jobs:
            if self.weights_by_field[g,f][1]!=published['gates'][f]:
                raise ValueError('Gate receipt changed')
            hashes = self.contrasts[MARKED[f]['group'],f][1]['hashes']
            features = self.inputs['feature',MARKED[f]['group'],f][1]
            for arm in LAYERS:
                if hashes[arm]!=features['hashes'][arm]:
                    raise ValueError('Wrong feature contrast source')
                if f in self.training[g] and self.archive['fit',g,arm][1]['feature_cache_hashes'][f]!=hashes[arm]:
                    raise ValueError('Changed single-block training inputs')
        target = self.anchor[g,'middle'][1]['target']
        for arm in ('middle','adjacent'):
            path,fit = self.archive['fit',g,arm] if arm=='middle' else self.fits[g,arm]
            cal = self.cal[g,arm][1]
            if (fit['coordinate_digest']!=coord or fit['fitted_state_hash']!=sha256(path/'state.npz')
                    or cal!=published['arms'][arm] or cal['coordinate_digest']!=coord
                    or cal['training']!=self.training[g] or cal['fitted_state_hash']!=fit['fitted_state_hash']
                    or cal['target']!=target or arm=='middle' and cal['original']['recall']!=target
                    or arm=='adjacent' and (fit['training']!=self.training[g] or fit['held']!=self.folds[g])):
                raise ValueError('Different trained model or recall anchor')

    def verify_maps(self,g,f):
        entry = self.parents[g,f]
        previous = self.original['fields'][f]
        depth = self.previous['fields'][f]
        if entry[1]!=previous['applied']:
            raise ValueError('Changed fusion prediction record')
        origins = {}
        for arm in REUSED:
            if arm in LAYERS:
                state = self.previous['fits'][g][arm]
                prior = self.archive['predict',g,arm+'-'+f]
                row = prior[1]
                repeat = 'repeat_of' in self.plan['design']
                feature = row['feature_cache_hash' if repeat else 'feature_hash']
                if (feature!=self.contrasts[g,f][1]['hashes'][arm]
                        or not repeat and row['threshold']!=state['threshold']
                        or state['threshold']!=depth['thresholds'][arm]):
                    raise ValueError('Single-block inputs or cutoffs changed')
                origins[arm] = prediction_source(self.src.depth,g,f,arm,prior,state['fitted_state_hash'])
            if arm!='late':
                cal = self.cal[g,arm][1]
                origin = prediction_source(self.src.fusion,g,f,arm,entry,cal['fitted_state_hash'])
                if (cal['original']['threshold']!=entry[1]['thresholds'][arm]
                        or previous['thresholds'][arm]!=entry[1]['thresholds'][arm]
                        or cal['matched']['threshold']!=entry[1]['matched'][arm]):
                    raise ValueError('Fusion cutoffs changed')
                if arm=='middle' and (origins[arm]['sha256']!=origin['sha256']
                        or previous['metrics'][arm]!=depth['metrics'][arm]
                        or previous['thresholds'][arm]!=depth['thresholds'][arm]):
                    raise ValueError('Block 6 predictions differ between prior trials')
                origins[arm] = origin
        return origins

    def weights(self,g,f,arm):
        if arm=='uniform':
            return .5
        if arm!='shuffled':
            raise ValueError('Only the two authorized controls may be fitted')
        adjacent = super().weights(g,f,'adjacent')
        return contour_decisions.shuffled(adjacent,f)

    def training_rows(self,g,f,arm):
        image,mask,pitch,ids = self.samples(g,f)
        raw = self.grids(f,image,LAYERS)
        a,b = [encoder.sample_features(raw[k],image.shape,ids) for k in LAYERS]
        w = self.weights(g,f,arm)
        learned = fusion_features.fuse(a,b,w if np.isscalar(w) else w.ravel()[ids,None])
        rows = np.column_stack((fusion_trial.native_rows(image,pitch,ids),learned))
        if rows.shape!=(len(ids),methods.features_dim('W+E','study')):
            raise ValueError('Native or frozen feature width changed')
        return rows,mask.ravel()[ids].astype(int),ids

    def scores(self,g,f,arm,model):
        if arm=='late':
            return super().scores(g,f,arm,model)
        image,pitch = trial_measure.clean(self.config,f)
        tokens = self.grids(f,image,LAYERS)
        return fusion_trial.fused_scores(model,image,pitch,tokens,self.weights(g,f,arm),'late')

    def prepare(self,trial):
        jobs = [(g,a) for g in self.folds for a in NEW]
        self.fits.update(trial.stage('fit',jobs,self.fit))
        # Block 9 already has its native cutoff but was absent from the fusion recall sweep.
        calibration = [(g,a) for g in self.folds for a in ('late',*NEW)]
        self.cal.update(trial.stage('calibrate',calibration,self.calibrate))
        for g,a in calibration:
            _,fit = self.fits[g,a]
            cal = self.cal[g,a][1]
            if (cal['training']!=self.training[g] or cal['target']!=self.anchor[g,'middle'][1]['target']
                    or cal['coordinate_digest']!=self.ranks[g,'training'][1]['coordinates']
                    or cal['fitted_state_hash']!=fit['fitted_state_hash']
                    or a=='late' and cal['original']['threshold']!=fit['threshold']
                    or a in NEW and (fit['training']!=self.training[g] or fit['held']!=self.folds[g])):
                raise ValueError('Unpaired fit or training cutoff')
        return {g:dict(arms={a:self.cal[g,a][1] for a in ARMS},
                       percentiles=self.ranks[g,'training'][1],
                       gates={f:self.weights_by_field[g,f][1]['adjacent'] for _,f in self.jobs})
                for g in self.folds}

    def cutoffs(self,g):
        arms = {a:self.cal[g,a][1] for a in ARMS}
        return dict(thresholds={a:r['original']['threshold'] for a,r in arms.items()},
                    matched={a:r['matched']['threshold'] for a,r in arms.items()},
                    fitted_state_hashes={a:r['fitted_state_hash'] for a,r in arms.items()})

    def predict(self,g,f,directory):
        if f not in self.folds[g] or f in self.training[g]:
            raise ValueError('Expected a held-out field')
        image,pitch = trial_measure.clean(self.config,f)
        cutoffs = self.cutoffs(g)
        for a in NEW:
            model,fit = self.model(g,a)
            if fit['fitted_state_hash']!=cutoffs['fitted_state_hashes'][a]:
                raise ValueError('Changed control fit')
            trial_measure.seal(directory,a,image,pitch,self.scores(g,f,a,model))
        return cutoffs

    def maps(self,g,f):
        """Read the three released maps in place and the two controls from this trial."""
        path,r = self.predictions[g,f]
        if r!=self.cutoffs(g):
            raise ValueError('Changed fold thresholds')
        sources = dict(self.origins[g,f])
        for a in NEW:
            sources[a] = prediction_source(self.registration,g,f,a,(path,r),r['fitted_state_hashes'][a])
        maps = {}
        for a,record in sources.items():
            location = (self.archive['predict',g,'late-'+f][0] if a=='late'
                        else self.parents[g,f][0] if a in REUSED else path)
            if (r['fitted_state_hashes'][a]!=record['fitted_state_hash']
                    or sha256(location/record['product'])!=record['sha256']):
                raise ValueError('Changed prediction or fitted state')
            maps[a] = location,Path(record['product']).stem,r['thresholds'][a]
        return maps,dict(r,sources=sources)

    def evaluate(self,g,f,directory):
        maps,applied = self.sealed[g,f]
        original = self.original['fields'][f]
        baseline = {a:original['metrics'][a]['whole'] for a in ('middle','adjacent')}
        baseline['late'] = self.previous['fields'][f]['metrics']['late']['whole']
        value = trial_measure.evaluate(self.config,f,directory,maps,'adjacent',baseline)
        _,mask,_ = study_field(f,Path(self.config['data_root']))
        matched = {a:metrics.binary_metrics(np.load(path/(key+'.npy'),allow_pickle=False)>=applied['matched'][a],mask)
                   for a,(path,key,_) in maps.items()}
        if (any(value['scores'][a]['whole']!=v for a,v in baseline.items())
                or any(matched[a]!=original['matched'][a] for a in ('middle','adjacent'))):
            raise ValueError('Reused field metrics differ from their original publication')
        return dict(value,matched=matched,applied=applied)

    def run(self,trial):
        self.registration = trial.registration
        fits = self.prepare(trial)
        # Check every arm and proposal pool before the first held-out field is scored.
        self.predictions = trial.stage('predict',self.jobs,self.predict)
        self.sealed = {(g,f):self.maps(g,f) for g,f in self.jobs}
        rows = trial.stage('evaluate',self.jobs,self.evaluate)
        data = {f:value for (_,f),(_,value) in rows.items()}
        if any(data[f]['applied']!=self.sealed[g,f][1] for g,f in self.jobs):
            raise ValueError('A scored field belongs to a different prediction receipt')
        controls = [a for a in ARMS if a!='adjacent']
        contrasts = trial_measure.summarize(data,self.d['search'],'adjacent',controls)
        fields = {f:dict(trial_measure.field_report(r),applied=r['applied'],matched=r['matched'],
                         diagnostics={k:r['assessment']['comparisons'][k]['effects'] for k in controls})
                  for f,r in data.items()}
        def adjusted(k):
            return {f:r['matched'][k] for f,r in fields.items()}
        matched = {k:comparisons.compare(adjusted(k),adjusted('adjacent'),self.folds) for k in controls}
        gains = {k:v['estimate']['delta']['dice'] for k,v in contrasts.items()}
        return dict(candidate='adjacent',reference='middle',control='uniform',fits=fits,fields=fields,
                    comparisons=contrasts,matched=matched,gains=gains)


def run(name,action,*,expected):
    """Run only the controller's approved complete design for this draw."""
    src = inspect(expected['source_trial'])
    reg = registration(name,expected,src)
    def execute(active):
        return Adjacent(src).run(active)
    with threadpool_limits(limits=2,user_api='blas'):
        Trial(name,reg).perform(action,execute)
