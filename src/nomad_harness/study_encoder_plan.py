"""Private encoder decisions, frozen grid assessment and scheduler-ready comparisons."""
from dataclasses import asdict
from pathlib import Path

import numpy as np

from . import (capacity_control, encoder, encoder_triggers, evidence, finalist, grid_evaluation,
               grid_features, metrics, study_assessment, study_build, study_native_plan,
               study_products, study_queue, study_roles as roles)
from .data import MANIFEST, study_field
from .ledger import canonical, digest_bytes
from .research import digest
from .study_recipe import Procedure


PARENT = 'W+E'
OFFSETS = dict(zip(('half', 'whole'), grid_features.OFFSETS, strict=True))
SHIFTS = {f'{m}@{n}': Procedure(m, grid=grid) for m in ('E', PARENT) for grid, n in OFFSETS.items()}


def _authorization(search, diagnostics, native, build):
    """Bind the native controls, then reconstruct both explanations from the measured fields."""
    study_native_plan._decision(search, diagnostics, native, build)
    decision = diagnostics['encoder']
    roles.verify(decision)
    folds = encoder_triggers._scope(search)
    if (decision['search'] != search or decision['folds'] != folds
            or decision['source'] != digest(diagnostics['mechanisms'])
            or decision['controls'] != digest(diagnostics['controls'])
            or decision['implementation'] != encoder.sha256(encoder_triggers.__file__)
            or decision['grid_operator'] != encoder.sha256(grid_features.__file__)
            or decision['offsets'] != list(grid_features.OFFSETS)
            or decision['core'] != encoder.CORE or decision['token'] != grid_features.TOKEN):
        raise ValueError('Different encoder decision, grid or private comparison')
    encoder_triggers._complete(folds, decision['fields'])
    for g, ids in folds.items():
        heads = encoder_triggers._fits(search, g, native)
        if decision['heads'][g] != heads or decision['coordinates'][g] != heads[PARENT]['coordinates']:
            raise ValueError('Changed original encoder heads')
        for field in ids:
            row = decision['fields'][g][field]
            observed = diagnostics['sources']['fields'][g][field]
            if (row['route_receipt'] != diagnostics['routes'][g][field]['receipt']
                    or row['token'] != native[heads[PARENT]['key']]['feature_cache_hashes'][field]):
                raise ValueError('Different route or feature receipt')
            for method in encoder_triggers.METHODS:
                measured = diagnostics['mechanisms']['fields'][g][field][method]
                arm = row['methods'][method]
                if (arm['review'] != observed['reviews'][method] or arm['score'] != measured['score_hash']
                        or any(arm[k] != measured[k] for k in ('P', 'R', 'F', 'dice', 'precision', 'recall'))):
                    raise ValueError('Changed benchmark, geometry or review identity')
            if row['methods']['shift_E'] != diagnostics['controls']['fields'][g][field]['shift_E']:
                raise ValueError('Changed displaced encoder control')
    return decision


def _support(decision):
    """Count a distinct region once per signed observation, never pool different endpoints."""
    grid, surviving = {}, {k: [] for k in encoder_triggers.REACH}
    for g, fields in decision['fields'].items():
        rows = {f: v['methods'] for f, v in fields.items()}
        region = decision['regions'][g]
        aligned = encoder_triggers._alignment(rows)
        if any(region['alignment_actions' if k == 'actions' else k] != v for k, v in aligned.items()):
            raise ValueError('Changed regional displacement evidence')
        for endpoint, response in aligned['responses'].items():
            if response in ('partial', 'survived'):
                surviving[endpoint].append(g)
            if response in ('partial', 'removed'):
                for loss in aligned['losses']:
                    grid.setdefault(('W+E vs W', endpoint+'_alignment_'+loss), []).append(g)
        for other in ('W', 'E'):
            geometry = encoder_triggers._geometry(rows, other)
            pair = 'W+E vs '+other
            if geometry != region['geometry'][pair]:
                raise ValueError('Changed regional grid geometry')
            if geometry['status'] == 'persistent':
                grid.setdefault((pair, 'persistent_route_loss'), []).append(g)
    surviving = {k: sorted(v) for k, v in surviving.items()}
    recurring = {k: v for k, v in surviving.items() if len(v) >= 2}
    expansion = decision['training']['N']
    if (decision['grid'] != sorted({g for regions in grid.values() for g in regions})
            or decision['surviving'] != surviving or expansion['endpoints'] != recurring
            or expansion['eligible'] != bool(recurring) or decision['refit_expansion'] != bool(recurring)
            or expansion['width'] != encoder.CHANNELS or expansion['projection_seed'] != capacity_control.SEED
            or expansion['new_fits'] != (len(decision['folds']) if recurring else 0)):
        raise ValueError('Unmatched grid or expansion authorization')
    return ([dict(parent=PARENT, family='G', comparison=pair, cause=cause, regions=sorted(groups))
             for (pair, cause), groups in sorted(grid.items())],
            [dict(parent=PARENT, family='N', comparison='shift_E vs W', cause=k+'_survives', regions=v)
             for k, v in sorted(recurring.items())])


