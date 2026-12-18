"""Loopback, read-only run monitor. Outer evidence is sealed until release."""

import argparse
import gzip
import hashlib
import json
import re
import sqlite3
import struct
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from socket import SOMAXCONN
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
import psutil

from . import adaptive_progress, challenge, trial_records
from .cycle_records import local_status
from .data import GROUPS, MARKED, study_field
from .progress import latest_event
from .research_map import publication_version, research
from .trial_records import live as live_trials
from .desk import Commands, show_progress, trial_status

PROJECT = Path(__file__).resolve().parents[2]
METHOD_PAGES = {
    '/method': 'docs/INTERPLANE.md',
    '/method/evidence': 'docs/progress/maps/interplane.md',
    '/method/literature': 'docs/progress/maps/interplane-literature.md',
    **{'/method/maps/'+path.stem:path.relative_to(PROJECT).as_posix()
       for path in sorted((PROJECT/'docs/progress/maps').glob('*.md'))
       if path.stem not in {'interplane','interplane-literature'}},
    **{'/method/studies/'+path.parent.name:path.relative_to(PROJECT).as_posix()
       for path in sorted((PROJECT/'docs/progress/cycles').glob('*/protocol.md'))},
}
RENDERERS = {'/markdown-it.umd.min.js': 'markdown-it', '/katex.min.js': 'katex',
             '/mermaid.min.js': 'mermaid', '/three.module.min.js': 'three',
             '/three.core.min.js': 'three'}
COMMANDS = Commands(PROJECT/'.nomad'/'desk')
REGIONS = {g:sorted(f for f,v in MARKED.items() if v['group']==g) for g in GROUPS}


def operations(root):
    rows = []
    for path in (root/'operations').glob('*.jsonl'):
        task = latest_event(path)
        if not task:
            continue
        if task['status']=='running':
            try:
                process = psutil.Process(task['pid'])
                interrupted = process.create_time()>task['started'] or not process.is_running()
            except psutil.NoSuchProcess:
                interrupted = True
            if interrupted:
                task.update(status='interrupted', detail='Process exited before recording a result')
        rows.append({k:task[k] for k in ('name','title','status','done','total','started','updated',
                                         'seconds','detail')})
    return sorted(rows,key=lambda item:item['started'])


def development_trials(root):
    trials = []
    for path in sorted((root/'trials').glob('*-brightness.json'), key=lambda p:p.stat().st_mtime_ns):
        for plan in json.loads(path.read_text()):
            if plan['trigger']:
                row = {k:plan[k] for k in ('search','family','parent','backend','trigger','methods','check')}
                report = root/'contrast'/plan['search']/plan['parent']/'results.json'
                if report.exists():
                    result = json.loads(report.read_text())
                    if result['plan']!=plan:
                        raise ValueError('Contrast plan changed')
                    key = ' vs '.join(plan['methods'])
                    row['contrast'] = result['evidence'][key]['mean']
                trials.append(row)
    return trials


def grid_comparisons(root):
    rows = []
    for path in sorted((root/'grid').glob('*.plan.json'),key=lambda p:p.stat().st_mtime_ns):
        plan = json.loads(path.read_text())
        if not plan['grid']:
            continue
        row = dict(search=plan['search'],trigger=plan['grid'],regions=[])
        result = path.parent/plan['search']/'results.json'
        if result.is_file():
            report = json.loads(result.read_text())
            if report['plan']!=hashlib.sha256(path.read_bytes()).hexdigest():
                raise ValueError('Grid plan changed')
            for fold,summary in report['evidence']['regions'].items():
                fields = report['fields'][fold]
                counts = {zone:[item['scores']['W'][zone]['routes'] for item in fields.values()]
                          for zone in ('interior','seam')}
                row['regions'].append(dict(fold=fold,fields=sorted(fields),counts=counts,**summary))
        rows.append(row)
    return rows


def map_results(root):
    """Serve only complete, within-search map comparisons. Do not count them as trained fits."""
    comparisons,results = [],[]
    for path in sorted((root/'grid-actions').glob('*/*/results.json'),key=lambda p:p.stat().st_mtime_ns):
        action,search = path.parent.name,path.parent.parent.name
        report = json.loads(path.read_text())
        plan = report['plan']
        if (search not in REGIONS or plan['search']!=search or action not in ('average','overlap')
                or report['action']!=action or not plan['questions'].get(action)
                or set(report['fields'])!=set(REGIONS)-{search}):
            raise ValueError('Unrecognized grid comparison')
        name = plan['parent']+'-G-'+action
        comparisons.append(dict(search=search,action=action,method=name,parent=plan['parent'],
                                trigger=plan['questions'][action],summary=report['summary']))
        for fold,items in report['fields'].items():
            directory = path.parent/fold
            raw = (directory/'outputs.json').read_bytes()
            split = json.loads(raw)
            if (split!=report['calibration'][fold] or split['fold']!=fold
                    or sorted(items)!=REGIONS[fold] or sorted(split['fields'])!=REGIONS[fold]):
                raise ValueError('Unmatched map fold')
            for field,item in items.items():
                if (item['method']!=name or item['field']!=field
                        or item['inputs']!=hashlib.sha256(raw).hexdigest()):
                    raise ValueError('Unmatched map prediction')
                source = split['fields'][field]
                metrics = item['assessment']['methods'][name]
                if not re.fullmatch('[0-9a-f]{64}',source['artifact']) or metrics['threshold']!=split['threshold']:
                    raise ValueError('Changed map identity or threshold')
                results.append(dict(phase='maps',method=name,search=search,fold=fold,action=action,
                    key='/'.join(['maps',search,fold,action,field]),seed_offset=0,
                    artifact_hash=source['artifact'],details=item['assessment']['details'],
                    proposals=source['proposals'],sealed=False,
                    receipt=dict(fields={field:metrics},threshold=split['threshold'])))
    return comparisons,results


