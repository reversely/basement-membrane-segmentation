"""Live terminal views for the research workspace. Read from the same records as the UI."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from functools import lru_cache
import json
import os
import re
import shutil
import sqlite3
import sys
import textwrap
import time
from urllib.request import urlopen

from . import adaptive_progress, trial_records
from .data import ROOT
from .dashboard import _revision, operations
from .desk import Commands, show_progress, trial_status
from .research_map import research, publication_version
from .cycle_records import local_status

PROGRESS = ROOT / 'docs' / 'progress'
REPORTS = ROOT / 'artifacts' / 'reports'
STATE = ROOT / '.nomad'
INK, MUTED, MINT, SKY, AMBER = 'E5F2ED', '90ACA5', '6CE0BC', '8EC7FF', 'FFBD86'
BASE, HEADER = '101F23', '163D39'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def colour(code, background=False):
    r, g, b = bytes.fromhex(code)
    return f'\033[{48 if background else 38};2;{r};{g};{b}m'


def safe(text):
    return re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', str(text)).strip()


@lru_cache(maxsize=1)
def _published(version):
    """Remember invalid records too. Otherwise each display tick repeats the same failed full build."""
    try:
        catalog = research()
    except (ValueError, KeyError, TypeError) as exc:
        return dict(issue=safe(exc))
    areas = []
    for area in catalog['areas']:
        lit = area.get('literature')
        if not lit:
            continue
        areas.append(dict(title=area['title'],searches=sum(q['status']=='recorded' for q in lit['searches']),
                          total=len(lit['searches']),papers=lit['records'],screened=lit['screened'],
                          selected=lit['counts'].get('included',0),proposals=len(lit['proposals']),
                          rounds=lit['rounds'],completed=lit['completed'],ideas=lit['registered']+lit['proposals'],
                          conclusion=lit['conclusion']))
    entries = [dict(date=e['date'],title=e['title'],text=e['blocks'][0],stage=e['stage'])
               for e in catalog['entries']]
    results = REPORTS/catalog['studies']['overlap']/'comparison.json'
    return dict(areas=areas, entries=entries, review=catalog['review'],replacements=trial_records.replacements(catalog),
                threads=sum(len(a['threads']) for a in catalog['areas']), best_fixed=catalog['best_fixed'],
                scope=catalog['studies']['overlap'], comparison=load(results)['results'] if results.exists() else None)


def publication():
    """One verified edition, shared by all attached views and the dashboard."""
    revision = _revision()
    report = dict(_published(publication_version()))
    pairs = report.pop('replacements',{})
    return dict(revision=revision if revision==_revision() else None,report=report,
                replacements=[[trial,identity,new] for (trial,identity),new in pairs.items()])


def _edition(packet):
    report = dict(packet['report'])
    if 'issue' not in report:
        report['replacements'] = {(trial,identity):new for trial,identity,new in packet['replacements']}
    return report


class MonitorPublication:
    """Read the Monitor's verified report without delaying live numeric progress."""
    def __init__(self,port):
        self.url = f'http://127.0.0.1:{port}/api/desk-publication'
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.future = self.latest = None

    def fetch(self):
        with urlopen(self.url,timeout=90) as response:
            return json.load(response)

    def __call__(self):
        revision = _revision()
        if self.future is not None and self.future.done():
            future,self.future = self.future,None
            try:
                self.latest = future.result()
            except (OSError,ValueError) as exc:
                return dict(issue=safe(exc))
        if self.latest is not None and self.latest['revision']==revision:
            return _edition(self.latest)
        if self.future is None:
            self.future = self.pool.submit(self.fetch)
        return dict(verifying=True)