def _question(stage):
    if stage == 'grid':
        return ('Route preference in fixed interiors and one-token seam bands',
                dict(origin='Only the half-token offset reverses the interior gain or loss',
                     seam='Both offsets reduce route preference near seams',
                     unresolved='Neither registered contrast separates the explanations'))
    if stage == 'capacity':
        return ('Recovery and faint reach with matched nonlinear channel count',
                dict(capacity='Native expansion reproduces the surviving encoder benefit',
                     representation='Native expansion falls short of the aligned encoder'))
    if stage == 'average':
        return ('Interior route preference after averaging native and half-token scores',
                dict(origin='Averaging improves interior preference over the original grid',
                     alternative='Averaging leaves interior preference unchanged or lower'))
    if stage == 'overlap':
        return ('Seam route preference with overlapping cores',
                dict(seam='Overlap improves seam preference over the original grid',
                     alternative='Overlap leaves seam preference unchanged or lower'))
    raise ValueError('Unsupported encoder comparison')


def _comparison(decision, native, build, stage, support, probes, prior=None):
    search, folds = decision['search'], sorted(decision['folds'])
    family = 'N' if stage == 'capacity' else 'G'
    controls = [PARENT, 'W']
    if stage == 'grid':
        recipes = SHIFTS
        controls.append('E')
    elif stage == 'capacity':
        recipes = {'N': Procedure('N')}
    else:
        recipes = {PARENT+'@'+stage: Procedure(PARENT, grid=stage)}
    arms = list(recipes)
    procedures = {m: p.record() for m, p in recipes.items()}
    procedures.update({m: Procedure(m).record() for m in controls})
    control_jobs = {m: {g: study_queue.identity(roles.Split(search, g), m) for g in folds} for m in controls}
    receipts = {m: {g: native[key]['receipt_digest'] for g, key in mapping.items()}
                for m, mapping in control_jobs.items()}
    operations = {m: digest(dict(method=m, procedure=procedures[m], build=build)) for m in arms}
    specs = {m: dict(kind='fit' if family == 'N' else 'map', operation=op) for m, op in operations.items()}
    specs.update({m: dict(kind='reuse', receipts=values) for m, values in receipts.items()})
    pairs = [[m, c] for m, recipe in recipes.items() for c in ('W', recipe.method if family == 'G' else PARENT)]
    if stage == 'grid':
        pairs.extend([[m, 'W'] for m in ('E', PARENT)])
    check, predictions = _question(stage)
    trigger = digest(dict(decision=decision['receipt'], stage=stage, support=support, prior=prior))
    identifier = '-'.join(('encoder', search, stage, trigger))
    inputs = dict(benchmark=digest(native), controls=digest(receipts), source=build,
                  encoder=decision['implementation'], grid=decision['grid_operator'])
    if prior:
        inputs['offsets'] = prior
    brief = dict(id=identifier, search=search, family=family, parent=PARENT,
                 reference=study_native_plan._signature(PARENT, build), inputs=inputs,
                 evidence=trigger, primary='whole_field_dice', mechanism_check=check,
                 predictions=predictions, compatible=sorted(predictions), support=support,
                 splits=folds, changes=[family], mandatory=False, arms=specs, comparisons=pairs,
                 prerequisites={'frozen_offsets': 'passed'} if prior else {},
                 probes={op: probes[op] for op in operations.values() if op in probes})
    plan = roles.seal(dict(id=identifier, search=search, family=family, trigger=trigger,
                           stage=stage, parent=PARENT, arms=arms, folds=folds,
                           fits=len(folds) if family == 'N' else 0, controls=controls,
                           control_jobs=control_jobs, control_receipts=receipts,
                           parent_receipts=receipts[PARENT], procedures=procedures, operations=operations,
                           builds={m: build for m in arms}, revisions={m: None for m in arms},
                           implementation=None, prior=prior, comparisons=pairs, matched_control=None,
                           required_probe=None, brief=digest(brief)))
    return brief, plan


