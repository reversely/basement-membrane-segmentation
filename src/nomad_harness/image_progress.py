"""Read-only previews for published development comparisons."""

from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3

import numpy as np

from .data import GROUPS, MARKED, study_field
from .encoder import sha256
from .valency import digest


OVERLAP_OPERATORS = ('five-region','five-combinations','fixed-loss','refinement-transfer','site-control',
                     'objective-matrix','paired-draw')
FIELD_PREDICTION_OPERATORS = ('prompt-transfer','refinement','refinement-transfer','secondary-fusion')


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def release(project, name):
    if not re.fullmatch(r'[a-z0-9-]{1,64}', name):
        raise ValueError('Invalid comparison name')
    published = project/'docs'/'progress'/'experiments'/name
    root = project/'.nomad'/'trials'/name
    if not (published/'results.json').is_file() or not (root/'ledger.sqlite').is_file():
        raise PermissionError('Comparison images require a published local result')
    registration = read(published/'registration.json')
    record = read(published/'results.json')
    identity = digest(registration)
    if record['registration']!=identity or record['result_digest']!=digest(record['results']):
        raise ValueError('Changed comparison release')
    return root, registration['design'], record, identity


def score_rows(root, identity):
    with closing(sqlite3.connect((root/'ledger.sqlite').as_uri()+'?mode=ro', uri=True, timeout=.5)) as db:
        if db.execute('SELECT state,manifest_hash FROM study').fetchone()!=('complete',identity):
            raise PermissionError('Comparison is still sealed')
        return db.execute("""
            SELECT key,fold,method,attempt,artifact_hash,receipt FROM jobs
            WHERE phase='predict' AND state='committed'
        """).fetchall()


def released_case(design, record, arm=None):
    result = record['results']
    candidate = result.get('candidate','') if arm is None else arm
    if not isinstance(candidate,str) or not re.fullmatch(r'[a-z0-9-]+',candidate):
        raise ValueError('Invalid published prediction arm')
    if design.get('operator') in ('five-combinations','objective-matrix'):
        case = result.get('cases',{}).get(candidate)
        if (not candidate.startswith('overlap-') or candidate.removeprefix('overlap-') not in design['admitted']
                or not case or case['candidate']!=candidate):
            raise PermissionError('Arm is outside the published comparison')
        return candidate,case
    if design.get('operator')=='prompt-transfer' and candidate in design['arms']:
        return candidate,result
    if (design.get('operator')=='paired-draw' and candidate.startswith('overlap-')
            and candidate.removeprefix('overlap-') in design['arms']):
        return candidate,result
    if candidate!=result.get('candidate'):
        raise PermissionError('Arm is outside the published comparison')
    return candidate,result


def candidate_format(design, record, arm=None):
    candidate,_ = released_case(design,record,arm)
    operator, search = design.get('operator'), design.get('search')
    native_scope = (operator=='prompt-transfer' and search=='all') or (
        operator in ('refinement','secondary-fusion') and search in GROUPS)
    if native_scope and candidate in design['arms']:
        return candidate,candidate+'.npy'
    if operator in OVERLAP_OPERATORS and search=='all':
        arm = candidate.removeprefix('overlap-')
        if candidate.startswith('overlap-') and arm in design['arms']:
            if operator!='refinement-transfer':
                return arm,'overlap.npy'
            if arm==design['primary']:
                return arm,candidate+'.npy'
    elif operator not in FIELD_PREDICTION_OPERATORS and search in GROUPS and candidate in design.get('arms',()):
        return candidate,'score.npy'
    raise ValueError('Unsupported published prediction format')


def candidate_fields(design, record, arm=None):
    result = record['results']
    candidate,_ = released_case(design,record,arm)
    return {field: summary['metrics'][candidate]['whole']
            for field,summary in result.get('fields',{}).items()
            if field in MARKED and MARKED[field]['group']!=design.get('search')
            and candidate in summary.get('metrics',{})}


def prediction_method(design, arm, field):
    return field if design.get('operator') in FIELD_PREDICTION_OPERATORS else arm+'-'+field


def local_candidate_fields(root, identity, design, fields, arm):
    keys = {(fold,method) for _,fold,method,_,_,_ in score_rows(root,identity)}
    return {field: metrics for field,metrics in fields.items()
            if (MARKED[field]['group'],prediction_method(design,arm,field)) in keys}


def fixed_preview_fields(project, best):
    """Return field scores for the exact published arm behind the fixed headline."""
    if not best:
        return {}
    try:
        root, design, record, identity = release(project,best['trial'])
        candidate,case = released_case(design,record,best['arm'])
        if case.get('reference')!='overlap-archive':
            return {}
        estimate = case['comparisons']['overlap-archive']['estimate']
        if (estimate['parent']!=best['reference'] or estimate['candidate']!=best['candidate']
                or estimate['delta']!=best['delta']):
            return {}
        if design.get('operator') not in OVERLAP_OPERATORS:
            return {}
        arm, _ = candidate_format(design,record,candidate)
        fields = local_candidate_fields(root,identity,design,candidate_fields(design,record,candidate),arm)
        return {field: {metric: row[metric] for metric in ('dice','precision','recall')}
                for field,row in fields.items()}
    except (OSError, ValueError, KeyError, sqlite3.Error):
        return {}


