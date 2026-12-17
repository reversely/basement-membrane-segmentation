"""Execute a documented, read-only Valency search using the installed Codex MCP client."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import queue
import re
import subprocess
import threading
import time

from .data import ROOT
from .supervision import lock_controller


AREAS = ROOT / 'docs' / 'progress' / 'literature'
CACHE = ROOT / '.nomad' / 'literature'
SEARCH = {'semantic_search_papers', 'search_by_abstract', 'search_by_abstract_batch',
          'search_by_title', 'get_paper_by_id', 'get_citing_papers', 'find_similar_papers'}
PUBLIC = {'pubmed', 'arxiv', 'biorxiv', 'medrxiv', 'psyarxiv', 'chemrxiv', 'socarxiv', 'eartharxiv'}
UNAVAILABLE = 'Valency unavailable. Check codex mcp list and the Valency login.'


def slug(name):
    if not isinstance(name, str) or not re.fullmatch(r'[a-z][a-z0-9-]{0,63}', name):
        raise ValueError('Use lowercase words separated by hyphens')
    return name


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix('.pending')
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n',
                       encoding='utf-8', newline='\n')
    # Windows readers can hold a handle without FILE_SHARE_DELETE while reading.
    # Publish the same complete bytes atomically when that handle closes.
    deadline = time.monotonic()+5
    delay = 0.01
    while True:
        try:
            pending.replace(path)
            return
        except PermissionError as error:
            if getattr(error,'winerror',None) not in (5,32,33) or time.monotonic()>=deadline:
                raise
            time.sleep(delay)
            delay = min(0.2,delay*2)


class Valency:
    """Start an ephemeral CLI protocol session. Never start a model turn or copy OAuth material."""

    def __enter__(self):
        self.process = subprocess.Popen(
            ['codex', 'app-server', '--stdio'], cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, encoding='utf-8')
        self.inbox = queue.Queue()
        self.number = 0
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()
        try:
            self.rpc('initialize', dict(clientInfo=dict(name='nomad_research', version='1.0.0'),
                                        capabilities=dict(experimentalApi=True)))
            self.send(dict(method='initialized', params={}))
            result = self.rpc('thread/start', dict(ephemeral=True, sandbox='read-only', approvalPolicy='never'))
            self.thread = result['thread']['id']
            # An app-server thread can be open before the MCP connection advertises tools.
            deadline = time.monotonic()+20
            delay = .25
            while True:
                response = self.rpc('mcpServerStatus/list', dict(threadId=self.thread, serverName='valency'))
                servers = [r for r in response['data'] if r['name']=='valency']
                if len(servers)==1 and servers[0]['tools']:
                    self.tools = servers[0]['tools']
                    return self
                if len(servers)>1 or time.monotonic()>=deadline:
                    raise RuntimeError(UNAVAILABLE)
                time.sleep(min(delay,max(0,deadline-time.monotonic())))
                delay = min(2,delay*2)
        except BaseException:
            self.close()
            raise

    def read(self):
        try:
            for line in self.process.stdout:
                self.inbox.put(json.loads(line))
        finally:
            self.inbox.put(None)

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()

    def rpc(self, method, params):
        self.number += 1
        self.send(dict(id=self.number, method=method, params=params))
        deadline = time.monotonic() + 120
        while True:
            try:
                row = self.inbox.get(timeout=max(0, deadline-time.monotonic()))
            except queue.Empty:
                raise TimeoutError('No response to ' + method) from None
            if row is None:
                raise RuntimeError('Codex app-server closed during ' + method)
            if 'method' in row:
                if 'id' in row:
                    raise RuntimeError('Valency requested interaction. Check the CLI MCP login.')
                continue
            if row.get('id') != self.number:
                continue
            if 'error' in row:
                raise RuntimeError(f"{method} failed with code {row['error']['code']}")
            return row['result']

    def call(self, query, *, before_send=None):
        tool, args = query['tool'], query['arguments']
        if tool not in SEARCH or tool not in self.tools:
            raise ValueError('Unsupported read-only Valency operation')
        schema = self.tools[tool]['inputSchema']
        if set(schema.get('required', [])) - args.keys() or args.keys() - schema['properties'].keys():
            raise ValueError('Query does not match the installed Valency tool schema')
        if not args.get('sources') or not set(args['sources']) <= PUBLIC:
            raise ValueError('Explicit public paper sources are required')
        if tool != 'get_paper_by_id' and (type(args.get('limit')) is not int or not 1 <= args['limit'] <= 100):
            raise ValueError('Declare the maximum number of results for this search')
        if before_send is not None:
            before_send()
        answer = self.rpc('mcpServer/tool/call', dict(
            threadId=self.thread, server='valency', tool=tool, arguments=args))
        result = answer.get('structuredContent')
        if not isinstance(result, dict):
            content = answer.get('content', [])
            if len(content) != 1 or content[0].get('type') != 'text':
                raise ValueError('Valency did not return a structured record')
            result = json.loads(content[0]['text'])
        if answer.get('isError') or 'error' in result:
            error = result.get('error', {})
            raise RuntimeError(str(error.get('code', 'Valency error')) + ' ' + str(error.get('message', ''))[:250])
        return result

    def close(self):
        self.process.stdin.close()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            self.process.wait(timeout=5)
        self.reader.join(timeout=2)
        self.process.stdout.close()

    def __exit__(self, *_):
        self.close()


def unsent_reservation(events,trial,query,allocation=None):
    """Only a failed tool discovery proves an old reservation never reached the server."""
    claimed = {e['reservation'] for e in events if e['event']=='Valency dispatch'}
    for event,following in zip(events,events[1:]):
        if (event['event']=='Valency search' and 'request' not in event
                and event.get('trial')==trial and event.get('allocation')==allocation
                and event.get('query')==query['arguments']['query']
                and following['event']=='blocked' and following.get('reason')==UNAVAILABLE
                and digest(event) not in claimed):
            return digest(event)


def search_once(cycle,trial,query):
    """Charge the exact query immediately before sending. Never repeat an ambiguous dispatch."""
    events = getattr(cycle,'parent',cycle).state['events']
    if any(e.get('request')==digest(query) and e.get('trial')==trial and
           e.get('allocation')==getattr(cycle,'scope',None) and e['event'] in ('Valency search','Valency dispatch')
           for e in events):
        raise ValueError('A Valency dispatch is missing its response. Investigate before another request.')
    pending = unsent_reservation(events,trial,query,getattr(cycle,'scope',None))
    if pending and not cycle.used['searches']:
        raise ValueError('Unaccounted Valency search reservation')
    if not pending and cycle.used['searches']>=cycle.limits['searches']:
        raise ValueError('Literature search allowance exhausted')

    def reserve():
        detail = dict(trial=trial,query=query['arguments']['query'],request=digest(query))
        if pending:
            cycle.log('Valency dispatch',reservation=pending,**detail)
        else:
            cycle.used['searches'] += 1
            cycle.log('Valency search',**detail)

    with Valency() as client:
        return client.call(query,before_send=reserve)


def papers(result):
    if 'papers' in result:
        return result['papers']
    if 'paper' in result or result.get('found') is False:
        return [result['paper']] if result.get('paper') else []
    for k in ('similar_papers', 'citing_papers', 'results'):
        if isinstance(result.get(k), list):
            return result[k]
    raise ValueError('Unrecognized Valency result fields ' + ', '.join(result))


def bibliography(result):
    metadata = ('id', 'paper_id', 'title', 'doi', 'source', 'published', 'published_date', 'year',
                'base_id', 'matched_queries', 'pmid', 'pmcid', 'arxiv_id')
    entries = []
    for paper in papers(result):
        entry = {k: paper[k] for k in metadata if paper.get(k) is not None}
        authors = paper.get('authors') or []
        if authors:
            entry.update(first_author=authors[0], author_count=len(authors))
        date = (paper.get('dates') or {}).get('first_available')
        if date and date.get('value'):
            # A journal issue known to the month must stay at month precision.
            entry['first_available'] = {k: date[k] for k in ('value','precision','basis') if k in date}
        entries.append(entry)
    return entries


def location(base, area, review=None):
    root = base/slug(area)
    return root/'rounds'/slug(review) if review else root


def publish_metadata(area, review=None):
    """Enrich receipts only from their exact recorded responses. No provider calls."""
    directory = location(AREAS,area,review)
    local = location(CACHE,area,review)
    updates = {}
    with (local / 'search.lock').open('a+b') as handle:
        lock_controller(handle)
        for query in json.loads((directory / 'queries.json').read_text(encoding='utf-8')):
            name = slug(query['id']) + '.json'
            path = directory / 'searches' / name
            report = json.loads(path.read_text(encoding='utf-8'))
            response = json.loads((local/name).read_text(encoding='utf-8'))
            if (report['query'] != query or report['server'] != 'valency'
                    or report['response_digest'] != digest(response)):
                raise ValueError('Changed Valency search or response ' + name)
            entries = bibliography(response)
            if len(entries) != len(report['papers']) or any(
                    any(entry.get(k) != v for k,v in previous.items())
                    for previous,entry in zip(report['papers'],entries)):
                raise ValueError('Bibliography conflicts with original receipt ' + name)
            if report['papers'] != entries:
                updates[path] = dict(report, papers=entries)
        for path, report in updates.items():
            write(path,report)
    print('Updated',len(updates),'search bibliographies for',area)


def collect(area, review=None):
    directory = location(AREAS,area,review)
    protocol = (directory / 'protocol.md').read_text(encoding='utf-8')
    queries = json.loads((directory / 'queries.json').read_text(encoding='utf-8'))
    if not protocol.strip() or not queries or len({slug(q['id']) for q in queries}) != len(queries):
        raise ValueError('A protocol and distinct search IDs are required')
    brief = None
    if review:
        from .review_round import check_request
        brief = check_request(area, review, protocol, queries)
    local = location(CACHE,area,review)
    local.mkdir(parents=True, exist_ok=True)
    with (local / 'search.lock').open('a+b') as handle:
        lock_controller(handle)
        pending = []
        for query in queries:
            name = query['id'] + '.json'
            record, raw = directory / 'searches' / name, local / name
            if record.exists():
                previous = json.loads(record.read_text(encoding='utf-8'))
                if previous['query'] != query:
                    raise ValueError('Use a new ID for the revised query ' + query['id'])
                if review and (previous.get('brief_digest')!=digest(brief)
                               or previous['protocol_digest']!=digest(protocol)):
                    raise ValueError('The registered review changed after retrieval')
                if raw.exists() and previous['response_digest'] != digest(json.loads(raw.read_text(encoding='utf-8'))):
                    raise ValueError('Changed local Valency result ' + name)
                print('Recorded', query['id'], len(previous['papers']), flush=True)
            else:
                pending.append((query, record, raw))
        if not pending:
            return
        failed = []
        with Valency() as server:
            for query, record, raw in pending:
                print('Searching', area, query['id'], query['tool'], flush=True)
                start = datetime.now(timezone.utc).isoformat()
                try:
                    result = server.call(query)
                    write(raw, result)
                    items = bibliography(result)
                    receipt = dict(query=query, started=start, protocol_digest=digest(protocol),
                                   server='valency', version=result.get('_meta', {}).get('server_version'),
                                   response_digest=digest(result), warnings=result.get('warnings', []), papers=items)
                    if review:
                        receipt['brief_digest'] = digest(brief)
                    write(record,receipt)
                    print('Retrieved', len(items), 'records for', query['id'], flush=True)
                except (ValueError, RuntimeError, TimeoutError) as exc:
                    failed.append(query['id'])
                    print('Blocked', query['id'], str(exc), flush=True)
                    with (local / 'failures.jsonl').open('a', encoding='utf-8') as log:
                        log.write(json.dumps(dict(started=start, query=query, reason=str(exc))) + '\n')
        if failed:
            raise RuntimeError('Unfinished Valency requests: ' + ', '.join(failed))
