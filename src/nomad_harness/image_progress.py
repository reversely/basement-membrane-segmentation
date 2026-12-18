"""Read-only previews for published development comparisons."""

from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3

import numpy as np

from .data import GROUPS, MARKED, study_field
from .encoder import sha256
from .valency import digest


REFERENCE = 'reference-recognition'
ORIENTATION = 'axis-exchange'
SPATIAL = 'spatial-head'
CENTERING = 'field-centering'
READOUTS = (SPATIAL,CENTERING)
OVERLAP_OPERATORS = ('five-region','five-combinations','fixed-loss','refinement-transfer','site-control',
                     'objective-matrix','paired-draw','joint-readouts',REFERENCE,ORIENTATION,*READOUTS)
DIRECTIONAL = 'directional-continuity'
DIRECTIONAL_GAPS = 'directional-gaps'
FIELD_PREDICTION_OPERATORS = ('prompt-transfer','refinement','refinement-transfer','secondary-fusion',
                              DIRECTIONAL,DIRECTIONAL_GAPS,REFERENCE,ORIENTATION,*READOUTS)


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def release(project, name):
    root, registration, record, identity = _release(project,name)
    return root, registration['design'], record, identity


def _release(project, name):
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
    return root, registration, record, identity


def score_rows(root, identity, phase='predict'):
    with closing(sqlite3.connect((root/'ledger.sqlite').as_uri()+'?mode=ro', uri=True, timeout=.5)) as db:
        if db.execute('SELECT state,manifest_hash FROM study').fetchone()!=('complete',identity):
            raise PermissionError('Comparison is still sealed')
        return db.execute("""
            SELECT key,fold,method,attempt,artifact_hash,receipt FROM jobs
            WHERE phase=? AND state='committed'
        """,(phase,)).fetchall()


def _directional_arms(design):
    """Keep the original sampling offset in every selectable native map identity."""
    draws, policy = design['draws'], design['policy']
    if (design['operator']!=DIRECTIONAL or design['search'] not in GROUPS
            or len(draws)!=2 or len({v['draw'] for v in draws})!=2 or len({v['trial'] for v in draws})!=2
            or draws[0]['trial']!=design['source_trial'] or draws[0]['draw']!=design['seed_offset']
            or (policy['reference'],policy['secondary'],policy['threshold'])!=('middle','adjacent','frozen-middle')
            or design['reference']!=policy['reference'] or design['primary']!=policy['primary']
            or design['arms']!=[policy['reference'],policy['secondary'],policy['primary'],*policy['controls']]):
        raise ValueError('Changed directional arm or coordinate draw')
    return {f"draw-{d['draw']}-{arm}":(d,arm) for d in draws for arm in design['arms']}


def _directional_key(design):
    return f"draw-{design['seed_offset']}-{design['primary']}"


def _gap_arms(design):
    """The two sampling grids have separate native score maps and deployment cutoffs."""
    from interplane.interruption_assessment import ARMS, CANDIDATE, CONTROLS, GRIDS, key

    if (design['operator']!=DIRECTIONAL_GAPS or design['branch']!='interruptions'
            or design['search']!='all' or design['primary']!=CANDIDATE
            or design['controls']!=list(CONTROLS) or design['arms']!=list(ARMS)
            or design['grids']!=list(GRIDS)):
        raise ValueError('Unexpected directional gap comparison')
    return {key(a,g):(g,a) for g in GRIDS for a in ARMS}


