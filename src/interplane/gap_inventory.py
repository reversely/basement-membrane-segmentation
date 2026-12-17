"""Fold-local gap eligibility from the frozen late pair. No correction or model fit."""
import gzip
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from nomad_harness import (encoder, fit_trial, frontier_design, frontier_prediction,
                           matched_rate, matrix_trial, metrics, objective_design)
from nomad_harness.data import GROUPS, MARKED
from nomad_harness.five_trial import GRIDS
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source

from . import internal_gaps


def routing(registration, results):
    """Recover the commissioned routing and unchanged example assignment from both releases."""
    d = registration['design']
    cycle = PUBLIC.parent/'cycles'/slug(d['cycle'])
    admission = read(cycle/'representation'/'registration.json')
    name = d['proposal']
    if (admission['name'] != name or admission['registration'] != digest(registration)
            or admission['assignment'] != d['commission']
            or (registration, results) != objective_design.released(name)
            or d != frontier_design.design(cycle, 'representation')
            or results['assignments'] != {} or results['allocation_summary'] != {}
            or any(m['assignment'] != 'parent' for m in d['models'].values())):
        raise ValueError('Different representation release or assignment')
    code = Path(frontier_prediction.__file__).parent
    for module, expected in registration['sources'].items():
        if Path(module).name != module or source(code/module) != expected:
            raise ValueError('Changed representation source '+module)
    prior, parent = objective_design.released(d['source_trial'])
    if (digest(prior) != registration['parent'] or digest(parent) != registration['outcome']
            or prior['inputs'] != registration['inputs'] or set(prior['inputs']) != set(GROUPS)):
        raise ValueError('Different parent registration, training fields or results')

    pair = (d['baseline'], d['alternate'])
    common = ('weights','initialization','permutations','iterations','seed','inputs',
              'coordinate_digest','train_fields','validation_fields','source','revision')
    folds = {}
    for g in GROUPS:
        partition = prior['inputs'][g]
        train, test = partition['train'], partition['test']
        held = {f for f,v in MARKED.items() if v['group'] == g}
        ref = parent['fits'][g][pair[0]]
        if (set(test) != held or set(train) != set(MARKED)-held
                or len(train)+len(test) != len(MARKED) or ref['train_fields'] != train
                or ref['validation_fields'] != test or ref['coordinate_digest'] != partition['coordinate_digest']
                or set(results['fits'][g]) != set(d['models'])):
            raise ValueError('Changed exclusion partition or treatment arms')
        states = {}
        for arm in (*pair, *d['models']):
            fit = (parent if arm in pair else results)['fits'][g][arm]
            if (fit['fold'] != g or fit['arm'] != arm or fit['revision'] != d['revision']
                    or fit['calibration']['fitted_state_hash'] != fit['fitted_state_hash']
                    or fit['training_hashes']['mass'] != ref['training_hashes']['mass']
                    or any(fit[k] != ref[k] for k in common)):
                raise ValueError('Changed parent fit, training rows or weights')
            if arm in pair:
                states[arm] = fit['fitted_state_hash']
            elif (fit['model'] != d['models'][arm] or fit['prior'] != ref['fitted_state_hash']
                  or fit['calibration'] != results['calibration'][g][arm]):
                raise ValueError('Fit does not implement the commissioned routing')
        late = results['calibration'][g]['late']
        errors = {f:{k:parent['fits'][g][arm]['calibration']['projection_errors'][f]
                     for k,arm in zip(('depth','original'),pair)} for f in train}
        if (late['fitted_state_hash'] != digest(states) or late['projection_errors'] != errors
                or late['reference'] != digest(results['incumbent'][g])
                or any(results['fields'][f]['thresholds'][grid+'-'+a]
                       != results['calibration'][g][a]['thresholds'][grid]
                       for f in test for a in d['arms'] for grid in GRIDS)):
            raise ValueError('Changed late pair, projection checks or cutoffs')
        folds[g] = dict(weights=ref['weights'], mass=ref['training_hashes']['mass'],
                        coordinates=ref['coordinate_digest'], states=states,
                        calibration=digest(late), fits={a:digest(r) for a,r in results['fits'][g].items()})
    return dict(trial=name, registration=digest(registration), outcome=digest(results),
                assignment=admission['assignment'], models=d['models'], parent=d['source_trial'],
                parent_registration=registration['parent'], parent_outcome=registration['outcome'],
                folds=folds, late='Mean of the two parent logits before thresholding',
                allocation='All fitted arms retain parent weights. No reassignment was commissioned.')


