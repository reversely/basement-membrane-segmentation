"""Retire a failed zero-fit evidence job only before any prediction commits."""
from datetime import datetime,timezone
import json
import sqlite3

from nomad_harness.cycle_records import PROGRAMS
from nomad_harness.trial_control import PRIVATE, PUBLIC, digest, read, slug


def incident(name):
    """Recover accounting from the original failed ledger. Never change that ledger."""
    reg = read(PUBLIC/slug(name)/'registration.json')
    if (PUBLIC/name/'results.json').exists() or reg['design']['limits']['max_fits']:
        raise ValueError('Only an unreleased zero-fit experiment can be retired here')
    path = PRIVATE/name/'ledger.sqlite'
    db = sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    try:
        state,identity,reason = db.execute('SELECT state,manifest_hash,reason FROM study WHERE id=?',(name,)).fetchone()
        if state!='blocked' or identity!=digest(reg):
            raise ValueError('Missing blocked registration')
        jobs = [dict(phase=p,job=j,state=s,attempt=a) for p,j,s,a in
                db.execute('SELECT phase,key,state,attempt FROM jobs ORDER BY key')]
        events = [dict(at=datetime.fromtimestamp(t,timezone.utc).isoformat(),kind=k,detail=json.loads(v))
                  for t,k,v in db.execute('SELECT at,kind,detail FROM events ORDER BY seq')]
    finally:
        db.close()
    if not jobs or any(r['phase']!='predict' or r['state'] not in ('queued','failed') for r in jobs):
        raise ValueError('A prediction has already committed or another phase began')
    failures = [e for e in events if e['kind']=='job_failure']
    costs = [e['detail'] for e in events if e['kind']=='cost']
    attempts = sum(r['attempt'] for r in jobs)
    if (not attempts or len(failures)!=attempts or len(costs)!=attempts
            or failures[-1]['detail']['reason']!=reason):
        raise ValueError('Missing original failure or cost')
    return dict(trial=name,registration=identity,jobs=jobs,events=events,attempts=attempts,
                reason=reason,failed=failures[-1]['at'],cpu_seconds=sum(e['cpu'] for e in costs),
                elapsed_seconds=sum(e['elapsed'] for e in costs))


def replacement(folder):
    """An amended implementation must obtain its own independent review on the same science."""
    path = folder/'pre-reveal-stop.json'
    if not path.exists():
        return None
    record = read(path)
    old = record['incident']
    name = slug(old['trial'])
    first = read(PUBLIC/name/'registration.json')
    d = first['design']
    plan = read(folder.parent/'plan.json')
    new = read(PROGRAMS/slug(record['cycle'])/'plan.json')
    branch = d['branch']
    spec = plan['policy']['experiments'][branch]
    target = new['policy']['experiments'][branch]
    if (folder.name!=branch or folder.parent.name!=d['cycle'] or name!=spec['trial']
            or old['registration']!=digest(first) or (PUBLIC/name/'results.json').exists()
            or new['seeds']!=plan['seeds'] or new['policy'].get('replaces')!=name
            or target!=dict(spec,trial=record['trial']) or new['id']!=record['cycle'] or name==target['trial']
            or new['limits']['dispatch_attempts']+old['attempts']!=plan['limits']['dispatch_attempts']
            or record['source'] not in first['sources'] or first['sources'][record['source']]==record['corrected']
            or not old['jobs'] or any(j['phase']!='predict' or j['state'] not in ('queued','failed')
                                       for j in old['jobs']) or d['limits']['max_fits']):
        raise ValueError('Cannot reassign a measured outcome or change the approved contrast')
    return record


def close(cycle,branch):
    record = replacement(cycle.public/branch)
    if not record:
        return False
    failure = record['incident']
    old = failure['trial']
    if ((PRIVATE/old/'ledger.sqlite').is_file() and failure!=incident(old)
            or cycle.state['evidence']['registration']!=failure['registration']):
        raise ValueError('The local incident differs from its original receipts')
    cycle.state['numeric_queue'] = {}
    cycle.status('complete',reason=record['reason'],superseded_by=record['trial'])
    return True


def require_repair(plan,registration):
    name = plan['policy'].get('replaces')
    if not name:
        return
    original = read(PUBLIC/slug(name)/'registration.json')
    d = original['design']
    record = replacement(PROGRAMS/slug(d['cycle'])/slug(d['branch']))
    if (not record or record['cycle']!=plan['id'] or registration['inputs']!=original['inputs']
            or registration['sources']!=dict(original['sources'],**{record['source']:record['corrected']})
            or registration['manifest']!=original['manifest'] or registration['controller']!=original['controller']):
        raise ValueError('The revision must preserve all original inputs and change only the recorded source')