def read_agents():
    agents = []
    for path in sorted((PROJECT/'.nomad').glob('*/research.sqlite')):
        db = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
        db.row_factory = sqlite3.Row
        try:
            for row in db.execute('SELECT * FROM briefs ORDER BY id'):
                brief = json.loads(row['payload'])
                usage = None
                reason = None
                started = None
                backend,measured = None,None
                fit_cpu,fit_seconds,images = 0.,0.,0
                counts = dict(db.execute('SELECT state,count(*) FROM fit_jobs WHERE brief=? GROUP BY state',
                                         (row['id'],)))
                for event in db.execute('SELECT * FROM history WHERE search=? ORDER BY seq', (row['search'],)):
                    payload = json.loads(event['payload'])
                    if payload.get('job','').startswith(row['id']+'/'):
                        if event['kind']=='fit_part':
                            fit_cpu += payload['cpu_seconds']
                            fit_seconds += payload['seconds']
                            images += int(payload['part']!='fit')
                        if event['kind']=='fit_failed':
                            reason = payload['reason']
                    if payload.get('brief') != row['id']:
                        continue
                    if event['kind'] == 'implementation_backend': backend = payload['backend']
                    if event['kind'] == 'implementation_leased': started = event['at']
                    if event['kind'] == 'agent_usage': usage = payload
                    if event['kind'] == 'implementation_blocked': reason = payload['cause']
                    if event['kind'] == 'build_failed': reason = payload['result']['stage']
                    if event['kind'] == 'operator_measured':
                        measured = {k:v for k,v in payload['summary'].items() if k!='effects'}
                agents.append({'run': path.parent.name, 'experiment': row['id'], 'search': row['search'],
                               'question': brief['question'], 'family': brief['family'], 'state': row['state'],
                               'revision': row['revision'], 'started': started, 'reason': reason,
                               'backend':backend,'counts':counts,'measured':measured,'arms':brief['arms'],
                               'cpu_seconds':fit_cpu,'seconds':fit_seconds,'images':images,
                               'reported_tokens': usage['reported_tokens'] if usage else None,
                               'wall_seconds': usage['wall_seconds'] if usage else None})
        except (sqlite3.Error, ValueError, KeyError):
            continue
        finally:
            db.close()
    return sorted(agents, key=lambda r: r['started'] or 0)


def read_run(study_id):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', study_id):
        raise ValueError('Invalid study ID')
    root = PROJECT / '.nomad' / study_id
    db = sqlite3.connect(f'file:{root / "ledger.sqlite"}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('BEGIN')
        study = dict(db.execute('SELECT * FROM study').fetchone())
        manifest = json.loads(study['manifest'])
        if manifest['profile'] not in ('study', 'native-benchmark'):
            raise ValueError('Only real study runs are available')
        adaptive = None
        if manifest.get('scope')=='adaptive':
            adaptive,visible = adaptive_progress.snapshot(db,root,study,manifest)
        jobs = [dict(r) for r in db.execute('SELECT * FROM jobs ORDER BY key')]
        decisions = [dict(r) for r in db.execute('SELECT search,selected,reason,locked_at FROM decisions ORDER BY search')]
        outer = [r for r in jobs if r['phase'] == 'outer']
        released = (study['state'] == 'complete' and len(decisions) == 5 and bool(outer)
                    and all(r['state'] == 'committed' for r in outer))
        if adaptive is not None:
            released = adaptive['released'] and len(decisions)==len(GROUPS)
        for job in jobs:
            job['sealed'] = (not released if job['phase']=='outer'
                             else adaptive is not None and job['key'] not in visible)
            job['receipt'] = json.loads(job['receipt']) if job['receipt'] and not job['sealed'] else None
            if job['receipt']:
                job['receipt'].pop('training_coordinates', None)
            job.pop('token', None)
            if job['sealed']:
                job['artifact_hash'] = None
        events = [dict(r) for r in db.execute(
            "SELECT seq,at,kind,detail FROM events WHERE kind IN ('job_failure','stale_result') ORDER BY seq")]
        comparisons = []
        for path in sorted((root/'smoothing').glob('*/*/comparison.json'), key=lambda p: p.stat().st_mtime_ns):
            result = json.loads(path.read_text())
            for scale,entry in result['scales'].items():
                review = root/'smooth-review'/result['search']/result['parent']/scale/'results.json'
                if review.is_file():
                    checked = json.loads(review.read_text())
                    if (checked['search']!=result['search'] or checked['parent']!=result['parent']
                            or checked['scale']!=scale or set(checked['fields'])!=set(result['fields'])):
                        raise ValueError('Mismatched smoothing review')
                    entry['review'] = checked['summary']
            comparisons.append({k: result[k] for k in ('search', 'parent', 'scales', 'wall_seconds')})
        interventions,maps = map_results(root) if manifest.get('scope')=='development' else ([],[])
        return {'comparisons': comparisons, 'operations':operations(root), 'trials':development_trials(root),
                'regions':REGIONS,'interventions':interventions,'maps':maps,
                'grid':grid_comparisons(root),'adaptive_study':adaptive,
                'id': study_id, 'state': study['state'], 'reason': study['reason'],
                'profile': manifest['profile'], 'reproduction': manifest.get('reproduction'), 'methods': manifest.get('methods', []), 'started': study['started'],
                'jobs': jobs, 'decisions': decisions, 'released': released, 'events': events}
    finally:
        db.close()


def png(rgb):
    height, width, _ = rgb.shape
    def chunk(kind, data):
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', zlib.crc32(kind + data))
    scan = b''.join(b'\0' + row.tobytes() for row in rgb.astype(np.uint8))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(scan)) + chunk(b'IEND', b''))