def collect(view, commands, publication_reader=None):
    """Poll only the live sources shown by this pane. Never join a job view to a literature rebuild."""
    data = {}
    def current():
        return publication_reader() if publication_reader else _published(publication_version())
    if view in ('Overview', 'Research', 'Journal'):
        report = current()
        if 'issue' in report or report.get('verifying'):
            data.update(report)
        elif view == 'Journal':
            data['entries'] = report['entries']
        elif view == 'Research':
            data.update(areas=report['areas'], review=report['review'])
        else:
            data.update(report)
    if view == 'Overview':
        data['running'] = [(db.parent.name, op) for db in STATE.glob('*/ledger.sqlite')
                           for op in operations(db.parent) if op['status'] == 'running']
    if view in ('Overview', 'Jobs', 'Trials'):
        jobs = commands.read()
        live = {j['trial_id']:j for j in jobs if 'trial_id' in j and j['status'] in ('starting','running')}
        if view == 'Trials':
            trials = trial_status()
            successors = {}
            if any(t['status']=='blocked' for t in trials):
                report = current()
                successors = report.get('replacements',{})
                if 'issue' in report:
                    data['issue'] = report['issue']
                elif report.get('verifying'):
                    data['verifying'] = True
            trial_records.classify(trials,live,successors)
            if data.get('verifying'):
                for trial in trials:
                    if trial['status']=='blocked':
                        trial['status'] = 'verifying'
            plans = []
            for path in sorted((PROGRESS/'cycles').glob('*/plan.json')):
                plan = load(path)
                if plan['id'] != path.parent.name:
                    raise ValueError('Mismatched research cycle')
                plans.append(dict(id=plan['id'], plan=plan))
            cycles = local_status(plans)
            data.update(trials=trials, cycles=cycles, queue=trial_records.capacity_queue(plans,cycles,jobs,trials))
        else:
            if live:
                show_progress(jobs,trial_status(timings=False,only=live))
            if view=='Overview':
                for job in jobs:
                    study = job.get('study_id')
                    if job['status']=='running' and study and re.fullmatch('[A-Za-z0-9_-]+',study):
                        task = adaptive_progress.current(STATE/study)
                        if task:
                            job.update(progress=task,label=f"{study} · {task['search']} · {task['stage']}",
                                       detail=task['detail'])
            data['jobs'] = jobs
    return data


