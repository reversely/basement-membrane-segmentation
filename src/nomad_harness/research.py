"""Controller-owned research records and the four scoped implementation-agent calls.

Submitting code stages a revision; only the trusted controller may validate it
and enqueue its complete matched comparison. No candidate is imported here.
"""
import ast
import hashlib
import json
import math
import secrets
import sqlite3
import time
from pathlib import Path, PurePosixPath

from .ledger import canonical

SCHEMA = '''
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS searches(id TEXT PRIMARY KEY, budget TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS evidence(id TEXT PRIMARY KEY, search TEXT NOT NULL, visibility TEXT NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS briefs(id TEXT PRIMARY KEY, search TEXT NOT NULL, payload TEXT NOT NULL,
  state TEXT NOT NULL, token TEXT, deadline REAL, reservation TEXT NOT NULL, revision TEXT);
CREATE TABLE IF NOT EXISTS submissions(revision TEXT PRIMARY KEY, brief TEXT NOT NULL,
  patch TEXT NOT NULL, tests TEXT NOT NULL, estimate TEXT NOT NULL, validation TEXT);
CREATE TABLE IF NOT EXISTS fit_jobs(id TEXT PRIMARY KEY, brief TEXT NOT NULL, revision TEXT NOT NULL,
  arm TEXT NOT NULL, split TEXT NOT NULL, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS fit_sources(
  job TEXT PRIMARY KEY REFERENCES fit_jobs(id), role TEXT NOT NULL, source_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS fit_attempts(
  job TEXT NOT NULL, attempt INTEGER NOT NULL, fence TEXT NOT NULL UNIQUE, started REAL NOT NULL,
  ended REAL, outcome TEXT, reason TEXT, PRIMARY KEY(job,attempt));
CREATE TABLE IF NOT EXISTS fit_parts(
  job TEXT NOT NULL, part TEXT NOT NULL, fence TEXT NOT NULL, receipt TEXT NOT NULL, digest TEXT NOT NULL,
  PRIMARY KEY(job,part));
CREATE TABLE IF NOT EXISTS history(seq INTEGER PRIMARY KEY AUTOINCREMENT, search TEXT NOT NULL,
  at REAL NOT NULL, kind TEXT NOT NULL, payload TEXT NOT NULL);
'''


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def checked_path(name):
    path = PurePosixPath(name)
    if (':' in name or path.is_absolute() or '..' in path.parts or str(path) != name
            or '\\' in name or not name.endswith('.py') or '\0' in name):
        raise ValueError('Invalid source path')
    return name


def checked_cost(cost):
    keys = {'fits', 'cpu_seconds', 'wall_seconds', 'storage_bytes', 'agent_tokens'}
    if set(cost) != keys or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in cost.values()):
        raise ValueError('Cost requires finite, nonnegative values in every resource dimension')
    if any(int(cost[k]) != cost[k] for k in ('fits', 'storage_bytes', 'agent_tokens')):
        raise ValueError('Counts must be integers')
    return cost


def revision_digest(identifier,brief,patch,tests):
    """The revision includes all authorization terms, including immutable matched controls."""
    return digest(dict(brief=identifier,authorization=digest(brief),patch=patch,tests=tests))


def _control(brief):
    spec = brief['contract'].get('control')
    if spec is None:
        return None
    if (not isinstance(spec,dict) or set(spec)!={'files','operator','source_hash'}
            or not isinstance(spec['files'],dict) or digest(spec['files'])!=spec['source_hash']
            or set(spec['files'])!=set(brief['parent_files']) or spec['files']==brief['parent_files']
            or any(spec['files'][k]!=v for k,v in brief['parent_files'].items() if k not in brief['write_scope'])):
        raise ValueError('Control must be a distinct, bound variant of the authorized parent')
    return spec['files']


