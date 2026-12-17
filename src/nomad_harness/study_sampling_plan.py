"""Phase 5 S. Private sampling questions, frozen inference grants and paired refits."""
from pathlib import Path
from statistics import mean

import numpy as np

from . import (encoder, encoder_triggers, map_evidence, mechanisms, metrics, pitch_control,
               sampling, study_assessment, study_build, study_native_plan, study_queue,
               study_roles as roles)
from .data import MARKED, study_field
from .ledger import digest_bytes
from .research import digest
from .study_recipe import Procedure


MODES = ('identity', 'coarse', 'round_trip')


def _pitch(field):
    return round(MARKED[field]['image']['axis_i_step_nm'], 3)


def _screen(mechanism):
    """Retain native Dice signs within each pitch, even when a fold contains multiple pitches."""
    fields = mechanism['fields']
    pitches = sorted({_pitch(f) for group in fields.values() for f in group})
    comparisons = {}
    for pair, evidence in mechanism['evidence'].items():
        a, b = pair.split(' vs ')
        differences = {g: row['dice'] for g, row in evidence['regions'].items()}
        strata = {}
        for pitch in pitches:
            selected = {g: sorted(f for f in rows if _pitch(f) == pitch) for g, rows in fields.items()}
            effects = {g: mean(fields[g][f][a]['dice'] - fields[g][f][b]['dice'] for f in ids)
                       if ids else None for g, ids in selected.items()}
            strata[str(pitch)] = dict(fields=selected, effects=effects, signs=map_evidence.classify_signs(effects))
        comparisons[pair] = dict(effects=differences, signs=map_evidence.classify_signs(differences),
                                 by_pitch=strata)
    return comparisons


def _comparison(diagnostics, native, build, mechanism, questions, screen, probes, frozen=None):
    search = diagnostics['search']
    folds = sorted(mechanism['fields'])
    training = frozen is not None
    stage = 'fixed_pitch' if training else 'sampling'
    modes = ('fixed',) if training else MODES
    fields = {g: sorted(f for f in mechanism['fields'][g] if training or _pitch(f) == 3.377) for g in folds}
    methods = sorted({m for pair in questions.values() for m in pair})
    # The first registered candidate names the bundled comparison. Every individual
    # contrast and each arm's actual native parent remain explicit below.
    parent = next(a for a, b in mechanisms.PAIRS if a + ' vs ' + b in questions)
    controls = sorted(set(methods) | ({'W'} if training else set()))
    control_jobs = {m: {g: study_queue.identity(roles.Split(search, g), m) for g in folds} for m in controls}
    receipts = {m: {g: native[key]['receipt_digest'] for g, key in keys.items()}
                for m, keys in control_jobs.items()}
    heads = {}
    for m in methods:
        for g, key in control_jobs[m].items():
            record = native[key]
            heads[key] = dict(fit=record.get('fit'), head=record['fitted_state_hash'],
                              threshold=record['threshold'], coordinates=record['coordinate_digest'],
                              control_receipt=record['receipt_digest'])
    arms = {m+'@'+mode: dict(method=m, probe=mode) for m in methods for mode in modes}
    procedures = {m: Procedure(m).record() for m in controls}
    operations, specs = {}, {}
    for arm, spec in arms.items():
        pitch = 'fixed' if spec['probe'] in ('coarse', 'fixed') else 'native'
        procedures[arm] = Procedure(spec['method'], pitch=pitch).record()
        signature = dict(method=arm, procedure=procedures[arm], build=build)
        if not training:
            signature.update(probe=spec['probe'], source=encoder.sha256(roles.__file__))
        operations[arm] = digest(signature)
        specs[arm] = (dict(kind='fit', operation=operations[arm]) if training else
                      dict(kind='map', operation=operations[arm], fields=fields))
    specs.update({m: dict(kind='reuse', receipts=values) for m, values in receipts.items()})
    pairs = [[arm, spec['method']] for arm, spec in arms.items()]
    pairs.extend([[a+'@'+mode, b+'@'+mode] for a, b in questions.values() for mode in modes])
    support = []
    if training:
        pairs.extend([[m+'@fixed', 'W'] for m in methods if m != 'W'])
        check = 'Change in candidate-minus-parent Dice at a common training and inference pitch'
        predictions = dict(grid='Matching training and inference pitch improves the relative Dice gain',
                           alternative='The relative Dice gain does not increase at common pitch')
        for pair in questions:
            support.append(dict(parent=parent, family='S', comparison=pair, cause='grid_sensitivity',
                                regions=frozen['effects'][pair]['triggered']))
    else:
        pairs.extend([[m+'@'+mode, m+'@identity'] for m in methods for mode in ('coarse', 'round_trip')])
        check = 'Change in candidate-minus-parent Dice after coarsening and after restoring the input grid'
        predictions = dict(grid='Relative Dice falls only on the coarser grid',
                           information='Relative Dice falls on both coarsened versions',
                           alternative='No relative loss on the coarse grid')
        for pair in questions:
            signs = screen[pair]['signs']
            support.append(dict(parent=parent, family='S', comparison=pair, cause='opposing_regional_dice',
                                regions=sorted(signs['support'] + signs['contradiction'])))
    prior = frozen['receipt'] if training else None
    inputs = dict(benchmark=digest(native), controls=digest(receipts), source=build,
                  mechanism=digest(mechanism), sampling=encoder.sha256(sampling.__file__),
                  operator=encoder.sha256(pitch_control.__file__), evaluator=encoder.sha256(__file__))
    if prior:
        inputs['frozen'] = prior
    trigger = digest(dict(search=search, stage=stage, diagnostics=diagnostics['receipt'], inputs=inputs,
                          questions=questions, support=support, fields=fields))
    identifier = '-'.join(('sampling', search, stage, trigger))
    reference = digest(dict(procedure=procedures[parent], jobs=control_jobs[parent], receipts=receipts[parent]))
    brief = dict(id=identifier, search=search, family='S', parent=parent, reference=reference,
                 inputs=inputs, evidence=trigger, primary='whole_field_dice', mechanism_check=check,
                 predictions=predictions, compatible=sorted(predictions), support=support, splits=folds,
                 changes=['S'], mandatory=not training, arms=specs, comparisons=pairs,
                 prerequisites={'frozen_grid_sensitivity': 'passed'} if training else {'opposing_signs': 'passed'},
                 probes={op: probes[op] for op in operations.values() if op in probes})
    plan = roles.seal(dict(id=identifier, search=search, family='S', stage=stage, trigger=trigger,
                           diagnostics=diagnostics['receipt'], inputs=inputs, reference=reference, parent=parent,
                           arms=list(arms), methods=methods, questions=questions, fields=fields, folds=folds,
                           fits=len(folds)*len(arms) if training else 0, controls=controls,
                           control_jobs=control_jobs, control_receipts=receipts, parent_receipts=receipts[parent],
                           heads=heads, probes={} if training else arms, procedures=procedures,
                           operations=operations, builds={m: build for m in arms}, revisions={m: None for m in arms},
                           implementation=None, prior=prior, comparisons=pairs, matched_control=None,
                           required_probe=None, brief=digest(brief)))
    return brief, plan


