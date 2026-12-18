"""Content-addressed private assessment history. The queue commits only verified references."""
from collections import defaultdict
import gzip
import json
import os
from pathlib import Path
import tempfile
import time

from . import study_policy, study_queue
from .data import GROUPS
from .ledger import canonical, digest_bytes
from .research import digest
from .study_roles import seal, verify


def _path(queue, search, identity):
    if search not in GROUPS or len(identity)!=64 or set(identity)-set('abcdef0123456789'):
        raise ValueError('Invalid assessment key')
    return queue.root/'reports'/search/(identity+'.json.gz')


def persist(queue, search, document):
    raw = canonical(document).encode()
    key = digest_bytes(raw)
    path = _path(queue,search,key)
    if path.exists():
        if digest_bytes(gzip.decompress(path.read_bytes())) != key:
            raise ValueError('Changed assessment artifact')
        return key
    path.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
        tmp.write(gzip.compress(raw,compresslevel=3,mtime=0))
        tmp.flush()
        os.fsync(tmp.fileno())
    Path(tmp.name).replace(path)
    return key


def load(queue, search, key):
    raw = gzip.decompress(_path(queue,search,key).read_bytes())
    if digest_bytes(raw) != key:
        raise ValueError('Corrupt private assessment')
    return json.loads(raw)


def prior(queue, search):
    for row in queue.db.execute("""SELECT id,identity,outcome,outcome_hash FROM comparisons
                                  WHERE search=? AND state='complete' AND phase!='outer' ORDER BY rowid""",
                                (search,)):
        result = study_queue._record(row['outcome'],row['outcome_hash'])
        verify(result)
        if (result['search'] != search or result['comparison'] != row['id']
                or result['authorization'] != row['identity']):
            raise ValueError('Crossed private decision history')
        yield result


def apply(state, change):
    """Reconstruct only this search's evidence, measured durations and unresolved work."""
    state['attempts'].extend(change['attempts'])
    state['timings'].extend(change.get('timings',[]))
    state['completed'].extend(change.get('completed',[]))
    state['outstanding'].extend(change.get('outstanding',[]))
    delta = change.get('update',{})
    for name,value in delta.items():
        if name in ('sampling','smoothing','grid','smoothing_name','confirmation'):
            if name in state:
                raise ValueError('Cannot replace a completed scientific comparison')
            state[name] = value
        elif name in ('worklists','placements','removals','accepted','choices'):
            if state[name].keys() & value.keys():
                raise ValueError('Cannot replace a registered parent or finding')
            state[name].update(value)
        elif name=='brightness':
            state[name].append(value)
        else:
            raise ValueError('Unknown research transition')
    return state


def rebuild(queue, search):
    from .study_actions import initial
    state = None
    for outcome in prior(queue,search):
        change = load(queue,search,outcome['change'])
        if state is None:
            if 'baseline' not in change:
                raise ValueError('Missing initial private benchmark')
            state = initial(search,outcome['comparison'],change['baseline'])
        apply(state,change)
        state['attempts'].append(assessment_cost(queue,outcome))
    return state or dict(search=search)


def assessment_cost(queue, outcome):
    """The measured decision cost is available to the next policy snapshot."""
    row = queue.db.execute("""SELECT a.usage FROM steps s JOIN attempts a ON s.fence=a.fence
                            WHERE s.comparison=? AND s.role='assess' AND a.state='committed'""",
                           (outcome['comparison'],)).fetchone()
    if row is None:
        raise ValueError('Missing committed assessment cost')
    return dict(search=outcome['search'],key=outcome['authorization'],job='assess',kind='read',
                attempt=1,reservation=outcome['authorization'],outcome='committed',
                cost=json.loads(row['usage']),receipt=outcome['receipt'])