def _save(out, report):
    path = out/(report['field']+'-'+report['grid']+'.json.gz')
    content = json.dumps(report, sort_keys=True, allow_nan=False, separators=(',',':')).encode()
    path.write_bytes(gzip.compress(content, compresslevel=5, mtime=0))
    row = {k:report[k] for k in ('pitch_nm','threshold','metrics','chain_count','counts',
                                 'distinct_bounded_spans','longest_missed_nm','receipt')}
    return dict(row, product=path.name, sha256=encoder.sha256(path))


class Inventory:
    def __init__(self, data, registration, results):
        self.proof = routing(registration, results)
        d = registration['design']
        if (data.plan != d or data.inherited or data.folds != registration['inputs']
                or digest(data.parent) != registration['outcome']
                or (data.primary,data.other) != (d['baseline'],d['alternate'])
                or digest(data.config['encoder_identity']) != registration['encoder']):
            raise ValueError('Different projection inputs or inherited treatment')
        self.data = data
        self.root = Path(data.config['data_root'])
        self.results = results
        self.barrier = None
        self.predictions = None

    def _source(self, g):
        return dict(arm='late', registration=self.proof['registration'], outcome=self.proof['outcome'],
                    state=frontier_prediction.identity(self.data,g,'late'), **self.proof['folds'][g])

    def training(self, g, arm, out):
        if self.barrier is not None or arm != 'late' or g not in GROUPS:
            raise ValueError('Unexpected training job')
        refs, features, errors = {}, {}, {}
        scores = {k:{} for k in GRIDS}
        for f in self.data.folds[g]['train']:
            fit_trial.progress('Replaying late training logits on '+f)
            maps, features[f], errors[f] = frontier_prediction.both(self.data,g,arm,f,True)
            refs[f] = internal_gaps.reference(f,self.root)
            for grid in GRIDS:
                scores[grid][f] = maps[grid]
        truth = {f:ref.truth for f,ref in refs.items()}
        groups = {f:MARKED[f]['group'] for f in refs}
        cutoffs = {k:metrics.calibrate(scores[k],truth,groups) for k in GRIDS}
        rates = {k:matched_rate.at_cutoff(scores[k],truth,groups,cutoffs[k]) for k in GRIDS}
        origin = self._source(g)
        replay = dict(thresholds=cutoffs, projection_errors=errors, fitted_state_hash=origin['state'],
                      training=rates, matched={}, reference=digest(self.results['incumbent'][g]))
        if replay != self.results['calibration'][g][arm]:
            raise ValueError('Late training projection or calibration did not reproduce')
        fields = {}
        for f,ref in refs.items():
            fit_trial.progress('Recording training intervals on '+f)
            provenance = dict(origin, features=features[f], projection_errors=errors[f])
            fields[f] = {k:_save(out, internal_gaps.measure(scores[k][f],cutoffs[k],ref,
                         fold=g, grid=k, role='training', source=provenance)) for k in GRIDS}
        return dict(calibration=digest(replay), fields=fields)

    def evaluate(self, g, field, out):
        if self.barrier is None or g not in GROUPS or field not in self.data.folds[g]['test']:
            raise ValueError('Held evaluation requires the training barrier and correct partition')
        if self.predictions is None:
            self.predictions = matrix_trial.committed(self.proof['trial'],{'predict'})
        method = 'late-'+field
        directory, payload = self.predictions['predict',g,method]
        receipt = read(directory.parent/'receipt.json')
        key = '/'.join(('predict',self.data.plan['search'],g,method,str(self.data.plan['seed_offset'])))
        if (receipt['registration'] != self.proof['registration'] or receipt['key'] != key
                or receipt['result'] != payload or str(receipt['attempt']) != directory.parent.name):
            raise ValueError('Mismatched prediction job or registration')
        identity = digest(receipt)
        # The held branch reads the two committed single-depth predictions only.
        expected, features, _ = frontier_prediction.both(self.data,g,'late',field,False)
        cal = self.results['calibration'][g]['late']
        if receipt['result'] != dict(cal, features=features):
            raise ValueError('Held calibration or token identity changed')
        ref = internal_gaps.reference(field,self.root)
        row = self.results['fields'][field]
        grids = {}
        for k in GRIDS:
            path = directory/(k+'.npy')
            h = receipt['products'][path.name]
            if path.is_symlink() or encoder.sha256(path) != h:
                raise ValueError('Changed released late prediction')
            score = np.load(path, allow_pickle=False)
            if score.dtype != expected[k].dtype or score.tobytes() != expected[k].tobytes():
                raise ValueError('Held late score differs from the two parent maps')
            key = k+'-late'
            provenance = dict(self._source(g), prediction=identity, product=h,
                              features=features, training_barrier=self.barrier)
            report = internal_gaps.measure(score, cal['thresholds'][k], ref, fold=g, grid=k,
                                           role='evaluation', source=provenance)
            if (report['threshold'] != row['thresholds'][key]
                    or report['longest_missed_nm'] != row['extra'][key]
                    or any(row['metrics'][key]['whole'][m] != v for m,v in report['metrics'].items())):
                raise ValueError('Held counts, cutoff or omission differ from release')
            grids[k] = _save(out,report)
        return grids


