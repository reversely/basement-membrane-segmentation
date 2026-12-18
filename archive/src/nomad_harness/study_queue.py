"""Transactional comparisons and narrow, fenced role leases for the study.

The controller is the only writer. A step enters the queue in the same
transaction as its authorization or the result that made it possible.
"""
from dataclasses import asdict
import json
import math
import secrets
import time

from .data import GROUPS, MARKED
from .ledger import canonical
from .research import digest
from .study_recipe import BASES, Procedure
from .study_roles import Split, verify
from .study_products import verify_product


SCHEMA = """
CREATE TABLE IF NOT EXISTS comparisons(
 id TEXT PRIMARY KEY, search TEXT NOT NULL, phase TEXT NOT NULL,
 authorization TEXT NOT NULL, identity TEXT NOT NULL, state TEXT NOT NULL,
 outcome TEXT, outcome_hash TEXT
);
CREATE TABLE IF NOT EXISTS procedures(
 job TEXT PRIMARY KEY REFERENCES jobs(key), comparison TEXT NOT NULL REFERENCES comparisons(id),
 payload TEXT NOT NULL, identity TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS steps(
 id TEXT PRIMARY KEY, comparison TEXT NOT NULL REFERENCES comparisons(id),
 job TEXT REFERENCES jobs(key), role TEXT NOT NULL, field TEXT, state TEXT NOT NULL,
 attempt INTEGER NOT NULL DEFAULT 0, fence TEXT, result TEXT, result_hash TEXT
);
CREATE TABLE IF NOT EXISTS attempts(
 step TEXT NOT NULL REFERENCES steps(id), attempt INTEGER NOT NULL, fence TEXT NOT NULL UNIQUE,
 started REAL NOT NULL, heartbeat REAL NOT NULL, pid INTEGER, created REAL,
 state TEXT NOT NULL, ended REAL, usage TEXT NOT NULL, reason TEXT,
 PRIMARY KEY(step,attempt)
);
CREATE INDEX IF NOT EXISTS ready_steps ON steps(state,comparison,job);
CREATE TABLE IF NOT EXISTS transitions(
 seq INTEGER PRIMARY KEY AUTOINCREMENT, comparison TEXT NOT NULL,
 at REAL NOT NULL, event TEXT NOT NULL, body TEXT NOT NULL, previous TEXT, identity TEXT NOT NULL UNIQUE
);
"""


def _record(text, identity):
    value = json.loads(text)
    if digest(value) != identity:
        raise ValueError('Corrupt private controller record')
    return value


def _cost(cost):
    if (set(cost) != {'wall_seconds', 'cpu_seconds', 'storage_bytes', 'accelerator_seconds', 'agent_tokens'}
            or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in cost.values())
            or any(type(cost[k]) is not int for k in ('agent_tokens', 'storage_bytes'))):
        raise ValueError('Invalid attempt usage')
    return canonical(cost)


def empty_cost():
    return dict(wall_seconds=0., cpu_seconds=0., storage_bytes=0, accelerator_seconds=0., agent_tokens=0)


def identity(split, method):
    if not method or '/' in method:
        raise ValueError('Invalid method identifier')
    return '/'.join((split.phase, split.search, split.fold, method, str(split.offset)))


def procedure(split, method, recipe, build, *, reuse=None, revision=None):
    if (recipe.head != recipe) != bool(reuse):
        raise ValueError('A map requires exactly one frozen fit')
    return dict(split=asdict(split), method=method, procedure=recipe.record(), build=build,
                reuse=reuse, revision=revision)