def released_case(design, record, arm=None):
    result = record['results']
    if design.get('operator')=='native-boundary':
        raise PermissionError('Boundary profiles have no overlap prediction')
    if design.get('operator')==DIRECTIONAL_GAPS:
        options = _gap_arms(design)
        primary = 'overlap-'+design['primary']
        candidate = primary if arm is None else arm
        if not isinstance(candidate,str) or candidate not in options:
            raise PermissionError('Arm is outside the published directional gap comparison')
        summary = result['summary']
        if (summary['candidate']!=primary or summary['inventory']!=design['result']
                or summary['receipt']!=digest({k:v for k,v in summary.items() if k!='receipt'})
                or summary['prediction_met']!=result['prediction_met']
                or any(set(rows)!=set(MARKED) for rows in
                       (summary['fields'],result['evaluations'],result['predictions'],result['proposals']))
                or result['barrier']!=digest(result['predictions'])):
            raise ValueError('Changed directional gap decision or prediction barrier')
        return candidate,summary
    if design.get('operator')==DIRECTIONAL:
        key = _directional_key(design) if arm is None else arm
        options = _directional_arms(design)
        if not isinstance(key,str) or key not in options or not result['fields']:
            raise PermissionError('Arm is outside the published comparison')
        draw,_ = options[key]
        return key,result['draws'][draw['trial']]
    candidate = result.get('candidate','') if arm is None else arm
    if not isinstance(candidate,str) or not re.fullmatch(r'[a-z0-9-]+',candidate):
        raise ValueError('Invalid published prediction arm')
    if design.get('operator') in READOUTS:
        from interplane import readout_preview
        return readout_preview.case(design,result,candidate)
    if design.get('operator')==ORIENTATION:
        from interplane.orientation_design import ARMS, BRANCH, GRIDS, PRIMARY
        if (design['branch']!=BRANCH or design['search']!='all' or design['arms']!=list(ARMS)
                or design['grids']!=list(GRIDS) or design['primary']!=PRIMARY
                or candidate not in {g+'-'+a for g in GRIDS for a in ARMS}
                or result['candidate']!='overlap-'+PRIMARY or result['reference']!='overlap-archive'
                or result['barrier']!=digest(result['predictions'])
                or any(set(v)!=set(MARKED) for v in
                       (result['fields'],result['evaluations'],result['predictions'],result['features']))):
            raise PermissionError('Arm is outside the sealed orientation comparison')
        return candidate,result
    if design.get('operator')==REFERENCE:
        if (design['branch']!='references' or design['search']!='all'
                or candidate not in {'overlap-'+a for a in design['arms']}
                or result['candidate']!='overlap-'+design['primary']
                or set(result['fields'])!=set(MARKED) or set(result['queries'])!=set(MARKED)):
            raise PermissionError('Arm is outside the published reference comparison')
        return candidate,result
    if design.get('operator') in ('five-combinations','objective-matrix'):
        case = result.get('cases',{}).get(candidate)
        if (not candidate.startswith('overlap-') or candidate.removeprefix('overlap-') not in design['admitted']
                or not case or case['candidate']!=candidate):
            raise PermissionError('Arm is outside the published comparison')
        return candidate,case
    if design.get('operator')=='prompt-transfer' and candidate in design['arms']:
        return candidate,result
    if (design.get('operator') in ('paired-draw','joint-readouts') and candidate.startswith('overlap-')
            and candidate.removeprefix('overlap-') in design['arms']):
        return candidate,result
    if candidate!=result.get('candidate'):
        raise PermissionError('Arm is outside the published comparison')
    return candidate,result


def candidate_format(design, record, arm=None):
    candidate,_ = released_case(design,record,arm)
    operator, search = design.get('operator'), design.get('search')
    if operator in (ORIENTATION,*READOUTS):
        return candidate.split('-')[1],candidate+'.npy'
    if operator==DIRECTIONAL_GAPS:
        _,method = _gap_arms(design)[candidate]
        return method,candidate+'.npy'
    if operator==DIRECTIONAL:
        draw,method = _directional_arms(design)[candidate]
        prefix = '' if method in ('middle','adjacent') else draw['trial']+'-'
        return candidate,prefix+method+'.npy'
    native_scope = (operator=='prompt-transfer' and search=='all') or (
        operator in ('refinement','secondary-fusion') and search in GROUPS)
    if native_scope and candidate in design['arms']:
        return candidate,candidate+'.npy'
    if operator in OVERLAP_OPERATORS and search=='all':
        arm = candidate.removeprefix('overlap-')
        if candidate.startswith('overlap-') and arm in design['arms']:
            if operator==REFERENCE:
                return arm,candidate+'.npy'
            if operator!='refinement-transfer':
                return arm,'overlap.npy'
            if arm==design['primary']:
                return arm,candidate+'.npy'
    elif operator not in FIELD_PREDICTION_OPERATORS and search in GROUPS and candidate in design.get('arms',()):
        return candidate,'score.npy'
    raise ValueError('Unsupported published prediction format')