def summarize(proof, coverage, target):
    """Count distinct spans within drawings. Never pool roles, folds or grids."""
    if target not in MARKED or set(coverage) != set(GROUPS):
        raise ValueError('Expected a registered target and all exclusion folds')
    totals, missing = {}, []
    for g in GROUPS:
        totals[g] = {}
        for role in ('training','evaluation'):
            rows = coverage[g][role]
            expected = {f for f,v in MARKED.items() if (v['group'] == g) == (role == 'evaluation')}
            if set(rows) != expected or any(set(r) != set(GRIDS) for r in rows.values()):
                raise ValueError('Missing field or grid, or mixed gap inventory partitions')
            counts = totals[g][role] = {}
            for k in GRIDS:
                counts[k] = sum(r[k]['distinct_bounded_spans'] for r in rows.values())
                if not counts[k] or (target in rows and not rows[target][k]['distinct_bounded_spans']):
                    missing.append(dict(fold=g, role=role, grid=k, scope='fold' if not counts[k] else target))
    return dict(confirmed=not missing, missing=missing, distinct_bounded_spans=totals,
                routing=proof, coverage=coverage)


def pipeline(data, registration, results, active):
    worker = Inventory(data,registration,results)
    with threadpool_limits(limits=2,user_api='blas'):
        runs = active.stage('training',[(g,'late') for g in GROUPS],worker.training)
    training = {g:runs[g,'late'][1] for g in GROUPS}
    if any(training[g]['calibration'] != worker.proof['folds'][g]['calibration']
           or set(training[g]['fields']) != set(data.folds[g]['train']) for g in GROUPS):
        raise ValueError('Unverified training inventory')
    worker.barrier = digest(training)
    jobs = [(g,f) for g in GROUPS for f in data.folds[g]['test']]
    held = active.stage('evaluate',jobs,worker.evaluate)
    coverage = {g:dict(training=training[g]['fields'],
                       evaluation={f:held[g,f][1] for f in data.folds[g]['test']}) for g in GROUPS}
    return dict(summarize(worker.proof,coverage,active.design['settings']['target']),
                training_barrier=worker.barrier)
