"""Single-controller consumption of accepted revision jobs, with per-image checkpoints."""
import json
from pathlib import Path
import secrets
import time

from . import role_numeric
from .data import MARKED
from .engine import root_for
from .ledger import Ledger, canonical
from .operator_build import assignment
from .progress import progress
from .research import ResearchStore, digest


def lease(store,scope,job,limit):
    """Only call while holding the study's exclusive operator execution lock."""
    db = store.db
    db.execute('BEGIN IMMEDIATE')
    with db:
        item = db.execute('SELECT * FROM fit_jobs WHERE id=?',(job,)).fetchone()
        if not item or item['state'] not in ('queued','leased'):
            raise ValueError('Fit job is terminal or unknown')
        previous = db.execute('SELECT * FROM fit_attempts WHERE job=? ORDER BY attempt DESC LIMIT 1',
                              (job,)).fetchone()
        attempt = previous['attempt']+1 if previous else 1
        if previous and not previous['outcome']:
            db.execute("UPDATE fit_attempts SET ended=?,outcome='interrupted' WHERE fence=?",
                       (time.time(),previous['fence']))
            store.record(scope,'fit_interrupted',dict(job=job,attempt=previous['attempt']))
        if attempt>limit:
            db.execute("UPDATE fit_jobs SET state='blocked' WHERE id=?",(job,))
            store.record(scope,'fit_blocked',dict(job=job,reason='Attempt budget exhausted'))
            return None
        fence = secrets.token_hex(24)
        db.execute("UPDATE fit_jobs SET state='leased' WHERE id=?",(job,))
        db.execute('INSERT INTO fit_attempts(job,attempt,fence,started) VALUES(?,?,?,?)',
                   (job,attempt,fence,time.time()))
        store.record(scope,'fit_leased',dict(job=job,attempt=attempt))
        return fence


def active(db,job,fence):
    row = db.execute("""SELECT a.attempt FROM fit_attempts a JOIN fit_jobs j ON a.job=j.id
                         WHERE a.job=? AND a.fence=? AND a.ended IS NULL AND j.state='leased'""",
                     (job,fence)).fetchone()
    if row is None:
        raise PermissionError('Expired or foreign fit lease')
    return row['attempt']


def checkpoint(store,scope,job,fence,part,record):
    db = store.db
    db.execute('BEGIN IMMEDIATE')
    with db:
        active(db,job,fence)
        db.execute('INSERT INTO fit_parts VALUES(?,?,?,?,?)',(job,part,fence,canonical(record),digest(record)))
        store.record(scope,'fit_part',dict(job=job,part=part,digest=digest(record),
                                           cpu_seconds=record['cpu_seconds'],seconds=record['seconds']))


def read_parts(store,job):
    parts = {}
    for row in store.db.execute('SELECT * FROM fit_parts WHERE job=?',(job,)):
        item = json.loads(row['receipt'])
        if row['digest']!=digest(item):
            raise ValueError('Changed worker receipt')
        parts[row['part']] = item
    return parts


def finish(store,scope,job,fence,expected,limit,error=None):
    db = store.db
    db.execute('BEGIN IMMEDIATE')
    with db:
        attempt = active(db,job,fence)
        if error is None:
            parts = read_parts(store,job)
            if set(parts)!=set(expected):
                raise ValueError('Incomplete prediction set')
            status,outcome,reason = 'committed','committed',None
            store.record(scope,'fit_committed',dict(job=job,attempt=attempt,receipt=digest(parts)))
        else:
            status,outcome,reason = 'queued' if attempt<limit else 'blocked','failed',str(error)
            store.record(scope,'fit_failed',dict(job=job,attempt=attempt,reason=reason,status=status))
        db.execute('UPDATE fit_attempts SET ended=?,outcome=?,reason=? WHERE job=? AND fence=?',
                   (time.time(),outcome,reason,job,fence))
        db.execute('UPDATE fit_jobs SET state=? WHERE id=?',(status,job))