def cost(queue, name):
    quotes = defaultdict(study_queue.empty_cost)
    for row in queue.db.execute("""SELECT s.job,s.field,s.role,a.state,a.usage FROM steps s
                                 JOIN attempts a ON a.step=s.id WHERE s.comparison=? ORDER BY a.started""",
                                (name,)):
        if row['role']=='assess' and row['state']=='running':
            continue
        target = quotes[row['job']]
        for key,v in json.loads(row['usage']).items():
            target[key] += v
    for row in queue.db.execute("SELECT detail FROM events WHERE kind='study_overhead'"):
        data = json.loads(row[0])
        if data['comparison'] == name:
            for k,v in data['cost'].items():
                quotes[None][k] += v
    return quotes


def _sum(*rows):
    return {r:sum(row[r] for row in rows) for r in study_policy.RESOURCES}


def total(charges):
    return _sum(*(a['cost'] for a in charges))


def usage(start, cpu, baseline, stored):
    return dict(study_queue.empty_cost(),wall_seconds=time.monotonic()-start,
                cpu_seconds=time.process_time()-cpu,storage_bytes=max(0,stored-baseline))


def protected(queue, name, phase):
    """Debit every role attempt. A complete procedure releases exactly one protected slot."""
    auth = queue.authorization(name)
    quotes = cost(queue,name)
    output = []
    for spec in auth['jobs']:
        key = study_queue.identity(study_queue.Split(**spec['split']),spec['method'])
        state,receipt = queue.db.execute('SELECT state,receipt FROM jobs WHERE key=?',(key,)).fetchone()
        if spec['reuse']:
            quotes[None] = _sum(quotes[None],quotes.pop(key,study_queue.empty_cost()))
            continue
        kind = 'locked' if phase=='outer' and spec['method'] not in study_policy.BENCHMARKS else phase
        output.append(dict(search=auth['search'],key=digest([key,kind]),job=key,kind=kind,
                           attempt=1,reservation=digest(auth),outcome='committed' if state=='committed' else 'failed',
                           cost=quotes[key],receipt=digest(json.loads(receipt) if receipt else dict(key=key,state=state))))
    if not output:
        raise ValueError('Missing protected fit')
    output[0]['cost'] = _sum(output[0]['cost'],quotes[None])
    return output


def funded(queue, name, *, complete):
    """Bind the actual jobs, including measured failed attempts, to this single reservation."""
    from . import study_products
    auth = queue.authorization(name)
    contract = auth['authorization']
    reservation = contract['reservation']
    quotes = cost(queue,name)
    inspections = queue.inspections(name)
    matching = {key:row for key,row in contract['batch'].items() if key in inspections}
    receipts = dict(reservation['existing'])
    records = []
    for job,task in reservation['tasks'].items():
        usage = study_queue.empty_cost()
        if task['kind']=='timing':
            evidence = {k:v['receipt'] for k,v in inspections.items()}
            paid = complete
        elif auth['jobs']:
            key = study_queue.identity(study_queue.Split(auth['search'],task['fold'],'adaptive'),task['arm'])
            state = queue.db.execute('SELECT state FROM jobs WHERE key=?',(key,)).fetchone()[0]
            paid = state=='committed'
            evidence = study_products.compact(queue.result(key,'evaluate'))['receipt_digest'] if paid else digest(key)
            usage = quotes.pop(key,study_queue.empty_cost())
        else:
            evidence = {k:inspections[k]['receipt'] for k,r in matching.items()
                        if r['arm']==task['arm'] and r['fold']==task['fold']}
            paid = bool(evidence) and complete
        identity = evidence if type(evidence) is str else digest(evidence)
        if paid:
            receipts[job] = identity
        records.append(study_policy.finish(reservation,job,outcome='committed' if paid else 'failed',
                                            cost=usage,receipt=identity))
    if not records or set(quotes)-{None}:
        raise ValueError('Unaccounted scheduled work')
    records[0]['cost'] = _sum(records[0]['cost'],quotes[None])
    return records,receipts