def candidate_fields(design, record, arm=None):
    result = record['results']
    candidate,case = released_case(design,record,arm)
    if design.get('operator') in READOUTS:
        from interplane import readout_preview
        return readout_preview.fields(design,result,candidate)
    if design.get('operator')==ORIENTATION:
        grid,method = candidate.split('-')
        for field,summary in result['fields'].items():
            fold = MARKED[field]['group']
            row = result['evaluations'][field][grid]
            cutoff = result['training'][fold]['policies'][grid][method]
            if (row['policies'][method]!=cutoff or row['thresholds'][candidate]!=cutoff['threshold']
                    or summary['thresholds'][candidate]!=row['thresholds'][candidate]
                    or summary['metrics'][candidate]['whole']!=row['scores'][candidate]['whole']
                    or summary['shared'][grid]!=row['shared']
                    or row['shared'][method]['threshold']!=cutoff['common']):
                raise ValueError('Changed deployed or common orientation cutoff')
    if design.get('operator')==DIRECTIONAL_GAPS:
        grid,method = _gap_arms(design)[candidate]
        metrics = {}
        for field,summary in case['fields'].items():
            row = result['evaluations'][field][grid]
            if (row['thresholds'][candidate]!=row['calibration'][method]['threshold']
                    or summary['thresholds'][candidate]!=row['thresholds'][candidate]
                    or summary['metrics'][candidate]['whole']!=row['scores'][candidate]['whole']):
                raise ValueError('Different directional gap cutoff or measured score')
            metrics[field] = row['scores'][candidate]['whole']
        return metrics
    if design.get('operator')==REFERENCE:
        labels = {'overlap-'+a for a in design['arms']}
        for field,row in result['fields'].items():
            fold = MARKED[field]['group']
            query = result['queries'][field]
            groups = {f:m['group'] for f,m in MARKED.items() if m['group']!=fold}
            if (query['field']!=field or query['fold']!=fold or query['training'] is not False
                    or query['groups']!=groups or query['query_pitch_nm']!=MARKED[field]['image']['axis_i_step_nm']
                    or query['sources']!={f:digest(result['references'][fold][f]) for f in groups}
                    or set(query['thresholds'])!=labels or not labels<=row['metrics'].keys()
                    or any(t!=row['thresholds'][k] or not np.isfinite(t)
                           or t!=result['calibration'][fold][k.removeprefix('overlap-')]['threshold']
                           for k,t in query['thresholds'].items())):
                raise ValueError('Unverified reference query, support or calibration')
    if design.get('operator')==DIRECTIONAL:
        draw,method = _directional_arms(design)[candidate]
        return {f:row[draw['trial']]['deployed'][method] for f,row in result['fields'].items()
                if f in MARKED and MARKED[f]['group']!=design['search']}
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
        if design.get('operator') in (REFERENCE,ORIENTATION,*READOUTS) and candidate!=case['candidate']:
            return {}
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
            root, registration, record, identity = _release(project,name)
            design = registration['design']
            if design.get('operator') in (DIRECTIONAL,DIRECTIONAL_GAPS):
                cards = _gap_cards if design['operator']==DIRECTIONAL_GAPS else _directional_cards
                for field,card in cards(root,registration,record,identity).items():
                    if field not in previews or card['completed'] > previews[field]['completed']:
                        previews[field] = card
                continue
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
                    if design.get('operator') in (ORIENTATION,*READOUTS):
                        previews[field]['arm']=record['results']['candidate']
                    if design.get('operator')==REFERENCE:
                        row = record['results']['fields'][field]
                        arms = {k:dict(method=k.removeprefix('overlap-'),threshold=t,
                                       **{m:row['metrics'][k]['whole'][m] for m in ('dice','precision','recall')})
                                for k,t in record['results']['queries'][field]['thresholds'].items()}
                        previews[field].update(arm=record['results']['candidate'],arms=arms)
        except (OSError, ValueError, KeyError, sqlite3.Error):
            continue
    return previews