def _follow(decision, grid):
    roles.verify(grid)
    follow = grid['follow']
    roles.verify(follow)
    if (not decision['grid'] or grid['search'] != decision['search']
            or follow['source'] != decision['receipt'] or follow['folds'] != decision['folds']
            or follow['implementation'] != decision['implementation']
            or follow['offset'] != grid_features.OFFSETS[0] or follow['stride'] != encoder.CORE//2
            or follow['parent_heads'] != {g: v[PARENT]['head'] for g, v in decision['heads'].items()}):
        raise ValueError('Grid comparison does not belong to this encoder decision')
    encoder_triggers._complete(decision['folds'], grid['fields'])
    for g, rows in grid['fields'].items():
        for f, field in rows.items():
            if digest(field) != follow['inputs'][g][f]['grid']:
                raise ValueError('Changed grid field')
    replay = grid_evaluation.summarize(grid['fields'], decision['search'])
    if replay['actions'] != follow['actions'] or replay['regions'] != follow['regions']:
        raise ValueError('Grid actions differ from paired route changes')
    causes = dict(average='interior_reversal', overlap='both_offsets_disrupt_seams')
    return {name: [dict(parent=PARENT, family='G', comparison='W+E vs W' if name == 'average'
                        else 'offsets vs W+E', cause=causes[name], regions=groups)]
            for name, groups in replay['actions'].items() if groups}


def proposals(search, diagnostics, *, native, probes=None, grid=None):
    """Return proposals only. The caller owns the resource limits and reservations."""
    build = study_build.identity(study_build.package())
    decision = _authorization(search, diagnostics, native, build)
    shifts, expansion = _support(decision)
    briefs, plans, pending, excluded = [], {}, [], []

    def add(stage, support, prior=None):
        brief, plan = _comparison(decision, native, build, stage, support, probes or {}, prior)
        briefs.append(brief)
        plans[plan['id']] = plan

    if grid is not None:
        for stage, support in _follow(decision, grid).items():
            add(stage, support, grid['follow']['receipt'])
    elif shifts:
        add('grid', shifts)
        pending.append(dict(required='frozen_offsets', regions=decision['grid']))
    if expansion:
        add('capacity', expansion)
    else:
        excluded.append(dict(family='N', reason='no_recurring_surviving_endpoint',
                             surviving=decision['surviving']))
    for key in ('pending_displacement', 'pending_geometry'):
        if decision[key]:
            pending.append(dict(required=key, regions=decision[key]))
    return roles.seal(dict(search=search, diagnostics=diagnostics['receipt'], encoder=decision['receipt'],
                           briefs=briefs, plans=plans, tasks={}, pending=pending, excluded=excluded,
                           grid=grid['receipt'] if grid is not None else None))


def jobs(plan):
    """Create only new operations. A shifted E arm reuses E, a shifted joint arm reuses W+E."""
    roles.verify(plan)
    specs = []
    for fold in plan['folds']:
        split = roles.Split(plan['search'], fold, 'adaptive')
        for arm in plan['arms']:
            procedure = Procedure(**plan['procedures'][arm])
            parent = None if procedure == procedure.head else plan['control_jobs'][procedure.method][fold]
            spec = study_queue.procedure(split, arm, procedure, plan['builds'][arm], reuse=parent)
            if digest({k: spec[k] for k in ('method', 'procedure', 'build')}) != plan['operations'][arm]:
                raise ValueError('Different registered encoder operation')
            specs.append(spec)
    return specs


def _shifted_product(storage, split, name, item, parent, build):
    """The queue calibrates the transformed map while retaining the exact original head."""
    study_products.verify_product(storage, item)
    recipe = SHIFTS[name]
    fitted, record = item['fitted'], item['record']
    source, original = parent['fitted'], parent['record']
    signature = dict(method=name, procedure=recipe.record(), build=build)
    if (fitted['split'] != asdict(split) or fitted['procedure'] != recipe.record()
            or fitted['build'] != build or fitted['frozen_from'] != source['receipt']
            or fitted['state'] != source['state'] or fitted['threshold'] != record['threshold']
            or fitted['coordinate_digest'] != original['coordinate_digest']
            or record['source_digest'] != digest(signature) or set(item['predictions']) != set(split.targets)
            or any(record[k] != original[k] for k in ('runtime_digest', 'fitted_state_hash', 'encoder_identity',
                                                       'measurement_version', 'training_coordinates'))):
        raise ValueError('Different grid procedure, parent, training coordinates or frozen state')
    finalist._fold(record, split.search, split.fold, name, split.offset)
    cache = record['feature_cache_hashes']
    if set(cache) != set(split.training) | set(record['validation_fields']):
        raise ValueError('Incomplete shifted features')
    for field, token in cache.items():
        plane = fitted['sources'][field] if field in split.training else item['predictions'][field]['source']
        if (plane['grids'] != [dict(offset=OFFSETS[recipe.grid], stride=encoder.CORE, tokens=token)]
                or plane['working_shape'] != MANIFEST['shape_yx'] or plane['working_image'] != plane['image']
                or plane['working_pitch_nm'] != plane['pitch_nm'] or plane['encoder'] != digest(record['encoder_identity'])):
            raise ValueError('Shifted feature grid, physical calibration or encoder changed')