def requests(plan):
    """Return exactly one frozen inference request per fine field, participating head and mode."""
    roles.verify(plan)
    if plan['stage'] != 'sampling' or plan['fits']:
        raise ValueError('Expected a frozen sampling plan')
    requests_by_fold = {}
    for g, fields in plan['fields'].items():
        rows = requests_by_fold[g] = {}
        for field in fields:
            rows[field] = {m: {} for m in plan['methods']}
            for arm, spec in plan['probes'].items():
                method, mode = spec['method'], spec['probe']
                key = plan['control_jobs'][method][g]
                rows[field][method][mode] = roles.seal(dict(
                    search=plan['search'], fold=g, field=field, arm=arm, method=method,
                    job=key, probe=mode, operation=plan['operations'][arm], **plan['heads'][key]))
    return requests_by_fold


def inference(plan, arm, fold, field, fit):
    """Bind one reserved arm to an existing native head before exposing clean pixels."""
    roles.verify(plan)
    if arm not in plan['probes'] or field not in plan['fields'].get(fold, ()):
        raise ValueError('Unregistered sampling field or transformation')
    spec = plan['probes'][arm]
    method, mode = spec['method'], spec['probe']
    request = requests(plan)[fold][field][method][mode]
    if not request['fit']:
        raise ValueError('Prospective sampling requires a signed inner fit')
    roles.verify(fit)
    split = roles.Split(plan['search'], fold)
    if (roles.Split(**fit['split']) != split or study_queue.identity(split, method) != request['job']
            or fit['receipt'] != request['fit'] or fit['procedure'] != Procedure(method).record()
            or fit['build'] != plan['builds'][arm] or fit['threshold'] != request['threshold']
            or fit['coordinate_digest'] != request['coordinates'] or fit['train_fields'] != list(split.training)
            or fit['frozen_from'] is not None or fit['barrier'] is not None):
        raise ValueError('Different frozen sampling fit')
    return dict(fit=fit, field=field, probe=mode, alignment=False)


def jobs(plan):
    """The frozen stage has no training jobs or recalibration."""
    roles.verify(plan)
    if plan['stage'] != 'fixed_pitch' or not plan['prior']:
        raise ValueError('Fixed-pitch training requires a qualifying frozen comparison')
    return study_native_plan.jobs(plan)