def prediction_receipt(root, design, identity, field, candidate):
    method = prediction_method(design,candidate,field)
    return _receipt(root,design,identity,field,method,'predict',score_rows(root,identity))


def _receipt(root, design, identity, field, method, phase, rows):
    return _fold_receipt(root,design,identity,MARKED[field]['group'],method,phase,rows)


def _fold_receipt(root, design, identity, fold, method, phase, rows):
    matches = [row for row in rows if row[1:3]==(fold,method)]
    if len(matches)!=1:
        raise ValueError('Missing or ambiguous published prediction')
    key,_,_,attempt,receipt_hash,payload = matches[0]
    # Job identifiers come from the ledger. Check their components before resolving paths.
    parts = key.split('/')
    if (parts!=[phase,design['search'],fold,method,str(design['seed_offset'])]
            or not isinstance(attempt,int) or attempt<1):
        raise ValueError('Invalid prediction identity')
    attempt_dir = root/'work'/Path(*parts)/str(attempt)
    receipt_path = attempt_dir/'receipt.json'
    receipt = json.loads(payload)
    if (receipt_path.is_symlink() or sha256(receipt_path)!=receipt_hash or read(receipt_path)!=receipt
            or receipt['registration']!=identity or receipt['key']!=key or receipt['attempt']!=attempt):
        raise ValueError('Changed prediction receipt')
    return receipt,receipt_hash,attempt_dir/'artifacts'


def _directional_input(registration, draw, field):
    design, name, fold = registration['design'], draw['trial'], MARKED[field]['group']
    source = registration['inputs'][name]
    if (draw not in design['draws'] or fold==design['search'] or source['trial']!=name
            or source['search']!=design['search'] or source['seed_offset']!=draw['draw']
            or any(draw[k]!=source[k] for k in ('registration','outcome'))
            or source['receipt_digest']!=digest({k:v for k,v in source.items() if k!='receipt_digest'})
            or field not in source['folds'][fold] or source['fields'][field]['fold']!=fold
            or source['fields'][field]['feature']['image']!=MARKED[field]['image']['sha256_uint8_c_order']):
        raise ValueError('Different registered prediction source')
    return source


def _directional_field(root, registration, record, identity, field, predictions, evaluations):
    """A single field job contains both draws. Never derive a mask from a matched-recall endpoint."""
    design, results, fold = registration['design'], record['results'], MARKED[field]['group']
    predict,_,directory = _receipt(root,design,identity,field,field,'predict',predictions)
    evaluated,_,_ = _receipt(root,design,identity,field,field,'evaluate',evaluations)
    rows = results['fields'][field]
    names = {d['trial'] for d in design['draws']}
    if (design['proposal']!=root.name or evaluated['result']!=rows or set(rows)!=names
            or set(registration['inputs'])!=names or set(predict['result'])!=names):
        raise ValueError('Unpaired prediction or evaluation receipts')
    for draw in design['draws']:
        name = draw['trial']
        source = _directional_input(registration,draw,field)
        applied, row, lock = predict['result'][name], rows[name], results['training'][name][fold]
        replay = applied['source']
        if (row['prediction']!=digest(applied) or applied['lock']!=digest(lock)
                or applied['selection']!=lock['selection'] or applied['anchor']!=lock['anchor']['receipt_digest']
                or applied['feature']!=source['fields'][field]['feature']
                or replay['receipt_digest']!=digest({k:v for k,v in replay.items() if k!='receipt_digest'})
                or (replay['trial'],replay['fold'],replay['field'])!=(name,fold,field)
                or replay['source']!=source['receipt_digest'] or replay['sources']!=source['fields'][field]['sources']
                or set(row['deployed'])!=set(design['arms']) or set(applied['thresholds'])!=set(design['arms'])):
            raise ValueError('Changed directional prediction or training lock')
        for method,metrics in row['deployed'].items():
            base = 'adjacent' if method=='adjacent' else 'middle'
            cutoff = source['fits'][fold][base]['original']['threshold']
            if metrics['threshold']!=cutoff or applied['thresholds'][method]!=cutoff:
                raise ValueError('Changed frozen operating cutoff')
            if method not in ('middle','adjacent'):
                filename = name+'-'+method+'.npy'
                if applied['products'][method]!=dict(file=filename,sha256=predict['products'][filename]):
                    raise ValueError('Changed directional product linkage')
    return predict['result'],directory