def image_bytes(study_id, key, field, layer):
    run = read_run(study_id)
    job = next((j for j in [*run['jobs'],*run['maps']] if j['key'] == key), None)
    if job is None or job['sealed'] or not job['receipt'] or field not in job['receipt']['fields']:
        raise PermissionError('This image result is unavailable or sealed')
    root = PROJECT / '.nomad' / study_id
    config = json.loads((root / 'config.json').read_text())
    clean, truth, _ = study_field(field, Path(config['data_root']))
    rgb = np.repeat(clean[..., None], 3, axis=-1).astype(float)
    if layer != 'image':
        path = root / 'objects' / (job['artifact_hash'] + '.npz')
        if hashlib.sha256(path.read_bytes()).hexdigest() != job['artifact_hash']:
            raise ValueError('Corrupt score artifact')
        with np.load(path, allow_pickle=False) as maps:
            score = maps[field]
        predicted = score >= job['receipt']['threshold']
        if layer == 'prediction':
            rgb[predicted] = .45 * rgb[predicted] + .55 * np.array([44, 213, 179])
        elif layer == 'errors':
            rgb[truth & ~predicted] = [237, 151, 77]
            rgb[predicted & ~truth] = [210, 84, 125]
            rgb[predicted & truth] = .45 * rgb[predicted & truth] + .55 * np.array([44, 213, 179])
        else:
            raise ValueError('Unknown image layer')
    # Preview downsampling never changes native-grid scores or masks.
    stride = max(1, int(np.ceil(rgb.shape[0] / 512)))
    return png(rgb[::stride, ::stride])


