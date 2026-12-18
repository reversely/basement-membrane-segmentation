#!/usr/bin/env python3
"""Add traceable Phase 4 explanatory records to a completed fixed benchmark."""
import argparse
import gzip
import hashlib
import json
import time
from pathlib import Path

from nomad_harness.data import MARKED, study_field
from nomad_harness.engine import root_for, verify_committed_artifacts
from nomad_harness.evidence import reference, evaluate
from nomad_harness.ledger import Ledger
import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--id', required=True)
    args = parser.parse_args()
    if not args.id.replace('-', '').replace('_', '').isalnum():
        parser.error('Invalid run ID')
    root = root_for(args.id)
    config = json.loads((root/'config.json').read_text())
    if config['profile'] != 'native-benchmark':
        raise ValueError('This exporter is for the fixed native benchmark only')
    ledger = Ledger(root/'ledger.sqlite')
    if ledger.state()['state'] != 'complete':
        raise ValueError('Wait for complete benchmark before exporting explanatory results')
    verify_committed_artifacts(ledger)
    rows = ledger.rows()
    ledger.close()
    output = root/'evidence'; output.mkdir(exist_ok=True)
    summary = {'scope': 'Fixed benchmark explanatory endpoints; no adaptive decisions',
               'implementation_sha256': hashlib.sha256(Path(__file__).resolve().parents[1].joinpath('src/nomad_harness/evidence.py').read_bytes()).hexdigest(),
               'fields': {}, 'route_totals': {}}
    started = time.monotonic()
    for field, entry in MARKED.items():
        image, truth, pitch = study_field(field, Path(config['data_root']))
        ref = reference(image, truth, pitch)
        for row in rows:
            if row['search'] != entry['group']:
                continue
            receipt = json.loads(row['receipt'])
            with np.load(root/'objects'/(row['artifact_hash']+'.npz'), allow_pickle=False) as archive:
                scores = archive[field]
            result = evaluate(scores, truth, ref, receipt['threshold'])
            result['parent_score_hash'] = row['artifact_hash']
            result['binary_metrics'] = receipt['fields'][field]
            filename = f'{field}-{row["method"]}.json.gz'
            with gzip.open(output/filename, 'wt') as stream:
                json.dump(result, stream, allow_nan=False)
            primary = result['areas']['0.02']
            summary['fields'].setdefault(field, {})[row['method']] = {
                **receipt['fields'][field], 'R': primary['R'], 'F': primary['F'],
                'P': result['routes']['1000:0']['P'],
                'profile_error': primary['profiles']['summary']['all']['median_absolute_error'],
                'eligible_sites': primary['profiles']['summary']['all']['eligible'],
                'reached_sites': primary['profiles']['summary']['all']['reached'],
                'route_count': result['routes']['1000:0']['eligible'],
                'artifact': filename, 'artifact_sha256': hashlib.sha256((output/filename).read_bytes()).hexdigest()}
            if row['method'] == 'L':
                for key, routes in result['routes'].items():
                    summary['route_totals'][key] = summary['route_totals'].get(key, 0)+routes['eligible']
            print(json.dumps({'field': field, 'method': row['method'],
                              'seconds': round(time.monotonic()-started, 2)}), flush=True)
    expected = {'500:0': 510, '1000:0': 238, '2000:0': 105, '1000:0.5': 213}
    if 'L' in config['methods'] and summary['route_totals'] != expected:
        raise ValueError(f'Route inventory mismatch: {summary["route_totals"]}')
    summary['wall_seconds'] = time.monotonic()-started
    (output/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()