def _directional_cards(root, registration, record, identity):
    design, fields = registration['design'], record['results']['fields']
    options, main = _directional_arms(design), _directional_key(design)
    if not fields:
        return {}
    if set(fields)!={f for f,m in MARKED.items() if m['group']!=design['search']}:
        raise ValueError('Changed directional field set')
    predictions, evaluations = score_rows(root,identity), score_rows(root,identity,'evaluate')
    cards = {}
    for field,rows in fields.items():
        _directional_field(root,registration,record,identity,field,predictions,evaluations)
        arms = {}
        for key,(draw,method) in options.items():
            native = rows[draw['trial']]['deployed'][method]
            arms[key] = dict(draw=draw['draw'],source_trial=draw['trial'],method=method,
                             **{k:native[k] for k in ('threshold','dice','precision','recall')})
        cards[field] = dict(trial=root.name,candidate=main,arm=main,arms=arms,grid='native',
                            completed=record['completed'],dice=arms[main]['dice'])
    return cards


def directional_preview_fields(project, name):
    """Return all published draw/arm choices even when a newer trial occupies the image shelf."""
    try:
        return _directional_cards(*_release(project,name))
    except (OSError, ValueError, KeyError, sqlite3.Error):
        return {}


def _gap_products(root, registration, record, identity, fields, grids):
    """Bind deployed measurements to the fit, native prediction and grid-specific evaluation."""
    from interplane.interruption_assessment import _verify
    from interplane.interruption_trial import require_seal

    design, result = registration['design'],record['results']
    summary = result['summary']
    if design['proposal']!=root.name or set(registration['inputs'])!=set(GROUPS):
        raise ValueError('Unexpected gap trial or fold assignment')
    fits = score_rows(root,identity,'fit')
    predictions = score_rows(root,identity)
    evaluations = score_rows(root,identity,'evaluate')
    trained = {}
    for fold,split in registration['inputs'].items():
        test = {f for f,m in MARKED.items() if m['group']==fold}
        if set(split['test'])!=test or set(split['train'])!=set(MARKED)-test:
            raise ValueError('Changed gap training or evaluation fields')
        fit,_,_ = _fold_receipt(root,design,identity,fold,'correction','fit',fits)
        trained[fold] = dict(fit=result['fits'][fold],policy=result['policies'][fold],
                             proposals=result['training_proposals'][fold],
                             calibration={g:summary['grids'][g]['calibration'][fold] for g in design['grids']})
        policy = trained[fold]['policy']
        if (fit['result']!=trained[fold] or policy['authorization']!=design['assessment']
                or policy['inventory']!=design['result']
                or policy['fold']!=fold or trained[fold]['fit']['fold']!=fold):
            raise ValueError('Different gap calibration or authorization')
    if require_seal(trained,result['predictions'])!=result['barrier']:
        raise ValueError('Unverified gap prediction barrier')
    directories = {}
    for field in fields:
        fold = MARKED[field]['group']
        receipt,_,directory = _receipt(root,design,identity,field,field,'predict',predictions)
        prediction = result['predictions'][field]
        report = summary['fields'][field]
        if receipt['result']!=prediction or prediction['proposals']!=result['proposals'][field]:
            raise ValueError('Changed field prediction or gap proposals')
        for grid in grids:
            job = field+'-'+grid
            evaluated,_,_ = _receipt(root,design,identity,field,job,'evaluate',evaluations)
            row = result['evaluations'][field][grid]
            _verify(row,field,grid)
            trace = prediction['proposals'][grid]
            if (evaluated['result']!=dict(barrier=result['barrier'],measurement=row)
                    or evaluated['products']['details.json.gz']!=row['assessment']['details']
                    or report['measurements'][grid]!=row['receipt']
                    or row['inventory']['result']!=design['result']
                    or row['calibration']!=trained[fold]['calibration'][grid]
                    or row['products']!=prediction['products'][grid]
                    or trace['product']!=job+'.json.gz' or trace['sha256']!=receipt['products'][trace['product']]):
                raise ValueError('Different gap measurement, trace or fold calibration')
            for method,products in row['products'].items():
                label = grid+'-'+method
                if (products['map']!=receipt['products'][label+'.npy']
                        or products['proposals']!=receipt['products'][label+'.proposals.json']
                        or report['thresholds'][label]!=row['thresholds'][label]
                        or report['metrics'][label]['whole']!=row['scores'][label]['whole']):
                    raise ValueError('Unbound gap product, threshold or measurement')
        directories[field] = directory
    return directories