def _grids(image, pitch):
    same, step = sampling.area_image(image, pitch, pitch)
    if same.tobytes() != image.tobytes() or step != pitch:
        raise ValueError('Identity resampling changed the clean image')
    coarse, realized = sampling.area_image(image, pitch, pitch_control.TARGET_NM)
    restored = sampling.centers(coarse, image.shape)
    return dict(identity=(same, same, pitch), coarse=(image, coarse, realized),
                round_trip=(restored, restored, pitch))


def _source(config, pitch, grid, encoded):
    """Reconstruct the numeric input from clean pixels. Verification never extracts new tokens."""
    original, working, step = grid
    source = dict(image=digest_bytes(original.tobytes()), pitch_nm=pitch,
                  working_image=digest_bytes(working.tobytes()), working_pitch_nm=step,
                  working_shape=list(working.shape), grids=[])
    if encoded:
        identity = config['encoder_identity']
        if identity['recipe'] != encoder.RECIPE:
            raise ValueError('Changed frozen encoder recipe')
        _, meta = encoder.open_cache(config['encoder_cache'], working, identity)
        source.update(encoder=digest(identity), grids=[dict(offset=0, stride=encoder.CORE, tokens=meta['sha256'])])
    return source


def _measure(storage, request, prediction, source, baseline, truth):
    roles.verify(prediction)
    if (not request['fit'] or prediction['fit'] != request['fit'] or 'displaced' in prediction
            or prediction['field'] != request['field'] or prediction['probe'] != request['probe']
            or prediction['source'] != source):
        raise ValueError('Changed frozen head, mode, image, grid or token volume')
    score = roles.load(storage, prediction['score'])
    mask = roles.load(storage, prediction['mask'], kind=np.bool_)
    if (not np.isfinite(score).all() or not np.ptp(score)
            or not np.array_equal(mask, score >= request['threshold'])):
        raise ValueError('Invalid native logits or changed frozen threshold')
    if request['probe'] == 'identity' and (
            score.tobytes() != baseline[0].tobytes() or digest_bytes(mask.tobytes()) != baseline[1]):
        raise ValueError('Identity prediction differs from the released native map')
    return metrics.binary_metrics(mask, truth)


def _complete(grants, predictions):
    """Check the entire release barrier before accessing any validation drawing."""
    encoder_triggers._complete({g: list(rows) for g, rows in grants.items()}, predictions)
    for g, rows in grants.items():
        for f, expected in rows.items():
            observed = predictions[g][f]
            if set(observed) != set(expected) or any(set(observed[m]) != set(MODES) for m in expected):
                raise ValueError('Missing or foreign frozen inference arms')
            for m, modes in expected.items():
                for mode, request in modes.items():
                    result = observed[m][mode]
                    roles.verify(result)
                    if (not request['fit'] or result['fit'] != request['fit']
                            or result['probe'] != mode or result['field'] != f):
                        raise ValueError('Unbound sampling prediction')


def assess(config, storage, plan, *, products, predictions):
    """Reduce verified inner products and the complete nested return of requests(plan)."""
    grants = requests(plan)
    _complete(grants, predictions)
    if sorted(products) != plan['folds']:
        raise ValueError('Incomplete native product folds')
    native = {}
    for g in plan['folds']:
        native.update(study_assessment._compact(roles.Split(plan['search'], g), products[g]))
    if digest(native) != plan['inputs']['benchmark']:
        raise ValueError('Sampling inputs differ from the released benchmark')
    fields, heads, proofs = {}, {}, {}
    for g, rows in grants.items():
        fields[g], proofs[g] = {}, {}
        for f, requests_by_method in rows.items():
            image, truth, pitch = study_field(f, Path(config['data_root']))
            grids = _grids(image, pitch)
            coarse = grids['coarse']
            row = fields[g][f] = dict(original_pitch_nm=pitch, realized_pitch_nm=coarse[2],
                                      coarse_shape=list(coarse[1].shape), **{mode: {} for mode in MODES})
            proofs[g][f] = {}
            sources = {}
            for m, modes in requests_by_method.items():
                baseline = study_assessment._load(config, storage, products[g][m], f)
                encoded = Procedure(m).encoded
                proofs[g][f][m] = {}
                for mode, request in modes.items():
                    if (mode, encoded) not in sources:
                        sources[mode, encoded] = _source(config, pitch, grids[mode], encoded)
                    source = sources[mode, encoded]
                    prediction = predictions[g][f][m][mode]
                    row[mode][m] = _measure(storage, request, prediction, source, baseline, truth)
                    if encoded:
                        row[mode]['tokens'] = source['grids'][0]['tokens']
                    heads[request['job']] = request['head']
                    proofs[g][f][m][mode] = dict(request=request['receipt'], prediction=prediction['receipt'],
                                                 score=prediction['score'], mask=prediction['mask'], source=source)
    effects = {pair: sampling.effects(fields, *methods) for pair, methods in plan['questions'].items()}
    probe = dict(search=plan['search'], fields=fields, questions=plan['questions'], heads=heads,
                 implementation=encoder.sha256(sampling.__file__), source=plan['inputs']['mechanism'],
                 effects=effects)
    return roles.seal(dict(search=plan['search'], trigger=plan['trigger'], diagnostics=plan['diagnostics'],
                           probe=probe, proofs=proofs, effects=effects))