def _shifted_map(config, storage, product, field, truth, parent_threshold):
    prediction, record = product['predictions'][field], product['record']
    score, mask = study_products.verified_prediction(config, storage, product['fitted'], field, prediction)
    path = Path(storage)/'objects'/(product['artifact_hash']+'.npz')
    with np.load(path, allow_pickle=False) as maps:
        if sorted(maps.files) != sorted(record['validation_fields']):
            raise ValueError('Unexpected fields in shifted score archive')
        original = maps[field]
        if (original.dtype != score.dtype or original.shape != score.shape
                or original.tobytes() != score.tobytes() or np.ptp(score) == 0):
            raise ValueError('Changed shifted score array')
    counts = metrics.binary_metrics(mask, truth)
    if counts != record['fields'][field]:
        raise ValueError('Transformed calibration counts changed')
    return score, dict(product=product['receipt'], prediction=prediction['receipt'],
                       parent_threshold=parent_threshold, threshold=record['threshold'], counts=counts,
                       logits=digest_bytes(score.tobytes()), mask=digest_bytes(mask.tobytes()))


def _checked_grid(decision, fields, tokens, partitions, originals):
    follow = encoder_triggers.follow_up(decision, fields=fields, tokens=tokens,
                                        partitions=partitions, jobs=originals)
    return roles.seal(dict(search=decision['search'], fields=fields, follow=follow))


def grid_result(config, storage, search, diagnostics, *, native_products, products):
    """Consume committed Queue.products from the original and frozen-offset comparisons only."""
    folds = encoder_triggers._scope(search)
    if (set(native_products) != set(folds) or set(products) != set(folds)
            or any(set(arms) != set(SHIFTS) for arms in products.values())):
        raise ValueError('Incomplete or foreign frozen grid comparison')
    native = {}
    for g in folds:
        native.update(study_assessment._compact(roles.Split(search, g), native_products[g]))
    build = study_build.identity(study_build.package())
    decision = _authorization(search, diagnostics, native, build)
    if not _support(decision)[0]:
        raise ValueError('No authorized grid comparison')
    fields, tokens, partitions, originals = {}, {}, {}, {}
    for g, ids in folds.items():
        split, baseline, shifted = roles.Split(search, g, 'adaptive'), native_products[g], products[g]
        fields[g], tokens[g], partitions[g], originals[g] = {}, {}, {}, {}
        for name, recipe in SHIFTS.items():
            _shifted_product(storage, split, name, shifted[name], baseline[recipe.method], build)
        for offset in grid_features.OFFSETS:
            if (shifted[f'E@{offset}']['record']['feature_cache_hashes']
                    != shifted[f'W+E@{offset}']['record']['feature_cache_hashes']):
                raise ValueError('Different encoder tokens across matched shifted heads')
        # Queue.products exposes committed rows only. Reconstruct the reader's original
        # job identity, retaining both the archive hash and the individual plane hashes.
        for m in encoder_triggers.METHODS:
            product = baseline[m]
            originals[g][m] = dict(key=study_queue.identity(roles.Split(search, g), m), state='committed',
                                    receipt=canonical(product['record']), artifact_hash=product['artifact_hash'],
                                    score_hashes={})
        for f in ids:
            image, truth, pitch = study_field(f, Path(config['data_root']))
            ref = evidence.reference(image, truth, pitch)
            zones = grid_evaluation.partition(ref, truth.shape)
            partitions[g][f] = encoder_triggers._partition(f, truth, ref, zones)
            sources = tokens[g][f] = {'0': baseline[PARENT]['record']['feature_cache_hashes'][f]}
            observed, calibrated = {}, {}
            for m in encoder_triggers.METHODS:
                score, _ = study_assessment._load(config, storage, baseline[m], f)
                originals[g][m]['score_hashes'][f] = digest_bytes(score.tobytes())
                observed[m] = grid_evaluation.evaluate_map(score, baseline[m]['record']['threshold'], truth, ref, zones)
            for name, recipe in SHIFTS.items():
                item = shifted[name]
                sources[str(OFFSETS[recipe.grid])] = item['record']['feature_cache_hashes'][f]
                threshold = baseline[recipe.method]['record']['threshold']
                score, calibrated[name] = _shifted_map(config, storage, item, f, truth, threshold)
                observed[name] = grid_evaluation.evaluate_map(score, threshold, truth, ref, zones)
            fields[g][f] = dict(field=f, scores=observed, tokens=sources, calibrated=calibrated,
                                heads={m: baseline[m]['record']['fitted_state_hash'] for m in encoder_triggers.METHODS},
                                route_ids=zones['ids'], route_seam=zones['route_seam'].tolist(),
                                implementation=encoder.sha256(grid_evaluation.__file__))
    return _checked_grid(decision, fields, tokens, partitions, originals)