def _gap_cards(root, registration, record, identity):
    design = registration['design']
    primary,summary = released_case(design,record)
    options = _gap_arms(design)
    _gap_products(root,registration,record,identity,MARKED,design['grids'])
    cards = {}
    for field,report in summary['fields'].items():
        arms = {}
        for label,(grid,method) in options.items():
            whole = report['metrics'][label]['whole']
            arms[label] = dict(grid=grid,method=method,threshold=report['thresholds'][label],
                               **{m:whole[m] for m in ('dice','precision','recall')})
        cards[field] = dict(trial=root.name,candidate=primary,arm=primary,arms=arms,grid=arms[primary]['grid'],
                            completed=record['completed'],dice=arms[primary]['dice'])
    return cards


def directional_gap_preview_fields(project, name):
    """All six native grid/arm overlays, only after the signed comparison has been released."""
    try:
        return _gap_cards(*_release(project,name))
    except (OSError, ValueError, KeyError, sqlite3.Error):
        return {}


def _gap_prediction(root, registration, record, identity, field, label):
    design = registration['design']
    grid,method = _gap_arms(design)[label]
    directory = _gap_products(root,registration,record,identity,[field],[grid])[field]
    row = record['results']['evaluations'][field][grid]
    path = directory/(label+'.npy')
    if path.is_symlink() or sha256(path)!=row['products'][method]['map']:
        raise ValueError('Changed native gap score map')
    score = np.load(path,mmap_mode='r',allow_pickle=False)
    if score.dtype!=np.float32 or not np.isfinite(score).all() or np.ptp(score)==0:
        raise ValueError('Expected a finite native gap prediction')
    return score,row['calibration'][method]['threshold']


