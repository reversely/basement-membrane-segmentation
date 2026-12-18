"""Verify frozen route inventories and signed repeat offsets on the real export."""

import argparse
import json
from pathlib import Path

import numpy as np

from nomad_harness.data import MANIFEST, MARKED, study_field
from nomad_harness.geometry import thin, chains, routes
from interplane.paths import locations

parser = argparse.ArgumentParser()
parser.add_argument('--data-root', type=Path, default=locations()['data'])
args = parser.parse_args()
settings = [(500, 0, 510), (1000, 0, 238), (2000, 0, 105), (1000, .5, 213)]
counts = {f'{length}:{offset}': 0 for length, offset, _ in settings}
fields, primary = {}, {}
for field in MARKED:
    _, mask, pitch = study_field(field, args.data_root)
    paths = list(chains(thin(mask)))
    fields[field] = {}
    for length, offset, _ in settings:
        triples = list(routes(paths, pitch, length, offset))
        key = f'{length}:{offset}'
        fields[field][key] = len(triples)
        counts[key] += len(triples)
        if length == 1000 and offset == 0:
            primary[field] = np.asarray(triples)
    print(field, fields[field], flush=True)
for length, offset, expected in settings:
    key = f'{length}:{offset}'
    if counts[key] != expected:
        raise ValueError(f'Route inventory mismatch {key}: {counts[key]} != {expected}')
repeats = []
for pair in MANIFEST['repeat_translations']:
    translated = primary[pair['source']] + np.array([pair['add_row_px'], pair['add_col_px']])
    eligible = int(np.all((translated >= 0) & (translated <= 2047), axis=(1, 2, 3)).sum())
    if eligible != pair['eligible_route_count']:
        raise ValueError(f'Signed repeat mismatch: {pair["source"]}: {eligible}')
    repeats.append({**pair, 'verified_eligible': eligible})
result = {'total_routes': counts, 'fields': fields, 'repeats': repeats, 'status': 'passed'}
(args.data_root / 'geometry-audit.json').write_text(json.dumps(result, indent=2))
print('All route totals and signed repeat eligible counts match the handoff')