def bound_jobs(store,binding,brief):
    row = store.db.execute("""SELECT * FROM briefs WHERE id=? AND search=? AND state='accepted'""",
                           (binding['id'],binding['scope'])).fetchone()
    if not row or json.loads(row['payload'])!=brief or digest(brief)!=binding['hypothesis']:
        raise ValueError('Missing independently accepted operator')
    result = store.db.execute('SELECT validation FROM submissions WHERE revision=?',(row['revision'],)).fetchone()
    validation = json.loads(result['validation'])
    if not validation['passed'] or validation['stage']!='verified' or validation['revision']!=row['revision']:
        raise ValueError('Missing validation record')
    jobs = store.db.execute('SELECT * FROM fit_jobs WHERE brief=? ORDER BY split,arm',(binding['id'],)).fetchall()
    expected = {(s,a) for s in brief['splits'] for a in brief['arms']}
    if len(jobs)!=len(expected) or {(job['split'],job['arm']) for job in jobs}!=expected:
        raise ValueError('Incomplete matched fit queue')
    for job in jobs:
        role = brief['implementations'][job['arm']]
        variant = (brief['contract']['operator'] if role=='candidate' else
                   brief['contract']['control']['operator'] if role=='control' else brief['contract']['parent_operator'])
        source = store.fit_source(job['id'])
        if variant!=job['arm'] or digest(source)!=validation['sources'][role]:
            raise ValueError('Unverified feature source or role')
    return jobs


def validate_parts(storage,parts,source,method,sealed,fold,coordinates):
    model = parts['fit']
    train = role_numeric.training_fields(sealed,fold)
    if (model['operator']!=method or model['recipe']!=role_numeric.recipe() or model['source']!=digest(source)
            or model['sealed']!=sealed or model['validation']!=fold or model['training']!=train
            or model['coordinates']!=coordinates):
        raise ValueError('Worker did not use the authorized training recipe')
    state = storage/'objects'/(model['fit']+'.npz')
    if role_numeric.sha256(state)!=model['fit']:
        raise ValueError('Changed worker state')
    role_numeric.checked_model(state,method)
    for field,item in parts.items():
        if field=='fit':
            continue
        if item['field']!=field or MARKED[field]['group']!=fold or item['model']!=model['fit']:
            raise ValueError('Inconsistent validation assignment')
        for key in ('score','mask'):
            if role_numeric.sha256(storage/'objects'/(item[key]+'.npy'))!=item[key]:
                raise ValueError('Changed verification output')


def execute(store,config,storage,binding,job,coordinates,notify):
    key,method = job['id'],job['arm']
    fold = binding['splits'][job['split']]
    fields = sorted(f for f,v in MARKED.items() if v['group']==fold)
    limit = config['max_attempts_per_job']
    source = store.fit_source(key)
    scope,sealed = binding['scope'],binding['search']
    if job['state']=='committed':
        parts = read_parts(store,key)
        if set(parts)!={'fit',*fields}:
            raise ValueError('Missing committed outputs')
        validate_parts(storage,parts,source,method,sealed,fold,coordinates)
        return
    fence = lease(store,scope,key,limit)
    if not fence:
        raise RuntimeError('Exhausted fit attempts')
    try:
        parts = read_parts(store,key)
        if 'fit' not in parts:
            notify(f'{method}, {fold} held for validation, fitting three regions')
            model = role_numeric.fit(config,storage,source,method,sealed,fold)
            if model['coordinates']!=coordinates:
                raise ValueError('Different training draw from the accepted parent')
            checkpoint(store,scope,key,fence,'fit',model)
            parts['fit'] = model
        validate_parts(storage,parts,source,method,sealed,fold,coordinates)
        for field in fields:
            if field in parts:
                continue
            notify(f'{method}, fresh prediction process for {field}')
            result = role_numeric.infer(config,storage,source,parts['fit'],field)
            checkpoint(store,scope,key,fence,field,result)
        finish(store,scope,key,fence,['fit',*fields],limit)
    except BaseException as exc:
        finish(store,scope,key,fence,None,limit,exc)
        raise


def inputs(root,search):
    config = json.loads((root/'config.json').read_text())
    ledger = Ledger(root/'ledger.sqlite')
    try:
        binding,brief = assignment(root,config,ledger,search)
        from .confirmation import validated_arm
        parent = validated_arm(ledger.rows('inner'),search,brief['contract']['parent_operator'])
    finally:
        ledger.close()
    return config,binding,brief,parent


def run(study_id,search):
    root = root_for(study_id)
    config,binding,brief,parent = inputs(root,search)
    storage = root/'verification'/search
    store = ResearchStore(root/'research.sqlite')
    try:
        jobs = bound_jobs(store,binding,brief)
        with progress(root,'operator-fit','Verifying isolated fits and fresh predictions',len(jobs)) as update:
            for i,job in enumerate(jobs):
                fold = binding['splits'][job['split']]
                execute(store,config,storage,binding,job,parent[fold]['coordinates'],lambda msg:update(i,msg))
    finally:
        store.close()