def _sources(identifier, brief, submission):
    parent = brief['parent_files']
    patch = json.loads(submission['patch'])
    revision = revision_digest(identifier,brief,patch,json.loads(submission['tests']))
    if digest(parent) != brief['parent_hash'] or revision != submission['revision']:
        raise ValueError('Source revision mismatch')
    candidate = {**parent, **patch}
    if parent == candidate:
        raise ValueError('Unchanged source')
    sources = {'parent': parent, 'candidate': candidate}
    control = _control(brief)
    if control:
        if control==candidate:
            raise ValueError('Candidate equals its matched control')
        sources['control'] = control
    return sources


class ResearchStore:
    evidence_scope = 'development'

    def __init__(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path, timeout=30)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def record(self, search, kind, payload):
        self.db.execute('INSERT INTO history(search,at,kind,payload) VALUES(?,?,?,?)',
                        (search, time.time(), kind, canonical(payload)))

    def add_search(self, search, budget):
        checked_cost(budget)
        with self.db:
            self.db.execute('INSERT INTO searches VALUES(?,?)', (search, canonical(budget)))

    def publish_evidence(self, identifier, search, payload, visibility='development'):
        if visibility not in (self.evidence_scope, 'sealed'):
            raise ValueError('Invalid evidence visibility')
        with self.db:
            self.db.execute('INSERT INTO evidence VALUES(?,?,?,?)', (identifier, search, visibility, canonical(payload)))

    def split_count(self,brief):
        if brief['family'] not in tuple('DBSGNMTV'):
            raise ValueError('Incomplete scientific brief')
        return 4

    def add_brief(self, identifier, search, brief, reservation):
        checked_cost(reservation)
        required = {'question', 'family', 'parent_hash', 'parent_files', 'write_scope', 'evidence_ids',
                    'arms', 'implementations', 'comparisons', 'splits', 'predictions', 'contract', 'priority'}
        if set(brief) != required:
            raise ValueError('Incomplete scientific brief')
        count = self.split_count(brief)
        arms, splits = brief['arms'], brief['splits']
        roles = brief['implementations']
        control = _control(brief)
        expected = {'candidate','control'} if control else {'candidate','parent'}
        if (len(arms) != len(set(arms)) or set(roles) != set(arms)
                or set(roles.values()) != expected or len(arms)!=len(expected)
                or any(not name or '/' in name for name in [*arms, *splits])):
            raise ValueError('Each arm must explicitly bind an implementation')
        if not brief['comparisons'] or len(splits) != count or len(set(splits)) != count:
            raise ValueError('A brief must reserve all splits and matched controls')
        for pair in brief['comparisons']:
            if len(pair) != 2 or pair[0] == pair[1] or not set(pair) <= set(brief['arms']):
                raise ValueError('Invalid matched comparison')
            if roles[pair[0]] == roles[pair[1]]:
                raise ValueError('Matched arms require distinct implementations')
        if {arm for pair in brief['comparisons'] for arm in pair} != set(arms):
            raise ValueError('Each arm must participate in a comparison')
        if reservation['fits'] != count*len(brief['arms']):
            raise ValueError('Reservation does not cover every arm and split')
        for name in brief['parent_files']:
            checked_path(name)
        for name in brief['write_scope']:
            checked_path(name)
        if not set(brief['write_scope']) <= set(brief['parent_files']):
            raise ValueError('Write scope must name existing parent modules')
        if digest(brief['parent_files']) != brief['parent_hash']:
            raise ValueError('Parent revision mismatch')
        session = AgentSession(self, search)
        for item in brief['evidence_ids']:
            session.inspect(item)
        with self.db:
            self.db.execute('INSERT INTO briefs VALUES(?,?,?,\'ready\',NULL,NULL,?,NULL)',
                            (identifier, search, canonical(brief), canonical(reservation)))
            self.record(search, 'brief_authorized', {'brief': identifier, 'digest': digest(brief)})

    def fit_source(self, job):
        """Resolve only the authorized source for one job, without importing it."""
        row = self.db.execute("""
            SELECT j.*, f.role, f.source_hash, b.payload, s.patch, s.tests
            FROM fit_jobs j JOIN fit_sources f ON f.job=j.id
            JOIN briefs b ON b.id=j.brief AND b.revision=j.revision
            JOIN submissions s ON s.revision=j.revision AND s.brief=j.brief
            WHERE j.id=? AND b.state='accepted'
        """, (job,)).fetchone()
        if not row:
            raise ValueError('Missing accepted fit binding')
        brief = json.loads(row['payload'])
        if (brief['implementations'].get(row['arm']) != row['role']
                or row['split'] not in brief['splits']
                or job != f'{row["brief"]}/{row["arm"]}/{row["split"]}'):
            raise ValueError('Invalid arm or split binding')
        files = _sources(row['brief'], brief, row)[row['role']]
        if digest(files) != row['source_hash']:
            raise ValueError('Fit source digest mismatch')
        return files

    def accept(self, revision, validation):
        """Trusted build result, inaccessible through the agent interface."""
        if validation.get('passed') is not True or validation.get('revision') != revision:
            raise ValueError('Independent contract checks did not pass for this revision')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            submission = self.db.execute('SELECT * FROM submissions WHERE revision=?', (revision,)).fetchone()
            if not submission:
                raise ValueError('Unknown submission')
            row = self.db.execute('SELECT * FROM briefs WHERE id=?', (submission['brief'],)).fetchone()
            if row['state'] == 'accepted':
                self.db.rollback()
                return
            if row['state'] != 'submitted' or row['revision'] != revision:
                raise ValueError('Submission is no longer active')
            brief = json.loads(row['payload'])
            sources = _sources(row['id'], brief, submission)
            self.db.execute('UPDATE submissions SET validation=? WHERE revision=?', (canonical(validation), revision))
            for arm in sorted(brief['arms']):
                for split in sorted(brief['splits']):
                    key = f'{row["id"]}/{arm}/{split}'
                    self.db.execute('INSERT INTO fit_jobs VALUES(?,?,?,?,?,\'queued\')',
                                    (key, row['id'], revision, arm, split))
                    role = brief['implementations'][arm]
                    self.db.execute('INSERT INTO fit_sources VALUES(?,?,?)',
                                    (key, role, digest(sources[role])))
            self.db.execute('UPDATE briefs SET state=\'accepted\' WHERE id=?', (row['id'],))
            self.record(row['search'], 'candidate_accepted', {'brief': row['id'], 'revision': revision, 'validation': validation})
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise


class AgentSession:
    def __init__(self, store, search):
        self.store, self.search = store, search

    def inspect(self, evidence_id):
        row = self.store.db.execute('SELECT * FROM evidence WHERE id=?', (evidence_id,)).fetchone()
        if not row or row['search'] != self.search or row['visibility'] != self.store.evidence_scope:
            raise PermissionError('Evidence is unavailable in this search')
        return {'id': evidence_id, 'digest': digest(json.loads(row['payload'])), 'evidence': json.loads(row['payload'])}

    def lease_next(self, search_id, lease_seconds=600):
        if search_id != self.search:
            raise PermissionError('Foreign search')
        if not 0 < lease_seconds <= 7200:
            raise ValueError('Invalid finite lease duration')
        db = self.store.db
        db.execute('BEGIN IMMEDIATE')
        try:
            search = db.execute('SELECT budget FROM searches WHERE id=?', (self.search,)).fetchone()
            if not search:
                raise PermissionError('Unknown search')
            # Expired implementation attempts close explicitly; no silent free retry.
            expired = db.execute('SELECT id FROM briefs WHERE search=? AND state=\'leased\' AND deadline<?',
                                 (self.search, time.time())).fetchall()
            for row in expired:
                db.execute('UPDATE briefs SET state=\'expired\',token=NULL WHERE id=?', (row['id'],))
                self.store.record(self.search, 'lease_expired', {'brief': row['id']})
            remaining = json.loads(search['budget'])
            for row in db.execute('SELECT reservation FROM briefs WHERE search=? AND state!=\'ready\'', (self.search,)):
                for key, value in json.loads(row['reservation']).items():
                    remaining[key] -= value
            ready = db.execute('SELECT * FROM briefs WHERE search=? AND state=\'ready\'', (self.search,)).fetchall()
            ready = sorted(ready, key=lambda r: (json.loads(r['payload'])['priority'], r['id']))
            for row in ready:
                cost = json.loads(row['reservation'])
                if any(cost[k] > remaining[k] for k in cost):
                    continue
                token = secrets.token_hex(24)
                db.execute('UPDATE briefs SET state=\'leased\',token=?,deadline=? WHERE id=?',
                           (token, time.time()+lease_seconds, row['id']))
                self.store.record(self.search, 'implementation_leased', {'brief': row['id'], 'reservation': cost})
                db.commit()
                return {'lease': token, 'brief_id': row['id'], 'brief': json.loads(row['payload']),
                        'remaining': {k: remaining[k]-cost[k] for k in cost}}
            db.commit()
            return {'terminal_reason': 'No affordable authorized implementation brief', 'remaining': remaining}
        except Exception:
            db.rollback()
            raise

    def _leased(self, token):
        row = self.store.db.execute('SELECT * FROM briefs WHERE search=? AND token=? AND state=\'leased\'',
                                    (self.search, token)).fetchone()
        if not row or row['deadline'] < time.time():
            raise PermissionError('Expired or stale implementation lease')
        return row

    def submit(self, lease, patch, tests, estimate):
        checked_cost(estimate)
        db = self.store.db
        db.execute('BEGIN IMMEDIATE')
        try:
            row = self._leased(lease)
            brief = json.loads(row['payload'])
            reserved = json.loads(row['reservation'])
            if any(estimate[k] > reserved[k] for k in estimate):
                raise ValueError('Estimate exceeds the authorized reservation')
            if not patch:
                raise ValueError('Missing submission: no source changes')
            if not set(patch) <= set(brief['write_scope']):
                raise PermissionError('Patch exceeds the authorized module scope')
            if len(patch)+len(tests) > 20 or sum(len(x.encode()) for x in [*patch.values(), *tests.values()] if isinstance(x, str)) > 512*1024:
                raise ValueError('Submission exceeds the source bundle limit')
            if not tests or any(not checked_path(p).startswith('tests/test_') for p in tests):
                raise ValueError('Submission requires candidate tests')
            for name, content in {**patch, **tests}.items():
                checked_path(name)
                if not isinstance(content, str) or len(content.encode()) > 128*1024:
                    raise ValueError('Source must be bounded UTF-8 text')
                ast.parse(content, filename=name)
            if all(value == brief['parent_files'][name] for name, value in patch.items()):
                raise ValueError('No-op source patch')
            revision = revision_digest(row['id'],brief,patch,tests)
            db.execute('INSERT INTO submissions VALUES(?,?,?,?,?,NULL)',
                       (revision, row['id'], canonical(patch), canonical(tests), canonical(estimate)))
            db.execute('UPDATE briefs SET state=\'submitted\',revision=?,token=NULL WHERE id=?', (revision, row['id']))
            self.store.record(self.search, 'candidate_submitted', {'brief': row['id'], 'revision': revision})
            db.commit()
            return {'revision': revision, 'state': 'awaiting_independent_validation'}
        except Exception:
            db.rollback()
            raise

    def report_blocker(self, lease, cause, evidence):
        if not isinstance(cause, str) or not cause.strip() or len(cause) > 2000:
            raise ValueError('A bounded concrete blocker is required')
        for identifier in evidence:
            self.inspect(identifier)
        with self.store.db:
            row = self._leased(lease)
            self.store.db.execute('UPDATE briefs SET state=\'blocked\',token=NULL WHERE id=?', (row['id'],))
            self.store.record(self.search, 'implementation_blocked', {'brief': row['id'], 'cause': cause, 'evidence': evidence})
