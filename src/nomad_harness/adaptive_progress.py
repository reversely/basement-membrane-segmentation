"""Read a consistent, public view of role leases and released comparisons."""
from collections import Counter
from contextlib import closing
import json
import sqlite3

from .data import GROUPS, MANIFEST, MARKED
from .research import digest


STAGES = dict(native='Benchmark',sampling='Sampling',smoothing='Smoothing',placement='Profile placement',
              brightness='Brightness',contrast='Contrast sensitivity',remove_500='Broad support',
              orientations='Direction',grid='Grid shifts',capacity='Channel count',fixed_pitch='Fixed pitch',
              confirmation='Confirmation',outer='Final scoring',overlap='Overlapping cores',average='Grid averaging')
FAMILIES = dict(T='Tracing',V='Ranking',N='Channel count',D='Direction',M='Placement',B='Brightness',
                S='Sampling',G='Encoder grid')
ROLES = dict(fit='Fit',calibrate='Calibrate',infer='Predict',evaluate='Score',observe='Measure',
             inspect='Inspect',assess='Assess')


def _closed(row):
    if row['state']!='complete':
        return False
    outcome = json.loads(row['outcome'])
    if (digest(outcome)!=row['outcome_hash'] or outcome['comparison']!=row['id']
            or outcome['search']!=row['search'] or outcome['authorization']!=row['identity']
            or digest({k:v for k,v in outcome.items() if k!='receipt'})!=outcome['receipt']):
        raise ValueError('Inconsistent study assessment')
    return not outcome['failed']


def _label(auth):
    plan = auth.get('plan',{})
    family = plan.get('family')
    stage = plan.get('stage',auth['evaluator'])
    title = STAGES.get(stage,FAMILIES.get(family,stage.replace('_',' ').capitalize()))
    return ('Timing · ' if auth['evaluator']=='clock' else '')+title


def _total(request):
    auth = request['authorization']
    calls = 1 + len(auth.get('batch',{}))
    for spec in request['jobs']:
        calls += 2 + sum(v['group']==spec['split']['fold'] for v in MANIFEST['fields'].values())
    if auth['evaluator']=='native':
        calls += sum(v['group']!=request['search'] for v in MARKED.values())
    return calls


def _active(db, row):
    body = json.loads(row['authorization'])
    auth = body['authorization']
    states = dict(db.execute('SELECT state,count(*) FROM steps WHERE comparison=? GROUP BY state',(row['id'],)))
    current = db.execute("""SELECT s.role,s.field,s.attempt,a.started,a.heartbeat,j.method,j.fold
                            FROM steps s JOIN attempts a ON a.fence=s.fence LEFT JOIN jobs j ON j.key=s.job
                            WHERE s.comparison=? AND s.state='leased'""",(row['id'],)).fetchone()
    stage = _label(auth)
    value = dict(search=row['search'],phase=row['phase'],stage=stage,total=_total(body),
                 done=states.get('committed',0),leased=states.get('leased',0),blocked=states.get('blocked',0))
    if current is None:
        return dict(value,role=None,detail='Between operations')
    role,field,attempt,started,heartbeat,method,fold = current
    if role=='inspect':
        task = auth['batch'][field]
        field,method,fold = task['field'],task['arm'],task['fold']
    elif role=='observe':
        fold = MARKED[field]['group']
    parts = [ROLES[role],method,field]
    if fold and field!=fold:
        parts += ['in',fold]
    return dict(value,role=role,detail=' '.join(x for x in parts if x),attempt=attempt,started=started,
                heartbeat=heartbeat,method=method,field=field,fold=fold)


def current(root):
    """Lightweight terminal projection of the same lease shown by the web monitor."""
    path = root/'ledger.sqlite'
    if not path.is_file():
        return None
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=.3)) as db:
        db.row_factory = sqlite3.Row
        db.execute('BEGIN')
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='comparisons'").fetchone():
            return None
        row = db.execute("SELECT * FROM comparisons WHERE state IN ('running','assessing') ORDER BY rowid LIMIT 1").fetchone()
        return _active(db,row) if row else None


def _release(db, root, study):
    if study['state']!='complete':
        return None
    entry = db.execute("SELECT detail FROM events WHERE kind='study_release' ORDER BY seq DESC LIMIT 1").fetchone()
    if not entry or db.execute("SELECT 1 FROM comparisons WHERE state!='complete'").fetchone():
        return None
    result = json.loads((root/'reports'/'study.json').read_text(encoding='utf-8'))
    receipt = json.loads(entry[0])
    if (result['study']!=root.name or result['manifest']!=study['manifest_hash']
            or result['receipt']!=receipt['receipt'] or result['outcome']['receipt']!=receipt['outcome']
            or digest({k:v for k,v in result.items() if k!='receipt'})!=result['receipt']):
        raise ValueError('Changed joint study release')
    return {k:v for k,v in result['outcome'].items() if k!='records'}


def snapshot(db, root, study, manifest, *, summary=False):
    phases = {g:dict(region=g,benchmarks=0,timings=0,experiments=0,confirmed=False,selected=None,
                     locked=False,outer=False) for g in GROUPS}
    opened,history = set(),[]
    current = None
    release = None if summary else _release(db,root,study)
    rows = db.execute("""SELECT *,json_extract(authorization,'$.authorization.evaluator') AS evaluator
                         FROM comparisons ORDER BY rowid""")
    for row in rows:
        search = row['search']
        region = phases[search]
        phase,kind = row['phase'],row['evaluator']
        if current is None and row['state'] in ('running','assessing'):
            current = _active(db,row)
        accepted = _closed(row)
        if phase=='outer':
            region['outer'] = row['state']=='complete'
        elif accepted:
            if kind=='clock':
                region['timings'] += 1
            elif phase=='adaptive':
                region['experiments'] += 1
            elif phase=='confirmation':
                region['confirmed'] = True
        if accepted and phase!='outer' and kind!='clock':
            opened.add(row['id'])
        if not summary and row['state']=='complete' and kind!='clock':
            auth = json.loads(row['authorization'])['authorization']
            history.append(dict(search=search,title=_label(auth),phase=phase,failed=not accepted,
                                arms=auth.get('plan',{}).get('arms',[])))
    for search,selected in db.execute('SELECT search,selected FROM decisions'):
        phases[search].update(locked=True,selected=selected)
    for group,n in db.execute("SELECT search,count(*) FROM jobs WHERE phase='inner' AND state='committed' GROUP BY search"):
        phases[group]['benchmarks'] = n
    totals = dict(db.execute("SELECT role,count(*) FROM steps WHERE state='committed' GROUP BY role"))
    result = dict(current=current,regions=list(phases.values()),released=bool(release),benchmarks=sum(
                  r['benchmarks'] for r in phases.values()),budget=manifest['allocation']['fixed_fits'],
                  fit_limit=manifest['max_successful_fits'],fits=totals.get('fit',0),backend=manifest['agent_backend'],
                  opened=len(opened),locks=sum(r['locked'] for r in phases.values()))
    if summary:
        return result
    usage = Counter()
    for raw, in db.execute('SELECT usage FROM attempts'):
        usage.update(json.loads(raw))
    for raw, in db.execute("SELECT detail FROM events WHERE kind IN ('study_overhead','study_agent_cost')"):
        usage.update(json.loads(raw)['cost'])
    visible = {key for key,comparison in db.execute('SELECT job,comparison FROM procedures') if comparison in opened}
    result.update(history=history,usage=dict(usage),outcome=release,operations=totals)
    return result,visible
