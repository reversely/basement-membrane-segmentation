"""Fixed source exclusions and rank fusions for the TEM reference comparison."""
from collections.abc import Mapping

import numpy as np

from nomad_harness import controls
from nomad_harness.data import GROUPS, MARKED


def exclusion(folds, held, field, training):
    """Admit training fields outside both the held and query acquisition groups."""
    if (not isinstance(folds, Mapping) or set(folds) != set(GROUPS) or held not in GROUPS
            or field not in MARKED or type(training) is not bool):
        raise ValueError('Expected the fixed five folds, a marked query and an explicit role')
    for group, split in folds.items():
        if not isinstance(split, Mapping):
            raise ValueError('Invalid fixed partition')
        for key, test in (('train', False), ('test', True)):
            rows = split.get(key)
            expected = {f for f, r in MARKED.items() if (r['group'] == group) == test}
            if (not isinstance(rows, (list, tuple)) or len(rows) != len(expected)
                    or any(not isinstance(f, str) for f in rows) or set(rows) != expected):
                raise ValueError('Incomplete or contaminated fixed partition '+group+'/'+key)
    if field not in folds[held]['train' if training else 'test']:
        raise ValueError('Query field outside its declared role')
    query = MARKED[field]['group']
    return tuple(sorted(f for f in folds[held]['train'] if MARKED[f]['group'] not in (held, query)))


def _midrank(score):
    """Empirical probability below each value plus half its tie probability.

    Sort once. The common distinct case only needs the permutation, a boolean
    adjacency vector and two float64 planes. Only tied runs need expansion.
    """
    order = np.argsort(score, axis=None)
    values = np.asarray(score).reshape(-1)[order]
    n = score.size
    joined = np.zeros(n+1, dtype=bool)
    np.equal(values[:-1], values[1:], out=joined[1:-1])
    del values
    ranks = np.arange(n, dtype=np.float64)
    ranks += .5
    if joined.any():
        # Inclusive, zero-based endpoints of every non-singleton run.
        edges = np.flatnonzero(joined[:-1] != joined[1:])
        left, right = edges[::2], edges[1::2]
        ranks[joined[:-1] | joined[1:]] = np.repeat((left+right+1)*.5, right-left+1)
    ranks /= n
    native = np.empty_like(ranks)
    native[order] = ranks
    return native.reshape(score.shape)


def _blend(base, scratch):
    """Reuse the private secondary rank buffer and round only the final fusion."""
    scratch += base
    scratch *= .5
    return scratch.astype(np.float32)


def maps(middle, without, nearest, mean):
    """Produce six independent native maps from raw M, B, N and G fields.

    Midranks are over each complete field. A shift permutes values and thus
    commutes with midranking. The nearest-only control retains raw scores.
    """
    for score in (middle, without, nearest, mean):
        if (not isinstance(score, np.ndarray) or score.ndim != 2 or not score.size
                or score.shape != middle.shape or score.dtype not in (np.float32, np.float64)
                or any(n % 2 for n in score.shape) or not np.isfinite(score).all()):
            raise ValueError('Require four finite, equally sized floating maps with even dimensions')
    base = _midrank(middle)
    local = _midrank(nearest)
    shifted = _blend(base, controls.half_roll(local))
    primary = _blend(base, local)
    del local
    return dict(local=primary, mean=_blend(base, _midrank(mean)), shift=shifted,
                paired=_blend(base, _midrank(without)), rank=base.astype(np.float32),
                nearest=nearest.astype(np.float32, copy=True, subok=False))