class Queue:
    def __init__(self, ledger, config):
        self.ledger, self.db, self.config = ledger, ledger.db, config
        self.root = ledger.path.parent
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(SCHEMA)

    def _event(self, comparison, event, body):
        prior = self.db.execute('SELECT identity FROM transitions WHERE comparison=? ORDER BY seq DESC LIMIT 1',
                                (comparison,)).fetchone()
        before = prior[0] if prior else None
        stamp = time.time()
        key = digest([comparison, stamp, event, body, before])
        self.db.execute('INSERT INTO transitions(comparison,at,event,body,previous,identity) VALUES(?,?,?,?,?,?)',
                        (comparison, stamp, event, canonical(body), before, key))

    def _step(self, comparison, job, role, field=None):
        key = '/'.join(v for v in (job or comparison,role,field) if v)
        self.db.execute("INSERT INTO steps(id,comparison,job,role,field,state) VALUES(?,?,?,?,?,'queued')",
                        (key, comparison, job, role, field))

    def _admit(self, name, search, phase, authorization, jobs):
        batch = authorization.get('batch') if isinstance(authorization, dict) else None
        if not name or search not in GROUPS or not authorization or not (jobs or batch):
            raise ValueError('Empty or unscoped comparison')
        if batch and (not isinstance(batch,dict) or phase not in ('adaptive','confirmation')
                      or any(item['search'] != search or item['fold'] not in set(GROUPS)-{search}
                             or item['field'] not in MARKED or MARKED[item['field']]['group'] != item['fold']
                             for item in batch.values())):
            raise ValueError('Unmatched private observation batch')
        registered = dict(search=search, phase=phase, authorization=authorization, jobs=jobs)
        prior = self.db.execute('SELECT identity FROM comparisons WHERE id=?', (name,)).fetchone()
        if prior:
            if prior[0] != digest(registered):
                raise ValueError('Changed comparison under an existing ID')
            return False
        if phase == 'outer':
            if {r['search'] for r in self.ledger.decisions()} != set(GROUPS):
                raise ValueError('Global selection barrier is closed')
        elif self.db.execute('SELECT 1 FROM decisions WHERE search=?', (search,)).fetchone():
            raise ValueError('Development search has already locked')
        self.db.execute("INSERT INTO comparisons VALUES(?,?,?,?,?,'running',NULL,NULL)",
                        (name, search, phase, canonical(registered), digest(registered)))
        pairs = set()
        for job in sorted(jobs,key=lambda v:bool(v['reuse'])):
            split = Split(**job['split'])
            recipe = Procedure(**job['procedure'])
            method = job['method']
            key = identity(split, method)
            if (split.search != search or split.phase != phase or (split.fold, method) in pairs
                    or (recipe.head != recipe) != bool(job['reuse'])):
                raise ValueError('Crossed, duplicate or invalid split request')
            pairs.add((split.fold, method))
            if job['reuse']:
                original = self.spec(job['reuse'])
                if (not split.accepts_frozen(original['split']) or original['procedure'] != recipe.head.record()
                        or original['build'] != job['build'] or original['revision'] != job['revision']):
                    raise ValueError('Mismatched map parent')
                if not self.db.execute('SELECT 1 FROM procedures WHERE comparison=? AND job=?',
                                       (name, job['reuse'])).fetchone():
                    self.result(job['reuse'], 'fit')
            self.db.execute("INSERT INTO jobs(key,phase,search,fold,method,seed_offset,state) "
                            "VALUES(?,?,?,?,?,?,'queued')", (key, phase, search, split.fold, method, split.offset))
            self.db.execute('INSERT INTO procedures VALUES(?,?,?,?)', (key, name, canonical(job), digest(job)))
            if not job['reuse']:
                self._step(name, key, 'fit')
            elif self.db.execute("SELECT 1 FROM steps WHERE job=? AND role='fit' AND state='committed'",
                                 (job['reuse'],)).fetchone():
                self._step(name, key, 'calibrate')
        if not jobs:
            self._batch(name,batch)
        self._event(name, 'admitted', dict(authorization=digest(registered), jobs=len(jobs)))
        return True

    def admit(self, name, search, phase, authorization, jobs):
        with self.db:
            return self._admit(name, search, phase, authorization, jobs)

    def spec(self, job):
        row = self.db.execute('SELECT payload,identity FROM procedures WHERE job=?', (job,)).fetchone()
        if not row:
            raise ValueError('Missing authorized split')
        return _record(*row)

    def authorization(self, name):
        row = self.db.execute('SELECT authorization,identity FROM comparisons WHERE id=?', (name,)).fetchone()
        if not row:
            raise ValueError('Unknown comparison')
        return _record(*row)

    def result(self, job, role, field=None):
        row = self.db.execute("SELECT result,result_hash FROM steps WHERE job=? AND role=? "
                              "AND field IS ? AND state='committed'", (job, role, field)).fetchone()
        if not row:
            raise ValueError('Missing committed '+role+' for '+job)
        return _record(*row)

    def fit(self, job):
        return self.result(job, 'calibrate' if self.spec(job)['reuse'] else 'fit')

    def products(self, name, fold=None):
        """Use only committed products of the authorized comparison."""
        groups = {}
        for spec in self.authorization(name)['jobs']:
            split = Split(**spec['split'])
            if fold is None or fold == split.fold:
                method = spec['method']
                groups.setdefault(split.fold, {})[method] = self.result(identity(split,method), 'evaluate')
        return groups

    def observations(self, name):
        grouped = {}
        for row in self.db.execute("SELECT field,result,result_hash FROM steps WHERE comparison=? "
                                   "AND role='observe' AND state='committed' ORDER BY field", (name,)):
            field = row['field']
            grouped.setdefault(MARKED[field]['group'], {})[field] = _record(row['result'], row['result_hash'])
        return grouped

    def _batch(self, name, batch):
        self.db.execute("UPDATE comparisons SET state='assessing' WHERE id=?", (name,))
        for key in sorted(batch):
            self._step(name,None,'inspect',key)
        self._event(name,'field checks',dict(count=len(batch),tasks=digest(batch)))

    def inspections(self, name):
        rows = self.db.execute("SELECT field,result,result_hash FROM steps WHERE comparison=? "
                               "AND role='inspect' AND state='committed' ORDER BY field", (name,))
        return {field:_record(payload,key) for field,payload,key in rows}

    def _inspect(self, lease, result):
        name, field = lease['comparison'], lease['field']
        task = self.authorization(name)['authorization']['batch'][field]
        if (result['task'] != digest(task) or result['comparison'] != name
                or result['search'] != task['search'] or result['field'] != task['field']):
            raise ValueError('Returned observation outside its lease')
        if not self.db.execute("SELECT 1 FROM steps WHERE comparison=? AND role='inspect' "
                               "AND state!='committed'", (name,)).fetchone():
            self._step(name,None,'assess')

    def _dependents(self, name, key):
        for spec in self.authorization(name)['jobs']:
            if spec['reuse'] == key:
                yield identity(Split(**spec['split']),spec['method'])

    def _matches(self, lease):
        return bool(self.db.execute("""
            SELECT 1 FROM steps WHERE id=? AND fence=? AND state='leased' AND comparison=?
              AND job IS ? AND role=? AND field IS ? AND attempt=?""",
            (lease['id'], lease['fence'], lease['comparison'], lease['job'],
             lease['role'], lease['field'], lease['attempt'])).fetchone())

    def lease(self):
        """A deterministic ordering independent of worker completion times."""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if self.ledger.state()['state'] != 'running':
                return None
            count = self.db.execute("SELECT count(*) FROM steps WHERE state='leased'").fetchone()[0]
            if count >= self.config['max_concurrency']:
                return None
            row = self.db.execute("""
                SELECT s.* FROM steps s JOIN comparisons c ON c.id=s.comparison
                  WHERE s.state='queued' AND c.state IN ('running','assessing')
                    AND NOT EXISTS (SELECT 1 FROM steps other WHERE other.job=s.job AND other.state='leased')
                  ORDER BY c.rowid, s.job, s.id LIMIT 1""").fetchone()
            if not row:
                return None
            fence, now, attempt = secrets.token_hex(16), time.time(), row['attempt']+1
            self.db.execute("UPDATE steps SET state='leased', fence=?, attempt=? WHERE id=?",
                            (fence, attempt, row['id']))
            self.db.execute("INSERT INTO attempts(step,attempt,fence,started,heartbeat,state,usage) "
                            "VALUES(?,?,?,?,?,'running',?)", (row['id'], attempt, fence, now, now, _cost(empty_cost())))
            if row['job']:
                self.db.execute("UPDATE jobs SET state='leased', token=?, attempt=max(attempt,?), leased_at=? "
                                "WHERE key=?", (fence, attempt, now, row['job']))
            lease = dict(id=row['id'], job=row['job'], comparison=row['comparison'], role=row['role'],
                         field=row['field'], fence=fence, attempt=attempt, started=now)
            self._event(row['comparison'], 'leased', lease)
            return lease

    def heartbeat(self, lease, cost, *, pid=None, created=None):
        with self.db:
            if not self._matches(lease):
                return False
            self.db.execute('UPDATE attempts SET heartbeat=?,usage=?,pid=coalesce(pid,?),created=coalesce(created,?) '
                            'WHERE fence=?', (time.time(), _cost(cost), pid, created, lease['fence']))
            return True

    def _barrier(self, comparison):
        states = {r[0] for r in self.db.execute("SELECT j.state FROM jobs j JOIN procedures p ON p.job=j.key "
                                               "WHERE p.comparison=?", (comparison,))}
        if not states or not states <= {'committed', 'blocked'}:
            return
        self.db.execute("UPDATE comparisons SET state='assessing' WHERE id=?", (comparison,))
        self._event(comparison, 'barrier', dict(incomplete='blocked' in states))
        request = self.authorization(comparison)
        auth = request['authorization']
        if 'blocked' not in states and isinstance(auth,dict) and auth.get('batch'):
            self._batch(comparison,auth['batch'])
        elif 'blocked' not in states and isinstance(auth,dict) and auth.get('evaluator') in ('native','timing'):
            splits = {(v['split']['fold'],v['method']) for v in request['jobs']}
            scope = set(GROUPS) - {request['search']}
            if auth['evaluator'] == 'timing':
                if self.config.get('scope') != 'timing' or auth['fold'] not in scope:
                    raise ValueError('Timing work requires a separate measurement ledger')
                scope = {auth['fold']}
            if request['phase'] != 'inner' or splits != {(g,m) for g in scope for m in BASES}:
                raise ValueError('Native assessment requires all benchmarks and development folds')
            for field, info in MARKED.items():
                if info['group'] in scope:
                    self._step(comparison, None, 'observe', field)
        else:
            self._step(comparison, None, 'assess')

    def _observed(self, lease, result):
        name, field = lease['comparison'], lease['field']
        fold = MARKED[field]['group']
        expected = self.products(name, fold)[fold]
        if ((result['search'], result['fold'], result['field']) != (self.authorization(name)['search'],fold,field)
                or result['products'] != {m:row['receipt'] for m,row in expected.items()}):
            raise ValueError('Foreign field observation')
        if not self.db.execute("SELECT 1 FROM steps WHERE comparison=? AND role='observe' "
                               "AND state!='committed'", (name,)).fetchone():
            self._step(name, None, 'assess')

    def _publish(self, lease, result):
        key = lease['job']
        verify_product(self.root, result)
        receipt = result['record']
        job = self.spec(key)
        split = Split(**job['split'])
        fit = self.fit(key)
        if (receipt['fit'] != fit['receipt'] or receipt['method'] != job['method']
                or receipt['fold'] != split.fold or receipt['search'] != split.search
                or receipt['predictions'] != {f:self.result(key,'infer',f)['receipt'] for f in split.targets}):
            raise ValueError('Wrong split or model lineage')
        artifact = result['artifact_hash']
        self.db.execute("UPDATE jobs SET state='committed',artifact_hash=?,receipt=?,token=NULL WHERE key=?",
                        (artifact, canonical(receipt), key))
        self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,'committed',?)",
                        (time.time(), canonical(dict(key=key, hash=artifact, receipt_hash=digest(receipt)))))
        self._barrier(lease['comparison'])

    def _advance(self, lease, result):
        key, name, role = lease['job'], lease['comparison'], lease['role']
        spec = self.spec(key)
        split = Split(**spec['split'])
        if role in ('fit', 'calibrate'):
            if (result['split'] != spec['split'] or result['build'] != spec['build']
                    or result['procedure'] != spec['procedure']
                    or result['frozen_from'] != (self.fit(spec['reuse'])['receipt'] if spec['reuse'] else None)):
                raise ValueError('Different model returned by fit')
            for field in split.targets:
                self._step(name, key, 'infer', field)
            for dependent in self._dependents(name,key):
                self._step(name,dependent,'calibrate')
        elif role == 'infer':
            if (result['field'] != lease['field'] or result['probe'] != 'original'
                    or result['fit'] != self.fit(key)['receipt']):
                raise ValueError('Wrong target or model returned by inference')
            missing = self.db.execute("SELECT count(*) FROM steps WHERE job=? AND role='infer' "
                                      "AND state!='committed'", (key,)).fetchone()[0]
            if not missing:
                self._step(name, key, 'evaluate')
        elif role == 'evaluate':
            self._publish(lease, result)
        else:
            raise ValueError('Unknown numeric role')

    def commit(self, lease, result, cost, *, successors=(), decision=None):
        """Bind verified outputs, charge the attempt and create successor work together."""
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if not self._matches(lease):
                return False
            verify(result)
            if lease['role'] != 'assess' and (successors or decision):
                raise ValueError('Only the comparison barrier can release new work')
            self.db.execute("UPDATE attempts SET state='committed',usage=?,ended=? WHERE fence=?",
                            (_cost(cost), time.time(), lease['fence']))
            self.db.execute("UPDATE steps SET state='committed',result=?,result_hash=? WHERE id=?",
                            (canonical(result), digest(result), lease['id']))
            self._event(lease['comparison'], 'committed',
                        dict(id=lease['id'], attempt=lease['attempt'], result=digest(result), cost=cost))
            if lease['role'] == 'observe':
                self._observed(lease, result)
            elif lease['role'] == 'inspect':
                self._inspect(lease, result)
            elif lease['role'] != 'assess':
                self._advance(lease, result)
            else:
                scope = self.authorization(lease['comparison'])['search']
                if result['comparison'] != lease['comparison'] or result['search'] != scope:
                    raise ValueError('Foreign assessment')
                self.db.execute("UPDATE comparisons SET state='complete',outcome=?,outcome_hash=? WHERE id=?",
                                (canonical(result), digest(result), lease['comparison']))
                if decision is not None:
                    self._lock(scope, decision)
                for item in successors:
                    if item['phase'] != 'outer' and item['search'] != scope:
                        raise ValueError('Cross-search successor')
                    self._admit(**item)
            return True

    def _lock(self, search, decision):
        if decision['search'] != search or decision['state'] not in {'locked', 'blocked'}:
            raise ValueError('Unfinished selection')
        selected = decision.get('selected')
        if decision['state'] == 'locked' and not selected:
            raise ValueError('Missing locked method')
        self.db.execute("INSERT INTO decisions VALUES(?,?,?,?,?)",
                        (search, selected or '', decision['reason'], canonical(decision), time.time()))

    def fail(self, lease, reason, cost):
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            if not self._matches(lease):
                return False
            state = 'blocked' if lease['attempt'] >= self.config['max_attempts_per_job'] else 'queued'
            self.db.execute("UPDATE attempts SET state='failed',reason=?,usage=?,ended=? WHERE fence=?",
                            (reason, _cost(cost), time.time(), lease['fence']))
            self.db.execute('UPDATE steps SET state=?,fence=NULL WHERE id=?', (state, lease['id']))
            self._event(lease['comparison'], 'failure', dict(id=lease['id'], reason=reason, cost=cost, next=state))
            self.db.execute("INSERT INTO events(at,kind,detail) VALUES(?,'job_failure',?)",
                            (time.time(), canonical(dict(key=lease['id'], reason=reason, next=state))))
            if state == 'blocked':
                if lease['role'] in ('observe','inspect'):
                    self.db.execute("UPDATE steps SET state='cancelled' WHERE comparison=? "
                                    "AND role=? AND state='queued'", (lease['comparison'],lease['role']))
                    self._step(lease['comparison'], None, 'assess')
                elif not lease['job']:
                    self.db.execute("UPDATE comparisons SET state='blocked' WHERE id=?", (lease['comparison'],))
                else:
                    self.db.execute("UPDATE jobs SET state='blocked',token=NULL WHERE key=?", (lease['job'],))
                    if lease['role']=='fit':
                        for dependent in self._dependents(lease['comparison'],lease['job']):
                            self.db.execute("UPDATE jobs SET state='blocked' WHERE key=?", (dependent,))
                    self.db.execute("UPDATE steps SET state='cancelled' WHERE job=? AND state='queued'",
                                    (lease['job'],))
                    self._barrier(lease['comparison'])
            return True

    def current(self):
        return [dict(row) for row in self.db.execute("""
              SELECT s.id,s.job,s.comparison,s.role,s.field,s.fence,s.attempt,a.started,a.heartbeat,
                     a.pid,a.created,a.usage FROM steps s JOIN attempts a ON a.fence=s.fence
                WHERE s.state='leased' ORDER BY s.id""")]

    def audit(self):
        prior, returned = {}, {}
        for row in self.db.execute('SELECT * FROM transitions ORDER BY seq'):
            name = row['comparison']
            before = prior.get(name)
            data = json.loads(row['body'])
            current = digest([name, row['at'], row['event'], data, before])
            if row['previous'] != before or current != row['identity']:
                raise ValueError('Corrupt study transition history')
            prior[name] = current
            if row['event'] == 'committed':
                returned[data['id']] = data['result']
        for row in self.db.execute("SELECT * FROM steps WHERE state='committed'"):
            if returned.pop(row['id'], None) != row['result_hash']:
                raise ValueError('Missing committed transition')
            data = _record(row['result'], row['result_hash'])
            verify(data)
            if row['role'] == 'evaluate':
                verify_product(self.root, data)
        if returned:
            raise ValueError('Missing committed product')
        return prior
