"""Read only saved T28-search outputs. Never call a model or choose a threshold."""
import argparse
import gzip
import json
from pathlib import Path
import re
import sqlite3
from statistics import mean
import sys

import numpy as np

ROUND = Path(__file__).resolve().parent
sys.path.insert(0, str(ROUND.parents[5] / 'src'))
from nomad_harness import evidence
from nomad_harness.data import GROUPS, MARKED, ROOT, study_field
from nomad_harness.encoder import sha256
from nomad_harness.grid_inference import verified_score
from nomad_harness.metrics import binary_metrics


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def measure(score, threshold, truth, ref):
    mask = score >= threshold
    continuity = evidence.continuity(mask, truth, ref)
    longest = [r['longest_missed_nm'] for r in continuity['chains']]
    lengths, missed = [], []
    for path in ref['paths']:
        steps = np.linalg.norm(np.diff(path, axis=0), axis=1) * ref['pitch']
        weights = (np.r_[0, steps] + np.r_[steps, 0])/2
        lengths.append(float(steps.sum()))
        missed.append(float(weights[~mask[tuple(path.astype(int).T)]].sum()))
    if not longest or len(longest) != len(lengths):
        raise ValueError('Missing chain measurements')
    return dict(**binary_metrics(mask, truth), threshold=threshold, chain_count=len(lengths),
                missed_components=int(continuity['completely_missed_components']),
                chains_affected=sum(l > 0 for l in longest), longest_nm=max(longest),
                mean_longest_nm=mean(longest), missed_nm=sum(missed), length_nm=sum(lengths),
                per_chain_longest_nm=longest)


def paired(root, db, search, fold, first, repeat, phase, data, cache):
    is_first = phase == 'inner'
    offset = 0 if is_first else repeat['plan']['offset']
    parent = first['plan']['parent']
    key = f'{phase}/{search}/{fold}/{parent}/{offset}'
    job = db.execute("SELECT artifact_hash,receipt FROM jobs WHERE key=? AND state='committed'", (key,)).fetchone()
    if job is None:
        raise ValueError('Missing matched parent ' + key)
    original = json.loads(job['receipt'])
    path = root / 'objects' / (job['artifact_hash'] + '.npz')
    if sha256(path) != job['artifact_hash']:
        raise ValueError('Parent map checksum failed')
    after = first['calibration'][fold] if is_first else repeat['outputs'][fold]
    expected = sorted(f for f, m in MARKED.items() if m['group'] == fold)
    training = sorted(f for f, m in MARKED.items() if m['group'] not in (search, fold))
    if (sorted(after['fields']) != expected or sorted(original['fields']) != expected
            or sorted(original['train_fields']) != training or sorted(after['training']) != training):
        raise ValueError('Unmatched evaluation or training fields')
    if is_first:
        head = after['head']
        if after['parent'] != key:
            raise ValueError('Wrong first-draw head')
    else:
        arm = repeat['plan']['arms'][parent][fold]
        head = arm['head']
        if arm['parent'] != job['artifact_hash'] or original['threshold'] != after['original_threshold']:
            raise ValueError('Changed second-draw comparator')
    if head != original['fitted_state_hash']:
        raise ValueError('Grid change changed the fitted head')
    fields = {}
    with np.load(path, allow_pickle=False) as scores:
        if sorted(scores.files) != expected:
            raise ValueError('Wrong prediction set')
        for f in expected:
            print('Measuring', key, f, flush=True)
            if f not in cache:
                image, truth, pitch = study_field(f, data)
                cache[f] = truth, evidence.reference(image, truth, pitch)
            truth, ref = cache[f]
            a = measure(scores[f], original['threshold'], truth, ref)
            b = measure(verified_score(root, f, after['fields'][f]), after['threshold'], truth, ref)
            if is_first:
                item = first['fields'][fold][f]
                expected_metrics = item['assessment']['methods'][item['method']]
                details = root/'grid-actions'/search/'overlap'/fold/(f+'.json.gz')
                if sha256(details) != item['assessment']['details']:
                    raise ValueError('First-draw diagnostics checksum differs')
                prior = json.loads(gzip.decompress(details.read_bytes()))['diagnostics']['binary_continuity']
                if b['per_chain_longest_nm'] != [c['longest_missed_nm'] for c in prior['chains']]:
                    raise ValueError('Recorded and measured first-draw lengths disagree')
            else:
                expected_metrics = repeat['results']['fields'][fold][f]['changed']
            if any(a[k] != original['fields'][f][k] or b[k] != expected_metrics[k]
                   for k in ('dice','precision','recall','painted','predicted','intersection')):
                raise ValueError('Mask counts or scores disagree')
            diffs = [y-x for x,y in zip(a['per_chain_longest_nm'],b['per_chain_longest_nm'],strict=True)]
            fields[f] = dict(parent=a, overlap=b, score=after['fields'][f]['artifact'],
                longer=sum(d > 0 for d in diffs), shorter=sum(d < 0 for d in diffs),
                delta=dict(mean_longest_nm=mean(diffs), **{k:b[k]-a[k] for k in (
                    'dice','precision','recall','missed_nm','longest_nm','missed_components','chains_affected')}))
    return dict(parent=key, head=head, parent_scores=job['artifact_hash'], fields=fields,
                delta={k:mean(r['delta'][k] for r in fields.values()) for k in fields[expected[0]]['delta']})


def audit(study, search):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', study) or search not in GROUPS:
        raise ValueError('Invalid development scope')
    root = ROOT / '.nomad' / study
    config = read(root/'config.json')
    first_path, repeat_path = [root/k/search/'overlap'/'results.json' for k in ('grid-actions','grid-repeat')]
    first, repeat = read(first_path), read(repeat_path)
    folds = sorted(set(GROUPS)-{search})
    if (config.get('scope')!='development' or first['plan']['search']!=search
            or sorted(first['calibration'])!=folds or sorted(repeat['outputs'])!=folds
            or first['plan'] != repeat['plan']['grid'] or sha256(first_path)!=repeat['plan']['original']):
        raise ValueError('Unexpected matched comparison')
    db = sqlite3.connect((root/'ledger.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
    db.row_factory = sqlite3.Row
    draws, cache = {}, {}
    try:
        for phase in ('inner','confirmation'):
            regions = {g: paired(root, db, search, g, first, repeat, phase, Path(config['data_root']), cache)
                       for g in folds}
            positive = [g for g, r in regions.items() if r['delta']['mean_longest_nm'] > 0]
            draws[phase] = dict(regions=regions, longer_in=positive,
                delta={k:mean(r['delta'][k] for r in regions.values()) for k in regions[folds[0]]['delta']})
            print(phase, 'longer in', positive, 'mean changes', draws[phase]['delta'],flush=True)
    finally:
        db.close()
    return dict(study=study, excluded=search, draws=draws, recurrent=len(draws['inner']['longer_in'])>=2,
                sources=dict(first=sha256(first_path), second=sha256(repeat_path),
                             measurement=sha256(evidence.__file__), script=sha256(__file__)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--id',required=True)
    parser.add_argument('--search',required=True)
    args = parser.parse_args()
    recorded = audit(args.id, args.search)
    path = ROUND/'lengths.json'
    if path.exists():
        if recorded != read(path):
            raise ValueError('Length audit differs from the published record')
    else:
        with path.open('x',encoding='utf-8',newline='\n') as handle:
            json.dump(recorded, handle, indent=2, allow_nan=False)
            handle.write('\n')