def _conditions(probe, mechanism, native):
    """Use the registered recurrence rule. Keep unavailable folds separate from observed ties."""
    conditions = {}
    for pair in probe['questions']:
        eligibility = pitch_control.eligibility(probe, pair, mechanism=mechanism, native=native)
        counts = {g: len(rows) for g, rows in probe['fields'].items()}
        changes = {}
        for key in ('coarse_change', 'round_trip_change'):
            effects = {g: eligibility['regions'][g][key] if counts[g] else None for g in sorted(counts)}
            changes[key] = dict(effects=effects, signs=map_evidence.classify_signs(effects))
        # Positive is a loss specific to the working grid. Where both modes lose,
        # that direction cannot be separated from the common information loss.
        losses = {g: None for g in counts}
        for g, row in eligibility['regions'].items():
            if row['coarse_change'] >= 0 or row['round_trip_change'] >= 0:
                losses[g] = -row['coarse_change']
        signs = map_evidence.classify_signs(losses)
        if signs['support'] != sorted(eligibility['triggered']):
            raise ValueError('Grid-specific losses disagree with the frozen comparison')
        conditions[pair] = dict(eligibility, counts=counts, changes=changes,
                                grid_loss=dict(effects=losses, signs=signs))
    return conditions


def _follow(plan, frozen, mechanism, native):
    roles.verify(frozen)
    probe = frozen['probe']
    grants = requests(plan)
    heads = {key: plan['heads'][key]['head'] for m in plan['methods']
             for g, key in plan['control_jobs'][m].items() if plan['fields'][g]}
    if (frozen['search'] != plan['search'] or frozen['trigger'] != plan['trigger']
            or frozen['diagnostics'] != plan['diagnostics'] or probe['questions'] != plan['questions']
            or probe['heads'] != heads or frozen['effects'] != probe['effects']
            or set(probe['effects']) != set(plan['questions'])):
        raise ValueError('Different frozen comparison, controls or release')
    encoder_triggers._complete(plan['fields'], frozen['proofs'])
    for g, rows in grants.items():
        for f, methods in rows.items():
            proof = frozen['proofs'][g][f]
            if set(methods) != set(proof):
                raise ValueError('Incomplete sampling methods')
            for m, modes in methods.items():
                if set(proof[m]) != set(modes) or any(
                        proof[m][mode]['request'] != row['receipt'] for mode, row in modes.items()):
                    raise ValueError('Wrong sampling request or missing probe')
    return _conditions(probe, mechanism, native)


def proposals(search, diagnostics, *, native, probes=None, frozen=None):
    """Offer one indivisible frozen comparison, then only the supported paired training arms."""
    build = study_build.identity(study_build.package())
    study_native_plan._decision(search, diagnostics, native, build)
    raw = diagnostics['mechanisms']
    mechanism = dict(raw, evidence=mechanisms.summarize(raw['fields']))
    screen = _screen(mechanism)
    questions = sampling.questions(mechanism)
    excluded = [dict(comparison=pair, reason='no_opposing_regional_dice', signs=v['signs'])
                for pair, v in screen.items() if pair not in questions]
    briefs, plans, pending, conditions = [], {}, [], {}
    if not questions:
        if frozen is not None:
            raise ValueError('Unrequested frozen sampling assessment')
    else:
        brief, plan = _comparison(diagnostics, native, build, mechanism, questions, screen, probes or {})
        if frozen is None:
            pending.append(dict(id=plan['id'], required='frozen_sampling', fields=plan['fields']))
            briefs.append(brief)
            plans[plan['id']] = plan
        else:
            conditions = _follow(plan, frozen, mechanism, native)
            eligible = {pair: questions[pair] for pair, row in conditions.items() if row['eligible_for_refit']}
            excluded.extend(dict(comparison=pair, reason='no_recurring_grid_specific_loss',
                                 triggered=row['triggered']) for pair, row in conditions.items() if pair not in eligible)
            if eligible:
                brief, plan = _comparison(diagnostics, native, build, mechanism, eligible, screen, probes or {}, frozen)
                briefs.append(brief)
                plans[plan['id']] = plan
    return roles.seal(dict(search=search, diagnostics=diagnostics['receipt'], screen=screen,
                           briefs=briefs, plans=plans, tasks={}, pending=pending, excluded=excluded,
                           frozen=frozen['receipt'] if frozen is not None else None, conditions=conditions))
