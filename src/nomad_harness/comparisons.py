"""Matched comparisons used by the journal and the controlled training contract."""
import json
from statistics import mean

from .data import GROUPS, MARKED


METRICS = ('dice', 'precision', 'recall')


def average(rows):
    values = list(rows)
    if not values:
        raise ValueError('A comparison needs measured fields')
    return {m: mean(r[m] for r in values) if all(r[m] is not None for r in values) else None
            for m in METRICS}


def effect(before, after):
    return {m: after[m] - before[m] if None not in (before[m], after[m]) else None for m in METRICS}


def compare(before, after, groups):
    groups = sorted(groups)
    expected = {f for f, v in MARKED.items() if v['group'] in groups}
    if (len(set(groups)) != len(groups) or not set(groups) <= set(GROUPS) or
            set(before) != expected or set(after) != expected):
        raise ValueError('Incomplete or unmatched comparison')
    regions = {}
    for group in groups:
        fields = sorted(f for f in expected if MARKED[f]['group'] == group)
        a, b = [average(v[f] for f in fields) for v in (before, after)]
        regions[group] = dict(parent=a, candidate=b, delta=effect(a, b))
    a, b = [average(r[k] for r in regions.values()) for k in ('parent', 'candidate')]
    delta = effect(a, b)
    if delta['dice'] is None:
        raise ValueError('Incomplete Dice endpoint')
    return dict(parent=a, candidate=b, delta=delta, regions=regions, fields=len(expected),
                relative=delta['dice']/a['dice'] if a['dice'] else None,
                wins=sum(r['delta']['dice'] > 0 for r in regions.values()))


def read_training(directory):
    data = {}
    for phase in ('inner', 'adaptive', 'confirmation'):
        records = json.loads((directory / (phase + '-receipts.json')).read_text())
        for key, r in records.items():
            p, search, fold, method, offset = key.split('/')
            training = {f for f, v in MARKED.items() if v['group'] not in (search, fold)}
            validation = {f for f, v in MARKED.items() if v['group'] == fold}
            if (p != phase or fold == search or set(r['train_fields']) != training
                    or set(r['fields']) != validation or r['method'] != method):
                raise ValueError('Unexpected development split')
            arm = data.setdefault((search, method, int(offset)), dict(fields={}, samples={}))
            if fold in arm['samples']:
                raise ValueError('Duplicate fold')
            arm['fields'].update(r['fields'])
            arm['samples'][fold] = r['coordinate_digest']
    return data


def paired(data, search, parent, method, offset=0):
    a, b = [data[search, m, offset] for m in (parent, method)]
    if a['samples'] != b['samples']:
        raise ValueError('Mismatched training coordinates')
    return compare(a['fields'], b['fields'], set(GROUPS)-{search})