def screen(view, data, width, height, port, online):
    width, height = max(1, width-1), max(1, height-1)
    pad = 3 if width >= 70 else 1
    body = max(1, width-pad*2)
    lines = []

    def row(text='', tone=INK, strong=False, bg=BASE, right=''):
        left, right = safe(text), safe(right)
        if right and len(left) + len(right) + 2 <= body:
            left = left.ljust(body-len(right)) + right
        if len(left) > body:
            left = left[:body-1].rstrip()+'…'
        style = '\033[0m'+colour(bg, True)+colour(tone)+('\033[1m' if strong else '')
        lines.append(style + ((' '*pad)+left).ljust(width)[:width] + '\033[0m')

    def paragraph(text, limit=2):
        for part in textwrap.wrap(safe(text), width=body, max_lines=limit, placeholder='…'):
            row(part, MUTED)

    def label(text, right=''):
        row()
        row(text.upper(), MINT, True, right=right)

    areas, entries = data.get('areas', ()), data.get('entries', ())
    jobs = data.get('jobs', ())
    active = [j for j in jobs if j['status'] in ('starting','running')]
    row('INTERPLANE   /   LUNG TEM     /     '+view.upper(), MINT, True, HEADER,
        datetime.now().astimezone().strftime('%a %d %b  ·  %H:%M %Z'))
    url = f'http://127.0.0.1:{port}'
    row('Basal lamina localization and cross-modal morphometry', INK, True, HEADER,
        url if online else 'Monitor reconnecting')
    if 'issue' in data:
        label('Research update unavailable')
        paragraph(data['issue'])
        paragraph(r'Checking for new records. After a code update, reload with .\interplane.cmd desk --refresh '+view)
    if data.get('verifying'):
        row('Monitor is checking new publications…', SKY)
    if view == 'Overview':
        running = data['running']
        counts = f"{data['threads']} threads   /   {len(entries)} entries" if 'threads' in data else ''
        label('In progress' if running or active else 'Current state', counts)
        for name, task in running:
            row(name+'    '+task['title'], SKY, True, right=f"{task['done']} / {task['total']}")
            row(task['detail'], MUTED)
        for job in sorted(active,key=lambda j:'progress' not in j):
            row(job['label'],SKY,True,right=job['status'])
            if 'progress' in job:
                p = job['progress']
                size = min(36,body//3)
                filled = p['done']*size//p['total']
                text = '━'*filled+'·'*(size-filled)
                if 'study_id' in job:
                    text += f"   {p['done']} / {p['total']}"
                row(text,MINT,right=job.get('detail','Ctrl+B  w    /    Trials'))
        if not active and not running and entries:
            row('No active jobs', INK, True, right='See Research for decisions and open questions')
            if jobs:
                row('Last command    '+jobs[-1]['label'], MUTED, right=jobs[-1]['status'])
        if data.get('comparison'):
            best = data.get('best_fixed')
            result = best or data['comparison']
            totals = dict(parent=best['reference'],changed=best['candidate']) if best else result['means']
            study = best['trial'] if best else data['scope']
            label('Five regions    /    '+study, 'Same collection  ·  exploratory')
            previous,current = ('Overlap W+E','Candidate') if best else ('Original W+E','Overlap')
            row(f"{'Metric':<21}{previous:>12}{current:>13}      Change       Relative", MUTED)
            for key in ('dice', 'precision', 'recall'):
                a, b = (totals[k][key] for k in ('parent','changed'))
                if None in (a, b):
                    row(key.title() + '    unavailable', AMBER)
                    continue
                relative = f'{(b-a)/a:+.2%}' if a else 'n/a'
                row(f'{key.title():<21}{a:>12.2%}{b:>13.2%}{(b-a)*100:>+10.2f} pp{relative:>13}',
                    INK if key != 'dice' else MINT, key == 'dice')
            if body >= 65:
                row('  ·  '.join(f"{g} {r['delta']['dice']*100:+.2f}" for g, r in result['regions'].items()), MUTED)
        if areas:
            label('Research areas', 'Valency   /   records by area')
        for a in areas:
            row(a['title'], SKY, right=f"{a['screened']}/{a['papers']} screened    {a['proposals']} proposed")
        if entries and height-len(lines) >= 5:
            label('Latest journal entry', entries[-1]['date'])
            paragraph(entries[-1]['text'])
    elif 'issue' in data or (data.get('verifying') and view!='Trials'):
        pass
    elif view == 'Research':
        total = data['review']
        row(f"{total['queries']} searches    {total['hits']} hits    {total['distinct']} distinct sources    "
            f"{total['included']} retained", INK, True, right='Valency    /    title and abstract screening')
        for area in areas:
            latest = area['rounds'][-1]
            label(area['title'], f"Round {len(area['rounds'])}   ·   {latest['status']}   ·   {area['searches']}/{area['total']} searches")
            bar = min(24, body//3)
            fraction = int(bar * area['screened'] / area['papers']) if area['papers'] else 0
            row('━'*fraction+'·'*(bar-fraction)+f"    {area['screened']}/{area['papers']} screened",
                SKY, right=f"{area['selected']} included    {area['proposals']} proposals")
            paragraph(area['conclusion'] or 'Screening evidence and recording transfer limits.', 2)
            if height>=30:
                for idea in area['completed']+area['ideas']:
                    row('  '+idea['title'],MINT if idea.get('outcome') else INK,right=idea['stage_label'])
        label('Evidence and decisions',url+'/research')
        row('Open proposals require an experiment decision before training.', MUTED)
    elif view == 'Trials':
        trials = data['trials']
        def cost(t):
            coverage = t.get('cost_coverage',{})
            lost = coverage.get('missing',0)+coverage.get('partial',0)
            note = f"  ·  {lost} incomplete timing" if lost else ''
            return f"{t['cpu_seconds']/60:.1f} CPU min"+note
        label('Controlled comparisons',f"{len(trials)} registered ledgers")
        for wait in data.get('queue',[]):
            row('Queued    '+wait['id'],AMBER,True,right=f"{wait['occupied']}/{wait['capacity']} numeric slots in use")
        cycles = sorted(data.get('cycles',[]),key=lambda c:c['status']!='running')
        for cycle in cycles:
            if cycle['status'] in ('complete','exhausted'):
                continue
            budget,used,who = cycle['limits'],cycle['used'],cycle['investigator']
            row(cycle['id']+'    '+cycle['status'],INK,True,
                right=f"{used['turns']}/{budget['turns']} turns  ·  {used['output_tokens']:,} generated tokens")
            event = cycle['last_event']
            if cycle.get('five',{}).get('assignments'):
                scope = f"{len(cycle['five']['assignments'])} five-region assignments"
            elif 'additional_fits' in budget:
                scope = f"{used['fits']}/{budget['additional_fits']} fits reserved"
            elif 'searches' in budget:
                scope = f"{used['searches']}/{budget['searches']} searches"
            else:
                scope = f"{len(cycle['dispatches'])} numeric studies dispatched"
            row('Investigator    '+who['task'] if who else 'Latest    '+event['event'],SKY,right=scope)
        superseded = [t for t in trials if t['status']=='superseded']
        unfinished = sorted([t for t in trials if t['status'] not in ('complete','superseded')],
                            key=lambda t:(t['status']!='running',-t['started']))
        for trial in unfinished:
            state = trial['status']
            label(trial['id'].replace('-',' '),state+'    ·    '+cost(trial))
            for phase in trial['stages'][-1:]:
                done,total = phase['done'],phase['total']
                length = min(36,max(4,body-60))
                fill = done*length//total
                tone = AMBER if phase['blocked'] else MINT if done==total else SKY
                row(f"{phase['phase'].capitalize():<17} "+'━'*fill+'·'*(length-fill)+f"    {done:>3} / {total:<3}",
                    tone,right=f"{phase['attempts']} attempts" if phase['attempts']!=total else '')
            if state=='running' and trial['current']:
                c = trial['current']
                row('  Working on '+c['fold']+'   /   '+c['method'],INK,True,
                    right=f"{time.time()-c['since']:.0f} s this job")
        completed = [t for t in trials if t['status']=='complete']
        for cycle in cycles:
            for name,allocation in cycle.get('allocations',{}).items():
                current,limit = allocation['used'],allocation['limits']
                suffix = (f"  ·  {current['searches']}/{limit['searches']} searches" if 'searches' in limit
                          else f"  ·  {current['output_tokens']:,} generated tokens")
                row(name.capitalize()+'    '+str(len(allocation['entries']))+' investigations',
                    AMBER if allocation['errors'] else MUTED,
                    right=f"{current['turns']}/{limit['turns']} turns"+suffix)
        label('Released results',f'{len(superseded)} superseded attempts    ·    '+url+'/research')
        for t in sorted(completed,key=lambda x:-x['updated'])[:max(0,height-len(lines)-1)]:
            row(t['id'].replace('-',' ').title(),MUTED,right=cost(t))
    elif view == 'Jobs':
        label('Command history', f'{len(active)} active    {len(jobs)} total')
        row('Started     Job        Status         Command', MUTED,right='Duration')
        for job in jobs[-max(1,height-12):]:
            start = datetime.fromtimestamp(job['started']).strftime('%H:%M:%S')
            state = job['status']
            duration = (job['ended'] or time.time())-job['started']
            tone = MINT if state=='complete' else SKY if job in active else AMBER
            row(f"{start}    {job['id'][:7]}    {state:<14} {job['label']}",tone,
                right='—' if state=='interrupted' else f'{duration:.1f}s')
        if jobs:
            last = (active or jobs)[-1]
            path = STATE/'desk'/'commands'/last['id']/'output.log'
            label('Current output' if active else 'Last output',last['label'])
            if path.is_file():
                with path.open('rb') as log:
                    log.seek(max(0,path.stat().st_size-8192))
                    text = log.read().decode('utf-8',errors='replace')
                for line in text.splitlines()[-max(1,height-len(lines)-2):]:
                    row(line, MUTED)
    elif view == 'Journal':
        label('Recent entries', url+'/journal')
        count = max(1, (height-6)//4)
        for entry in entries[-count:]:
            row()
            row(entry['date']+'    '+entry['title'], SKY, True, right=entry['stage'])
            paragraph(entry['text'])
    else:
        raise ValueError('Unknown desktop view')
    lines = lines[:height-1]
    while len(lines) < height-1:
        row()
    row('Ctrl+B  w   Windows      Ctrl+B  d   Detach', MINT, False, HEADER, 'interplane desk   Reconnect')
    return '\033[H' + '\r\n'.join(lines)


def show(view, port):
    if os.name == 'nt':
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.GetStdHandle.restype = wintypes.HANDLE
        handle = wintypes.HANDLE(kernel.GetStdHandle(-11))
        mode = wintypes.DWORD()
        if kernel.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel.SetConsoleMode(handle, mode.value | 4)
    sys.stdout.reconfigure(encoding='utf-8', newline='\n')
    previous, last, online = '', 0., False
    commands = Commands()
    publication_reader = MonitorPublication(port)
    print('\033[?25l\033[2J', end='')
    try:
        while True:
            cols, rows = shutil.get_terminal_size()
            if time.monotonic()-last > 12:
                try:
                    with urlopen(f'http://127.0.0.1:{port}/api/health', timeout=1) as response:
                        online = json.load(response).get('service') == 'interplane'
                except (OSError, ValueError):
                    online = False
                last = time.monotonic()
            try:
                frame = screen(view, collect(view, commands, publication_reader), cols, rows, port, online)
            except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as exc:
                frame = '\033[H\033[2JResearch record unavailable. ' + safe(exc)
            if frame != previous:
                print(frame, end='', flush=True)
                previous = frame
            time.sleep(2)
    finally:
        publication_reader.pool.shutdown(wait=False,cancel_futures=True)
        print('\033[0m\033[?25h', end='', flush=True)