def overlap_image(field, layer, preview=False):
    """Render only the public fixed comparison bound to its archived score digests."""
    from .grid_inference import verified_score
    study = research()['comparison']
    if field not in study['fields'] or layer not in ('original','overlap','changes','mask','image','reference'):
        raise ValueError('Unknown field or layer')
    root = PROJECT/'.nomad'/study['run']
    archive = PROJECT/'artifacts'/'reports'/study['run']/'comparison.json'
    record = json.loads(archive.read_text())
    fold = MARKED[field]['group']
    source = record['outputs'][fold]
    if source['fold'] != record['plan']['folds'][fold] or field not in source['fold']['test']:
        raise ValueError('Unbound comparison')
    config = json.loads((root/'config.json').read_text())
    image, truth, _ = study_field(field, Path(config['data_root']))
    stride = max(1, (image.shape[0]+511)//512) if preview else 1
    grid = np.s_[::stride, ::stride]
    rgb = np.repeat(image[grid][..., None], 3, axis=-1)
    truth = truth[grid]
    if layer == 'image':
        return png(rgb)
    if layer == 'reference':
        rgb[truth] = [37,230,169]
        return png(rgb)
    changed = verified_score(root, field, source['fields'][field])[grid] >= source['threshold']
    if layer == 'mask':
        return png(np.repeat(changed[..., None], 3, axis=-1).astype(np.uint8)*255)
    original = root/'objects'/(source['fold']['parent']+'.npz')
    if hashlib.sha256(original.read_bytes()).hexdigest() != original.stem:
        raise ValueError('Changed archived grid scores')
    with np.load(original, allow_pickle=False) as scores:
        before = scores[field][grid] >= source['fold']['parent_threshold']
    if layer == 'changes':
        rgb[changed & ~before & truth] = [37,230,169]
        rgb[before & ~changed & truth] = [255,162,44]
        rgb[changed & ~before & ~truth] = [234,85,138]
        rgb[before & ~changed & ~truth] = [88,150,255]
    else:
        predicted = before if layer == 'original' else changed
        rgb[predicted & truth] = [37,230,169]
        rgb[~predicted & truth] = [255,162,44]
        rgb[predicted & ~truth] = [234,85,138]
    return png(rgb)


def _revision():
    """Use the journal's own invalidation boundary without acquiring its rebuild lock."""
    return hashlib.sha256(json.dumps(publication_version()).encode()).hexdigest()


def image_overview():
    from .image_progress import fixed_preview_fields, trial_previews

    revision = _revision()
    record = research()
    comparison = record['comparison']
    best = record.get('best_fixed')
    fixed = {field: {key: value[key]['dice'] for key in ('parent','changed','delta')}
             for field,value in comparison['fields'].items()}
    available = (PROJECT/'.nomad'/comparison['run']/'objects').is_dir()
    run = record['studies']['development']
    _, maps = map_results(PROJECT/'.nomad'/run)
    development = {}
    for job in maps:
        if job['action']!='overlap' or not (PROJECT/'.nomad'/run/'objects'/(job['artifact_hash']+'.npz')).is_file():
            continue
        for field,metrics in job['receipt']['fields'].items():
            development[field] = dict(run=run,job=job['key'],search=job['search'],dice=metrics['dice'])
    data = dict(fixed=fixed,fixed_available=available,development=development,trials=trial_previews(PROJECT),
                strongest_readout_control=record.get('strongest_readout_control'),
                archive=comparison['estimate'],best_fixed=best,best_fixed_images=fixed_preview_fields(PROJECT,best))
    data['revision'] = revision if revision==_revision() else None
    return data


def _runs(*, live=False):
    """Read counts without moving source coordinates or sealed scores into the browser."""
    runs = []
    for path in sorted((PROJECT/'.nomad').glob('*/ledger.sqlite')):
        root = path.parent
        try:
            db = sqlite3.connect(path.resolve().as_uri()+'?mode=ro', uri=True)
            db.row_factory = sqlite3.Row
            try:
                db.execute('BEGIN')
                row = db.execute('SELECT * FROM study').fetchone()
                if not row:
                    continue
                manifest = json.loads(row['manifest'])
                if manifest['profile'] not in ('study', 'native-benchmark'):
                    continue
                counts = dict(db.execute('SELECT state,count(*) FROM jobs GROUP BY state'))
                latest = db.execute("SELECT max(at) FROM events WHERE kind='committed'").fetchone()[0]
                common = dict(id=root.name, started=row['started'], state=row['state'], counts=counts,
                              latest=latest, scope=manifest.get('scope',manifest['profile']))
                if live:
                    # Output links require full assessment checks. Here only read the current lease.
                    program = (dict(current=adaptive_progress.current(root))
                               if manifest.get('scope')=='adaptive' else None)
                    tasks = [{k:task[k] for k in ('title','started','done','total','status')}
                             for task in operations(root) if task['status']=='running']
                    runs.append(dict(common,operations=tasks,adaptive_study=program))
                    continue
                active = [r[0] for r in db.execute("SELECT key FROM jobs WHERE state='leased' ORDER BY key")]
                groups = [dict(r) for r in db.execute("""
                    SELECT search, count(*) AS total, sum(state='committed') AS done
                    FROM jobs WHERE phase='inner' GROUP BY search ORDER BY search""")]
                reviews = sum(1 for _ in (root/'review').glob('*/*/*/T[0-9][0-9].json'))
                counts_by_task = {task:len(list((root/task).glob(pattern))) for task,pattern in (
                    ('smoothing','*/*/comparison.json'), ('controls','T*.json'),
                    ('mechanisms','T*.json'), ('sampling','T*.json'), ('repeats','T*.json'))}
                confirmations = [dict(r) for r in db.execute("""
                    SELECT search, count(*) AS total, sum(state='committed') AS done
                    FROM jobs WHERE phase='confirmation' GROUP BY search ORDER BY search""")]
                adaptive = dict(db.execute("""
                    SELECT count(*) AS total, coalesce(sum(state='committed'),0) AS done
                    FROM jobs WHERE phase='adaptive'""").fetchone())
                program = (adaptive_progress.snapshot(db,root,row,manifest,summary=True)
                           if manifest.get('scope')=='adaptive' else None)
                runs.append(dict(common,reason=row['reason'],active=active,groups=groups,adaptive=adaptive,
                                 operations=operations(root), reviews=reviews, tasks=counts_by_task,
                                 confirmations=confirmations,adaptive_study=program))
            finally:
                db.close()
        except (sqlite3.Error, ValueError, KeyError):
            continue
    return sorted(runs,key=lambda r:r['started'])


# Replace this pair together only after a complete, stable verification. A cold
# request cannot distinguish an outstanding failure from a retired attempt.
_verified_replacements = (None, {})


def live_work():
    """Read active desk owners, numeric counts and capacity without replaying publications."""
    commands = [item for item in COMMANDS.read() if item['status'] in ('starting','running')]
    trials = trial_status(timings=False)
    plans = []
    for path in sorted((PROJECT/'docs/progress/cycles').glob('*/plan.json')):
        plan = trial_records.read(path)
        if plan['id']!=path.parent.name:
            raise ValueError('Mismatched research cycle')
        plans.append(dict(id=plan['id'],plan=plan))
    queue = trial_records.capacity_queue(plans,local_status(plans),commands,trials)
    runs = _runs(live=True)
    revision = _revision()
    verified,successors = _verified_replacements
    running = {item['trial_id'] for item in commands if item.get('trial_id')}
    trial_records.classify(trials,running,successors if revision==verified else {})
    if revision!=verified:
        for item in trials:
            if item['status']=='blocked':
                item.update(ledger_status='blocked',status='verifying')
    return dict(revision=revision,runs=runs,commands=show_progress(commands,trials),
                trials=trials,trial_queue=queue)


def overview():
    global _verified_replacements
    revision = _revision()
    text = (PROJECT/'docs/progress/research-journal.md').read_text(encoding='utf-8')
    published = research()
    runs = _runs()
    commands = COMMANDS.read()
    record = live_trials(published,commands=commands)
    successors = trial_records.replacements(published)
    trial_topics = {}
    for area in record['areas']:
        for topic in area['threads']:
            if not (name := topic.get('trial')):
                continue
            effects = [effect for effect in topic['effects'] if effect.get('trial')==name]
            result = effects[-1] if effects else {}
            identity = topic['registration']['identity']
            trial_topics[name] = dict(area=area['id'], thread=topic['id'], title=topic['title'], status=topic['status'],
                                      registration=identity, superseded_by=successors.get((name,identity)),
                                      published=bool(topic.get('outcome')), effect=result.get('delta'),
                                      comparison=result.get('name'))
            if (topic.get('trigger') or topic.get('criterion')) and not topic.get('outcome'):
                trial_topics[name]['test'] = topic['control']
            if topic.get('registration',{}).get('design',{}).get('operator')=='directional-continuity' and topic.get('outcome'):
                trial_topics[name].update(profiles=sorted(topic['outcome']['results']['fields']),
                                          released=topic['outcome']['completed'])
    areas = [dict(id=a['id'], title=a['title'], question=a['question'], lead=a['lead'],
                  threads=[{k:t[k] for k in ('id','title','status','entries')} for t in a['threads']],
                  included=a['literature']['counts'].get('included',0) if a['literature'] else None,
                  proposals=len(a['literature']['proposals']) if a['literature'] else 0) for a in record['areas']]
    if revision==_revision():
        _verified_replacements = (revision,successors)
    else:
        revision = None
    return dict(revision=revision,runs=runs, journal=text, entries=record['entries'],
                commands=show_progress(commands,record['trials']),trials=record['trials'],trial_topics=trial_topics,
                trial_queue=record['trial_queue'],waiting_studies=record['waiting_studies'],
                strongest_readout_control=record.get('strongest_readout_control'),
                areas=areas, comparison=record['comparison']['estimate'],best_fixed=record.get('best_fixed'), **journey())


def review_detail(study_id, key, field):
    run = read_run(study_id)
    job = next((j for j in [*run['jobs'],*run['maps']] if j['key']==key), None)
    if (not job or job['sealed'] or not job['receipt'] or field not in MARKED
            or field not in job['receipt']['fields'] or job['phase'] not in ('inner','native','adaptive','maps')):
        raise PermissionError('Review unavailable for this result')
    parts = [job['search'], job['fold'], job['method']]
    if not all(re.fullmatch(r'[A-Za-z0-9_+-]+',p) for p in parts):
        raise ValueError('Invalid review key')
    root = PROJECT/'.nomad'/study_id
    if job['phase']=='maps':
        directory = root/'grid-actions'/job['search']/job['action']/job['fold']
        records = (directory/(field+'.json.gz')).read_bytes()
        proposals = (directory/(field+'.proposals.json')).read_bytes()
        if (hashlib.sha256(records).hexdigest()!=job['details']
                or hashlib.sha256(proposals).hexdigest()!=job['proposals']):
            raise ValueError('Changed grid assessment or proposals')
        result = json.loads(gzip.decompress(records))['methods'][job['method']]['review']
        result['worklists'] = json.loads(proposals)['worklists']
        return result
    directory = root.joinpath('review',*parts)
    path = directory/(field+'.json')
    if not path.exists():
        return {'pending':True}
    result = json.loads(path.read_text())
    raw = (directory/(field+'.proposals.json')).read_bytes()
    if (result['job']!=key or result['field']!=field or result['score_hash']!=job['artifact_hash']
            or hashlib.sha256(raw).hexdigest()!=result['pool_hash']):
        raise ValueError('Review record failed verification')
    result['worklists'] = json.loads(raw)['worklists']
    trace = root/'retrieval.json'
    receipt_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if trace.exists():
        key_path = path.relative_to(root/'review').as_posix()
        item = json.loads(trace.read_text()).get(key_path)
        if item:
            if item['receipt_hash']!=receipt_hash:
                raise ValueError('Retrieval trace failed verification')
            result['targets'] = item['targets']
    trial = root.joinpath('tangents',*parts,field+'.json')
    if trial.exists():
        item = json.loads(trial.read_text())
        proposals = trial.with_suffix('.proposals.json').read_bytes()
        if (item['parent']!=receipt_hash or hashlib.sha256(proposals).hexdigest()!=item['proposals']
                or item['worklist']!=json.loads(proposals)['worklists']['contrast']
                or item['baseline']!=result['results']['contrast']['summary']):
            raise ValueError('Orientation trial failed verification')
        result['tensor'] = dict(added=item['added'],results=item['changed'],worklist=item['worklist'])
    return result


def journey():
    archives = []
    for path in sorted((PROJECT/'artifacts/reports').glob('native*/results.json')):
        result = json.loads(path.read_text())
        if result.get('synthetic') is False and result['state']['state'] == 'complete':
            archives.append(dict(id=path.parent.name, scope=result['scope'],
                                 regions=result['region_dice'], fields=result['per_field']))
    progress = PROJECT/'.nomad/features/progress.json'
    return dict(archives=archives, progress=json.loads(progress.read_text()) if progress.exists() else None,
                figure=(PROJECT/'.nomad/figure1_lung_basal_lamina.jpg').is_file(),
                pitch={k: v['image']['axis_i_step_nm'] for k,v in MARKED.items()})


class DashboardServer(ThreadingHTTPServer):
    # A method page alone needs more sockets than the default accept queue,
    # while the desk, trial views and image inspector are also polling.
    request_queue_size = SOMAXCONN


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    timeout = 30

    def log_request(self, code='-', size='-'):
        route = urlparse(self.path).path
        if str(code) == '200' and (route.startswith('/api/') or route.endswith(('.css','.js','.jpg','.svg','.woff2'))):
            return
        print(f'{self.log_date_time_string()}  {code}  {self.command} {route}', flush=True)

    def handle(self):
        try:
            super().handle()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return

    def do_GET(self):
        request = urlparse(self.path)
        try:
            if request.path == '/api/health':
                from .desk import SESSION
                import os
                self.respond(json.dumps(dict(service='interplane',session=SESSION if os.getenv('INTERPLANE_DESK_MEMBER')
                                             else None)).encode(), 'application/json')
            elif request.path == '/microscopy':
                from .desk import microscopy_urls
                targets = microscopy_urls()
                if len(targets)==1:
                    self.send_response(303)
                    self.send_header('Content-Length','0')
                    self.send_header('Cache-Control','no-store')
                    self.send_header('Location',targets[0])
                    self.end_headers()
                    return
                links = ''.join(f'<p><a href="{url}">{url}</a></p>' for url in targets)
                info = links or '<p>No local microscopy desk is running for this checkout.</p><code>interplane microscopy desk --open</code>'
                self.respond(('<!doctype html><meta charset="utf-8"><title>Microscopy · INTERPLANE</title>'
                              '<link rel="stylesheet" href="/overview.css"><main class="shell">'
                              '<h1>Microscopy</h1>'+info+'<p><a href="/">Research dashboard</a></p></main>').encode(),
                             'text/html',200 if targets else 503)
            elif request.path == '/api/live-work':
                self.respond(json.dumps(live_work()).encode(), 'application/json')
            elif request.path == '/api/desk-publication':
                from .desk_view import publication
                self.respond(json.dumps(publication()).encode(), 'application/json')
            elif request.path == '/api/overview':
                self.respond(json.dumps(overview()).encode(), 'application/json')
            elif request.path.removeprefix('/api') in METHOD_PAGES and request.path.startswith('/api/'):
                path = METHOD_PAGES[request.path.removeprefix('/api')]
                payload = dict(markdown=(PROJECT/path).read_text(encoding='utf-8'),source=path,pages=METHOD_PAGES)
                if request.path.startswith('/api/method/maps/'):
                    from interplane.map_sources import citations
                    payload['reviews'] = citations(Path(path).name)
                if Path(path).name=='protocol.md':
                    figures = (PROJECT/path).with_name('figures.md')
                    if figures.is_file():
                        payload['figures'] = dict(source=figures.relative_to(PROJECT).as_posix(),
                                                  markdown=figures.read_text(encoding='utf-8'))
                self.respond(json.dumps(payload).encode(), 'application/json')
            elif request.path == '/api/challenge':
                try:
                    payload = challenge.document(PROJECT/'.nomad')
                except (OSError,ValueError) as exc:
                    message = ('Fetch the original challenge files to open a local copy.'
                               if isinstance(exc,OSError) else str(exc))
                    payload = dict(source=challenge.SOURCE,error=message)
                    self.respond(json.dumps(payload).encode(),'application/json',503)
                    return
                self.respond(json.dumps(payload,allow_nan=False).encode(),'application/json')
            elif request.path in ('/presentation', '/presentation/'):
                self.respond((PROJECT/'web/presentation/index.html').read_bytes(), 'text/html')
            elif re.fullmatch(r'/presentation/(?:[a-z]+\.(?:css|js)|data/[a-z0-9-]+\.(?:png|json))', request.path):
                path = PROJECT/'web'/request.path[1:]
                mime = {'.js': 'text/javascript', '.css': 'text/css',
                        '.png': 'image/png', '.json': 'application/json'}
                self.respond(path.read_bytes(), mime[path.suffix])
            elif request.path in RENDERERS:
                directory = PROJECT/'third_party'/RENDERERS[request.path]
                self.respond((directory/request.path[1:]).read_bytes(),
                             'text/javascript')
            elif request.path == '/api/research':
                from .image_progress import (DIRECTIONAL, DIRECTIONAL_GAPS, directional_preview_fields,
                                             directional_gap_preview_fields, fixed_preview_fields)
                payload = live_trials(research(),commands=COMMANDS.read())
                available = (PROJECT/'.nomad'/payload['comparison']['run']/'objects').is_dir()
                fields = fixed_preview_fields(PROJECT,payload.get('best_fixed'))
                readers = {DIRECTIONAL:directional_preview_fields,DIRECTIONAL_GAPS:directional_gap_preview_fields}
                native = {t['trial']:readers[op](PROJECT,t['trial'])
                          for a in payload['areas'] for t in a['threads'] if t.get('outcome')
                          and (op:=t.get('registration',{}).get('design',{}).get('operator')) in readers}
                self.respond(json.dumps(dict(payload,images=available,best_fixed_images=fields,
                                             native_images=native),allow_nan=False).encode(),
                             'application/json')
            elif request.path == '/api/overlap':
                q = parse_qs(request.query)
                self.respond(overlap_image(q['field'][0], q['layer'][0], preview=q.get('preview')==['1']), 'image/png')
            elif request.path == '/api/image-overview':
                self.respond(json.dumps(image_overview()).encode(), 'application/json')
            elif request.path=='/api/ranking-windows':
                from interplane.selector_inspector import windows
                q = parse_qs(request.query,keep_blank_values=True,strict_parsing=True)
                if set(q)!={'trial','field'} or any(len(v)!=1 or not v[0] for v in q.values()):
                    raise ValueError('Choose one ranking comparison and one acquisition')
                result = windows(PROJECT,q['trial'][0],q['field'][0])
                self.respond(json.dumps(result,allow_nan=False).encode(),'application/json')
            elif request.path=='/api/route-choices':
                from interplane.route_inspector import inspect_routes
                q = parse_qs(request.query,keep_blank_values=True,strict_parsing=True)
                required = {'trial','field','grid'}
                if set(q) not in (required,required|{'choice'}) or any(len(v)!=1 or not v[0] for v in q.values()):
                    raise ValueError('Choose one census, field, grid and optional route pair')
                choice = int(q['choice'][0]) if 'choice' in q else None
                result = inspect_routes(PROJECT,q['trial'][0],q['field'][0],q['grid'][0],choice)
                self.respond(json.dumps(result,allow_nan=False).encode(),'application/json')
            elif request.path=='/api/serial-face':
                from interplane.serial_inspector import inspect_face
                q = parse_qs(request.query,keep_blank_values=True,strict_parsing=True)
                required = {'trial','plane','arm'}
                if set(q) not in (required,required|{'x','y'}) or any(len(v)!=1 or not v[0] for v in q.values()):
                    raise ValueError('Choose one transfer, plane and arm, with an optional native pixel')
                centre = (int(q['x'][0]),int(q['y'][0])) if 'x' in q else None
                result = inspect_face(PROJECT,q['trial'][0],q['plane'][0],q['arm'][0],centre)
                self.respond(json.dumps(result,allow_nan=False).encode(),'application/json')
            elif request.path in ('/api/reference-pixel','/api/native-profile'):
                q = parse_qs(request.query,keep_blank_values=True,strict_parsing=True)
                pixel = request.path=='/api/reference-pixel'
                required = {'trial','field','x','y'} if pixel else {'trial','field','site'}
                if set(q)!=required or any(len(v)!=1 or not v[0] for v in q.values()):
                    raise ValueError('Identify a single trial, field and native location')
                if pixel:
                    from interplane.reference_inspector import inspect_pixel
                    result = inspect_pixel(PROJECT,q['trial'][0],q['field'][0],int(q['y'][0]),int(q['x'][0]))
                else:
                    from interplane.profile_inspector import profile
                    result = profile(PROJECT,q['trial'][0],q['field'][0],q['site'][0])
                self.respond(json.dumps(result,allow_nan=False).encode(),'application/json')
            elif request.path == '/api/trial-image':
                from .image_progress import trial_overlay
                q = parse_qs(request.query,keep_blank_values=True,strict_parsing=True)
                if (not {'trial','field'}<=set(q) or set(q)-{'trial','field','arm','preview','policy'}
                        or any(len(v)!=1 or not v[0] for v in q.values())):
                    raise ValueError('Choose a single comparison, field, arm and cutoff policy')
                image = trial_overlay(PROJECT,q['trial'][0],q['field'][0],q.get('preview')==['1'],
                                      arm=q.get('arm',[None])[0],policy=q.get('policy',['deployed'])[0])
                self.respond(png(image), 'image/png')
            elif request.path == '/api/journey':
                self.respond(json.dumps(journey()).encode(), 'application/json')
            elif request.path == '/figure.jpg':
                path = PROJECT/'.nomad'/challenge.SOURCE['figure']['path']
                self.respond(challenge.verified(path,'figure'), 'image/jpeg')
            elif request.path == '/api/agent-activity':
                from .agent_activity import agent_activity
                output_for = parse_qs(request.query).get('output', [None])[0]
                activity = agent_activity(PROJECT, output_for=output_for)
                self.respond(json.dumps(activity).encode(), 'application/json')
            elif request.path == '/api/agents':
                self.respond(json.dumps(read_agents()).encode(), 'application/json')
            elif request.path == '/api/runs':
                runs = []
                for path in sorted((PROJECT / '.nomad').glob('*/ledger.sqlite')):
                    try:
                        run = read_run(path.parent.name)
                        runs.append({k: run[k] for k in ('id', 'state', 'profile', 'started')})
                    except (ValueError, sqlite3.Error, TypeError):
                        continue
                self.respond(json.dumps(sorted(runs, key=lambda r: r['started'])).encode(), 'application/json')
            elif request.path.startswith('/api/runs/'):
                self.respond(json.dumps(read_run(request.path.rsplit('/', 1)[-1])).encode(), 'application/json')
            elif request.path == '/api/review':
                q = parse_qs(request.query)
                result = review_detail(*(q[k][0] for k in ('run','job','field')))
                self.respond(json.dumps(result).encode(), 'application/json')
            elif request.path == '/api/image':
                q = parse_qs(request.query)
                self.respond(image_bytes(*(q[k][0] for k in ('run', 'job', 'field', 'layer'))), 'image/png')
            else:
                files = {'/': 'index.html' if 'run' in parse_qs(request.query) else 'overview.html',
                         '/monitor': 'index.html', '/journal': 'overview.html',
                         '/challenge': 'challenge.html', '/challenge.js': 'challenge.js',
                         '/challenge.css': 'challenge.css',
                         **{route:'method.html' for route in METHOD_PAGES},
                         '/method.js':'method.js', '/method.css':'method.css',
                         '/interplane.svg':'interplane.svg',
                         '/research': 'research.html', '/research.js': 'research.js','/evidence.js':'evidence.js',
                         '/research.css': 'research.css','/selection.js':'selection.js','/selection.css':'selection.css',
                         '/routes.js':'routes.js','/routes.css':'routes.css','/flank.js':'flank.js',
                         '/pairing.js':'pairing.js','/allocation.js':'allocation.js',
                         '/overview.js': 'overview.js', '/overview.css': 'overview.css',
                         '/app.js': 'app.js', '/style.css': 'style.css',
                         '/instrument-sans.woff2': 'instrument-sans.woff2'}
                if request.path not in files:
                    self.send_error(404)
                    return
                name = files[request.path]
                types = {'html': 'text/html', 'js': 'text/javascript', 'css': 'text/css', 'woff2': 'font/woff2',
                         'svg': 'image/svg+xml'}
                mime = types[name.rsplit('.', 1)[-1]]
                self.respond((PROJECT / 'web' / name).read_bytes(), mime)
        except PermissionError as exc:
            self.respond(json.dumps({'error': str(exc)}).encode(), 'application/json', 403)
        except (ValueError, KeyError, StopIteration, sqlite3.Error, OSError, TypeError) as exc:
            self.respond(json.dumps({'error': str(exc)}).encode(), 'application/json', 400)

    def respond(self, body, content_type, status=200):
        self.send_response(status)
        self.send_header('Content-Length', str(len(body)))
        if content_type.startswith('text/') or content_type == 'application/json':
            content_type += '; charset=utf-8'
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--open', action='store_true', help='Open the monitor in the default browser')
    args = parser.parse_args()
    server = DashboardServer(('127.0.0.1', args.port), Handler)
    print(f'INTERPLANE monitor · http://127.0.0.1:{args.port}', flush=True)
    if args.open:
        import webbrowser
        webbrowser.open(f'http://127.0.0.1:{server.server_port}/')
    server.serve_forever()


if __name__ == '__main__':
    main()
