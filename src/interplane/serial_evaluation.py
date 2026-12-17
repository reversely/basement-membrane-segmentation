"""Post-seal localization evaluation on the one independently marked serial face."""
from pathlib import Path

import numpy as np

from nomad_harness.trial_control import digest


def variant(block, grid):
    return f'block-{block}-{grid}'


def product(folder, arm, field):
    return Path(folder)/f'{arm}-{field}.npy'


def _load(folder, arm, field, shape, dtype):
    a = np.load(product(folder, arm, field), mmap_mode='r', allow_pickle=False)
    if a.shape != tuple(shape) or a.dtype != np.dtype(dtype):
        raise ValueError('Invalid native product '+arm+' '+field)
    return a


def audit_plane(folder, record, design, binding):
    """Reconstruct every decision independently of the inference accumulator."""
    shape = tuple(record['shape'])
    folds = sorted(binding['folds'])
    stack = (len(folds), *shape)
    coverage = {}
    for block in design['blocks']:
        for grid in design['grids']:
            arm = variant(block, grid)
            scores = _load(folder, arm, 'scores', stack, np.float32)
            decisions = _load(folder, arm, 'decisions', stack, bool)
            fraction = _load(folder, arm, 'fraction', shape, np.float32)
            mask = _load(folder, arm, 'mask', shape, bool)
            votes = np.zeros(shape, np.uint8)
            for i, fold in enumerate(folds):
                threshold = binding['folds'][fold]['heads'][str(block)]['thresholds'][grid]
                if not np.isfinite(scores[i]).all() or not np.array_equal(scores[i]>=threshold, decisions[i]):
                    raise ValueError('Published cutoff fails to reproduce a source vote')
                votes += decisions[i]
            if (not np.array_equal(votes*2>len(folds), mask)
                    or not np.array_equal((votes/len(folds)).astype(np.float32), fraction)):
                raise ValueError('Vote fraction or majority does not reconstruct from fold scores')
            coverage[arm] = dict(votes=np.bincount(votes.ravel(), minlength=len(folds)+1).tolist(),
                                 selected=int(np.count_nonzero(mask)), pixels=int(mask.size))
    return dict(name=record['name'], input=record['array_sha256'], coverage=coverage)


def scores(truth, mask):
    if truth.dtype!=np.bool_ or mask.dtype!=np.bool_ or mask.shape!=truth.shape or truth.ndim!=2:
        raise ValueError('Localization requires equally shaped native binary images')
    positive = int(np.count_nonzero(truth))
    if not positive:
        raise ValueError('A missing drawing cannot serve as a negative field')
    selected = int(np.count_nonzero(mask))
    tp = int(np.count_nonzero(truth & mask))
    return dict(tp=tp, fp=selected-tp, fn=positive-tp, tn=int(mask.size)-positive-selected+tp,
                dice=2*tp/(selected+positive), recall=tp/positive,
                precision=tp/selected if selected else None)


def contrast(truth, masks, measures, candidate, control):
    diff = {}
    rel = {}
    for metric in ('dice', 'precision', 'recall'):
        a, b = measures[candidate][metric], measures[control][metric]
        diff[metric] = a-b if a is not None and b is not None else None
        rel[metric] = diff[metric]/b if b and a is not None else None
    recovered = int(np.count_nonzero(truth & masks[candidate] & ~masks[control]))
    lost = int(np.count_nonzero(truth & masks[control] & ~masks[candidate]))
    if recovered-lost != measures[candidate]['tp']-measures[control]['tp']:
        raise ValueError('The paired counts disagree with the overlap measurements')
    return dict(candidate=candidate, control=control, recovered=recovered, lost=lost,
                delta=diff, relative=rel)


def evaluate(root, inventory, design, sealed, folders):
    """Only this phase opens the marked file and the earlier detector mask."""
    from .serial_sources import baseline, truth

    names = [x['name'] for x in inventory['planes']]
    held = inventory['held']['name']
    if (set(names)!=set(folders) or set(names)!=set(sealed) or held not in names
            or held!=design['held'] or len(names)!=len(set(names))):
        raise ValueError('All distinct serial predictions must be committed before revealing the mark')
    for record in inventory['planes']:
        entry = sealed[record['name']]
        if not entry['products'] or not entry['receipt'] or entry['input']!=record['array_sha256']:
            raise ValueError('Missing or mismatched serial prediction receipt')
    actual = truth(root, inventory)
    masks = {'prior':baseline(root, inventory)}
    for key in design['arms']:
        masks[key] = _load(folders[held], key, 'mask', actual.shape, bool)
    measured = {k:scores(actual, v) for k,v in masks.items()}
    prior = design['serial_baseline']
    if any(measured['prior'][k]!=prior[k] for k in ('dice','precision','recall')):
        raise ValueError('The prior mask failed to reproduce its published localization scores')
    middle, final = design['blocks']
    original, overlap = design['grids']
    primary = variant(middle, overlap)
    comparisons = {}
    def compare(label, a, b):
        comparisons[label] = contrast(actual, masks, measured, a, b)
    for block in design['blocks']:
        compare('grid-'+str(block), variant(block,overlap), variant(block,original))
        for grid in design['grids']:
            key = variant(block, grid)
            compare(key+'-vs-prior', key, 'prior')
    for grid in design['grids']:
        compare('depth-'+grid, variant(middle,grid), variant(final,grid))
    interaction = comparisons['depth-'+overlap]['delta']['dice']-comparisons['depth-'+original]['delta']['dice']
    controls = ['prior',variant(final,overlap),variant(middle,original)]
    return dict(held=held, seal=digest(sealed), scores=measured, comparisons=comparisons,
                candidate=primary, controls=controls, dice_interaction=interaction,
                prediction_met=all(measured[primary]['dice']>measured[k]['dice'] for k in controls))