def _directional_source(project, registration, draw, field, method):
    """Follow the selected coordinate draw back to its original fusion or single-block receipt."""
    from .secondary_fusion import prediction_source

    if method not in ('middle','adjacent'):
        raise ValueError('Expected an original reference map')
    source = _directional_input(registration,draw,field)
    fold, name = MARKED[field]['group'], draw['trial']
    root, original, release_record, identity = _release(project,name)
    design, baseline = original['design'], release_record['results']
    fit = baseline['fits'][fold]['arms'][method]
    prior = baseline['fields'][field]
    if (identity!=draw['registration'] or release_record['result_digest']!=draw['outcome']
            or design['operator']!='refinement' or design['recipe']['operator']!='fusion'
            or design['proposal']!=name or design['seed_offset']!=draw['draw']
            or any(design[k]!=registration['design'][k] for k in ('study','search'))
            or source['depth']!=dict(trial=design['source_trial'],registration=original['parent'],
                                    outcome=original['outcome'])
            or any(source['fits'][fold][method][k]!=v for k,v in fit.items())
            or prior['thresholds'][method]!=fit['original']['threshold']):
        raise ValueError('Different original release, training draw or fit')
    receipt,_,path = prediction_receipt(root,design,identity,field,method)
    link = prediction_source(original,fold,field,method,(path,receipt['result']),fit['fitted_state_hash'])
    if (link!=source['fields'][field]['sources'][method] or prior['applied']!=receipt['result']
            or prior['applied']['thresholds']!=prior['thresholds'] or (path/link['product']).is_symlink()):
        raise ValueError('Changed original prediction or cutoff')
    if method=='middle':
        depth = source['depth']
        base, parent, single, key = _release(project,depth['trial'])
        old = parent['design']
        if (old['operator']!='depth' or key!=depth['registration'] or single['result_digest']!=depth['outcome']
                or any(old[k]!=design[k] for k in ('study','search','seed_offset'))):
            raise ValueError('Different single-block draw')
        raw,_,folder = prediction_receipt(base,old,key,field,method)
        proof = prediction_source(parent,fold,field,method,(folder,raw['result']),fit['fitted_state_hash'])
        if (proof!=source['fields'][field]['single'] or proof['sha256']!=link['sha256']
                or single['results']['fields'][field]['thresholds'][method]!=prior['thresholds'][method]):
            raise ValueError('Different middle reference map')
    return np.load(path/link['product'],mmap_mode='r',allow_pickle=False),prior['metrics'][method]['whole']


def _directional_prediction(project, root, registration, record, identity, field, label):
    design = registration['design']
    draw,method = _directional_arms(design)[label]
    applied,directory = _directional_field(root,registration,record,identity,field,
                                          score_rows(root,identity),score_rows(root,identity,'evaluate'))
    name, fold = draw['trial'],MARKED[field]['group']
    calibration,_,_ = _receipt(root,design,identity,field,name,'calibrate',score_rows(root,identity,'calibrate'))
    if calibration['result']!=record['results']['training'][name][fold]:
        raise ValueError('Changed training selection')
    anchor = 'adjacent' if method=='adjacent' else 'middle'
    source,whole = _directional_source(project,registration,draw,field,anchor)
    deployed = record['results']['fields'][field][name]['deployed']
    if (source.dtype!=np.float32 or not source.flags.c_contiguous
            or hashlib.sha256(memoryview(source)).hexdigest()!=applied[name]['source']['score_hashes'][anchor]
            or any(deployed[anchor][k]!=whole[k] for k in ('painted','predicted','intersection'))):
        raise ValueError('Different replayed reference or original pixel counts')
    if method==anchor:
        return source
    product = applied[name]['products'][method]
    path = directory/product['file']
    if path.is_symlink() or sha256(path)!=product['sha256']:
        raise ValueError('Changed directional prediction artifact')
    return np.load(path,mmap_mode='r',allow_pickle=False)


