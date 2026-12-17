"""Export portable numerical evidence without local paths, drawings or credentials."""
import argparse
import json
from pathlib import Path
import re

from nomad_harness.data import ROOT
from nomad_harness.engine import root_for, verify_committed_artifacts
from nomad_harness.ledger import Ledger, digest_bytes, canonical
from nomad_harness.encoder import sha256


def export(run_id):
    if not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',run_id):
        raise ValueError('Invalid run ID')
    root = root_for(run_id)
    config = json.loads((root/'config.json').read_text())
    target = ROOT/'artifacts/reports'/run_id
    target.mkdir(exist_ok=True,parents=True)
    ledger = Ledger(root/'ledger.sqlite')
    try:
        verify_committed_artifacts(ledger)
        if (root/'grid').exists():
            from nomad_harness.grid_evaluation import replay
            if not replay(root,ledger)[0]:
                raise ValueError('Finish the grid comparison before exporting it')
            grid = {p.relative_to(root/'grid').as_posix():json.loads(p.read_text())
                    for pattern in ('*.plan.json','*/results.json')
                    for p in sorted((root/'grid').glob(pattern))}
            save(target/'grid-evidence.json',grid)
        if (root/'grid-actions').exists():
            from nomad_harness.grid_scoring import replay
            if not replay(root,ledger)[0]:
                raise ValueError('Finish the grid interventions before exporting them')
            reports = {p.relative_to(root/'grid-actions').as_posix():json.loads(p.read_text())
                       for p in sorted((root/'grid-actions').glob('*/*/results.json'))}
            save(target/'grid-interventions.json',reports)
        if (root/'grid-repeat').exists():
            from nomad_harness.grid_repeat import evaluate, plan_repeat
            reports = {}
            for plan in plan_repeat(root, ledger):
                directory = root/'grid-repeat'/plan['search']/plan['action']
                result = json.loads((directory/'results.json').read_text())
                jobs = {r['fold']: r for r in ledger.rows('confirmation')
                        if r['search']==plan['search'] and r['method']==plan['grid']['parent']}
                if result['plan']!=plan or evaluate(root, config, plan, result['outputs'], jobs)!=result['results']:
                    raise ValueError('Changed grid repeat')
                reports[directory.relative_to(root/'grid-repeat').as_posix()] = result
            save(target/'grid-repeat.json',reports)
        if (root/'verification').exists():
            reports = {}
            for path in sorted((root/'verification').glob('*/probe/results.json')):
                baseline = path.parents[1]/'evaluation'/'results.json'
                probe = json.loads(path.read_text())
                if probe['baseline'] != sha256(baseline):
                    raise ValueError('Unmatched verification probe')
                reports[path.parents[1].name] = dict(evaluation=json.loads(baseline.read_text()),probe=probe)
            if reports:
                save(target/'operator-evidence.json',reports)
        if (root/'assessment').exists():
            from nomad_harness.adaptive_assessment import replay
            if not replay(root,ledger)[0]:
                raise ValueError('Incomplete paired diagnoses')
            reports = {p.relative_to(root/'assessment').as_posix():json.loads(p.read_text())
                       for p in sorted((root/'assessment').glob('*/*/results.json'))}
            save(target/'assessment-evidence.json',reports)
        if (root/'smooth-review').exists():
            from nomad_harness.smooth_review import replay
            if not replay(root,ledger)[0]:
                raise ValueError('Incomplete smoothing reviews')
            reports = {p.relative_to(root/'smooth-review').as_posix():json.loads(p.read_text())
                       for p in sorted((root/'smooth-review').glob('*/*/*/results.json'))}
            save(target/'smoothing-reviews.json',reports)
        for phase in ('inner','confirmation','native','adaptive'):
            rows = ledger.rows(phase)
            if not rows or any(row['state']!='committed' for row in rows):
                continue
            receipts = {}
            for row in rows:
                record = json.loads(row['receipt'])
                coords = record.pop('training_coordinates',None)
                if coords:
                    record['coordinate_digest'] = digest_bytes(canonical(coords).encode())
                record.pop('encoder_identity',None)
                record['receipt_digest'] = digest_bytes(row['receipt'].encode())
                receipts[row['key']] = record
            save(target/(phase+'-receipts.json'),receipts)
    finally:
        ledger.close()
    for name,pattern in [('controls','T*.json'),('mechanisms','T*.json'),('sampling','T*.json'),
                         ('smoothing','*/*/comparison.json'), ('repeats','T*.json'),
                         ('confirmation','*.json'),('losses','*/results.json'),
                         ('trials','*-brightness.json'),('contrast','*/*/results.json')]:
        data = {p.relative_to(root/name).as_posix():json.loads(p.read_text())
                for p in sorted((root/name).glob(pattern))}
        if data:
            save(target/(name+'-evidence.json'),data)
    review = {}
    for path in sorted((root/'review').glob('*/*/*/T[0-9][0-9].json')):
        result = json.loads(path.read_text())
        proposals = path.with_suffix('.proposals.json')
        if sha256(proposals)!=result['pool_hash']:
            raise ValueError('Corrupt proposal pool')
        record = json.loads(proposals.read_text())
        for mode,values in result['results'].items():
            values['proposals'] = record['worklists'][mode]
        result['excluded_positions'] = record['excluded']
        review[path.relative_to(root/'review').as_posix()] = result
    if review:
        save(target/'review-evidence.json',review)
    trace = root/'retrieval.json'
    if trace.exists():
        stages = json.loads(trace.read_text())
        if stages.keys()!=review.keys() or any(
                item['receipt_hash']!=sha256(root/'review'/key) for key,item in stages.items()):
            raise ValueError('Stale retrieval evidence')
        save(target/'retrieval-evidence.json',stages)
    trial = root/'tangents'/'results.json'
    if trial.exists():
        results = json.loads(trial.read_text())
        for pair,report in results.items():
            search, method = pair.split('/')
            for fold,fields in report['fields'].items():
                for field,record in fields.items():
                    key = f'{search}/{fold}/{method}/{field}.json'
                    path = root/'tangents'/key
                    if (record!=json.loads(path.read_text()) or
                            record['parent']!=sha256(root/'review'/key) or
                            record['proposals']!=sha256(path.with_suffix('.proposals.json'))):
                        raise ValueError('Stale orientation trial')
        save(target/'tangents-evidence.json',results)
    print(run_id,len(review),'image worklists, exported to',target)


def save(path, data):
    temp = path.with_suffix('.pending')
    temp.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
    temp.replace(path)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--id',required=True)
    export(parser.parse_args().id)