def trial_previews(project):
    """Select the newest published local candidate for every inspectable field."""
    previews = {}
    for path in (project/'.nomad'/'trials').glob('*/ledger.sqlite'):
        name = path.parent.name
        if not (project/'docs'/'progress'/'experiments'/name/'results.json').is_file():
            continue
        try:
            root, design, record, identity = release(project,name)
            fields = candidate_fields(design,record)
            if not fields:
                continue
            candidate, filename = candidate_format(design,record)
            completed = record['completed']
            grid = 'overlap' if design.get('operator') in OVERLAP_OPERATORS else (
                None if filename=='score.npy' else 'native')
            for field,metrics in local_candidate_fields(root,identity,design,fields,candidate).items():
                if field not in previews or completed > previews[field]['completed']:
                    previews[field] = dict(trial=name,candidate=candidate,completed=completed,dice=metrics['dice'],
                                           grid=grid)
        except (OSError, ValueError, KeyError, sqlite3.Error):
            continue
    return previews


def prediction_receipt(root, design, identity, field, candidate):
    fold = MARKED[field]['group']
    method = prediction_method(design,candidate,field)
    matches = [row for row in score_rows(root,identity) if row[1:3]==(fold,method)]
    if len(matches)!=1:
        raise ValueError('Missing or ambiguous published prediction')
    key,_,_,attempt,receipt_hash,payload = matches[0]
    # Job identifiers come from the ledger. Check their components before resolving paths.
    parts = key.split('/')
    if (parts!=['predict',design['search'],fold,method,str(design['seed_offset'])]
            or not isinstance(attempt,int) or attempt<1):
        raise ValueError('Invalid prediction identity')
    attempt_dir = root/'work'/Path(*parts)/str(attempt)
    receipt_path = attempt_dir/'receipt.json'
    receipt = json.loads(payload)
    if (sha256(receipt_path)!=receipt_hash or read(receipt_path)!=receipt
            or receipt['registration']!=identity or receipt['key']!=key):
        raise ValueError('Changed prediction receipt')
    return receipt,receipt_hash,attempt_dir/'artifacts'


def trial_overlay(project, name, field, preview, arm=None):
    root, design, record, identity = release(project,name)
    label,_ = released_case(design,record,arm)
    metrics = candidate_fields(design,record,label)
    if field not in metrics:
        raise PermissionError('Field is outside the published comparison')
    candidate, filename = candidate_format(design,record,label)
    receipt,_,directory = prediction_receipt(root,design,identity,field,candidate)
    if design['operator']=='secondary-fusion':
        # This draw fitted only the missing controls. The tested gate belongs to the earlier released pair.
        row = record['results']['fields'][field]
        link = row['applied']['sources'][candidate]
        prior,old,release_record,registration = release(project,design['source_trial'])
        registration_record = read(project/'docs'/'progress'/'experiments'/name/'registration.json')
        previous = release_record['results']['fields'][field]
        source_receipt,h,directory = prediction_receipt(prior,old,registration,field,candidate)
        model = release_record['results']['fits'][MARKED[field]['group']]['arms'][candidate]
        if (old['operator']!='refinement' or old['proposal']!=design['source_trial']
                or digest(registration_record)!=identity or registration_record['parent']!=registration
                or registration_record['outcome']!=release_record['result_digest']
                or any(old[k]!=design[k] for k in ('study','search','seed_offset'))
                or candidate not in old['arms'] or link['trial']!=old['proposal']
                or link['registration']!=registration or link['fold']!=MARKED[field]['group']
                or link['method']!=field or link['product']!=filename
                or link['receipt_sha256']!=h or link['receipt_digest']!=digest(source_receipt)
                or link['sha256']!=source_receipt['products'][filename]
                or link['fitted_state_hash']!=receipt['result']['fitted_state_hashes'][candidate]
                or link['fitted_state_hash']!=model['fitted_state_hash']
                or source_receipt['result']!=previous['applied']
                or row['thresholds'][candidate]!=receipt['result']['thresholds'][candidate]
                or any(previous[k][candidate]!=row[k][candidate] for k in ('metrics','thresholds'))):
            raise ValueError('Different gated prediction or original receipt')
        receipt = source_receipt
    score_path = directory/filename
    if sha256(score_path)!=receipt['products'].get(filename):
        raise ValueError('Changed prediction artifact')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',design['study']):
        raise ValueError('Invalid comparison source run')
    config = read(project/'.nomad'/design['study']/'config.json')
    image, truth, _ = study_field(field,Path(config['data_root']))
    score = np.load(score_path,allow_pickle=False)
    threshold = record['results']['fields'][field]['thresholds'][label]
    if score.shape!=truth.shape or not np.isfinite(threshold):
        raise ValueError('Invalid comparison score map')
    selected = score>=threshold
    actual = (int(truth.sum()),int(selected.sum()),int((selected & truth).sum()))
    if actual!=tuple(metrics[field][key] for key in ('painted','predicted','intersection')):
        raise ValueError('Prediction differs from published measurement')
    stride = max(1,(image.shape[0]+511)//512) if preview else 1
    grid = np.s_[::stride,::stride]
    truth, selected = truth[grid], selected[grid]
    rgb = np.repeat(image[grid][...,None],3,axis=-1)
    rgb[selected & truth] = [37,230,169]
    rgb[~selected & truth] = [255,162,44]
    rgb[selected & ~truth] = [234,85,138]
    return rgb