def _prediction_path(project, name, root, design, record, identity, field, label):
    candidate, filename = candidate_format(design,record,label)
    receipt,_,directory = prediction_receipt(root,design,identity,field,candidate)
    if design['operator'] in READOUTS:
        from interplane import readout_preview
        readout_preview.verify(project,name,root,design,record['results'],identity,field,label,receipt,directory)
    if design['operator']==ORIENTATION:
        grid,method = label.split('-')
        results,fold = record['results'],MARKED[field]['group']
        predicted = results['predictions'][field]
        row = results['evaluations'][field][grid]
        bank,_,_ = _receipt(root,design,identity,field,field,'extract',score_rows(root,identity,'extract'))
        trained,_,_ = _receipt(root,design,identity,field,'orientations','calibrate',
                               score_rows(root,identity,'calibrate'))
        evaluated,_,_ = _receipt(root,design,identity,field,field+'-'+grid,'evaluate',
                                 score_rows(root,identity,'evaluate'))
        if (design['proposal']!=name or record['results']['training'][fold]!=trained['result']
                or field in trained['result']['fields'] or bank['result']!=results['features'][field]
                or bank['products']!=bank['result']['products'] or digest(bank['result'])!=predicted['transpose']
                or digest(trained['result'])!=predicted['training'] or receipt['result']!=predicted
                or evaluated['result']!=dict(barrier=results['barrier'],measurement=row)
                or evaluated['products']['details.json.gz']!=row['assessment']['details']
                or row['products']!=predicted['products'][grid]
                or row['products']['arms'][method]['map']!=receipt['products'][filename]
                or (directory/filename).is_symlink()):
            raise ValueError('Different release, transformed features or orientation prediction')
    if design['operator']==REFERENCE:
        from .trial_measure import field_report

        results,fold = record['results'],MARKED[field]['group']
        query = results['queries'][field]
        evaluated,_,_ = _receipt(root,design,identity,field,field,'evaluate',score_rows(root,identity,'evaluate'))
        calibrated,_,_ = _receipt(root,design,identity,field,candidate,'calibrate',score_rows(root,identity,'calibrate'))
        if (design['proposal']!=name or receipt['result']!=query
                or query['trace']!=receipt['products']['nearest.npz']
                or calibrated['result']!=results['calibration'][fold][candidate]
                or set(calibrated['result']['inputs'])!=set(query['sources'])
                or field_report(evaluated['result'])!=results['fields'][field]
                or evaluated['products']['details.json.gz']!=results['fields'][field]['details']
                or (directory/filename).is_symlink()):
            raise ValueError('Changed published reference products or training cutoff')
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
    return score_path


def _selection(project, name, field, arm, policy, root, registration, record, identity):
    design = registration['design']
    if design['operator']=='axis-budget':
        from interplane import allocation_preview
        return allocation_preview.selection(root,registration,record,identity,field,arm,policy)
    if design['operator']=='depth-pairing':
        from interplane import pairing_preview
        score,threshold,metrics = pairing_preview.prediction(root,registration,record,identity,field,arm,policy)
        if not np.isfinite(threshold):
            raise ValueError('Invalid paired threshold')
        return score>=threshold,metrics
    label,_ = released_case(design,record,arm)
    if policy!='deployed' and (design['operator'],policy) not in ((ORIENTATION,'shared'),(SPATIAL,'matched')):
        raise PermissionError('Cutoff policy outside this published comparison')
    metrics = candidate_fields(design,record,label)
    if field not in metrics:
        raise PermissionError('Field is outside the published comparison')
    if design['operator']==DIRECTIONAL_GAPS:
        score,threshold = _gap_prediction(root,registration,record,identity,field,label)
    elif design['operator']==DIRECTIONAL:
        score = _directional_prediction(project,root,registration,record,identity,field,label)
        threshold = metrics[field]['threshold']
        if score.dtype!=np.float32 or not np.isfinite(score).all():
            raise ValueError('Expected finite native predictions')
    else:
        path = _prediction_path(project,name,root,design,record,identity,field,label)
        score = np.load(path,allow_pickle=False)
        threshold = record['results']['fields'][field]['thresholds'][label]
        if design['operator'] in (REFERENCE,ORIENTATION,*READOUTS) and (score.dtype!=np.float32 or not np.isfinite(score).all()):
            raise ValueError('Expected a finite native prediction')
        if policy in ('shared','matched'):
            grid,method = label.split('-')
            entry = record['results']['fields'][field][policy][grid][method]
            threshold = entry['threshold']
            metrics = {field:entry['whole']}
    if not np.isfinite(threshold):
        raise ValueError('Invalid comparison threshold')
    return score>=threshold,metrics


def trial_overlay(project, name, field, preview, arm=None, policy='deployed'):
    release = _release(project,name)
    design = release[1]['design']
    selected,metrics = _selection(project,name,field,arm,policy,*release)
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',design['study']):
        raise ValueError('Invalid comparison source run')
    config = read(project/'.nomad'/design['study']/'config.json')
    image, truth, _ = study_field(field,Path(config['data_root']))
    if selected.shape!=truth.shape or selected.dtype!=bool:
        raise ValueError('Invalid comparison mask')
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
