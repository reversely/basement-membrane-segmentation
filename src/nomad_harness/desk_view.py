"""Live terminal views for the research workspace. Read from the same records as the UI."""
from datetime import datetime
import json
import os
import re
import shutil
import sys
import textwrap
import time
from urllib.request import urlopen

from .data import ROOT
from .dashboard import operations
from .desk import command_history, trial_status
from .research_map import research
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


def collect():
    catalog = research()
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
    running = []
    for db in STATE.glob('*/ledger.sqlite'):
        running.extend((db.parent.name, op) for op in operations(db.parent) if op['status'] == 'running')
    entries = [dict(date=e['date'].split(' · ')[-1],title=e['title'],text=e['blocks'][0],stage=e['stage'])
               for e in catalog['entries']]
    results = REPORTS/catalog['studies']['overlap']/'comparison.json'
    jobs = command_history()
    trials = trial_status()
    live = {j.get('trial_id') for j in jobs if j['status'] in ('starting','running')}
    for t in trials:
        if t['status']=='running' and t['id'] not in live:
            t['status']='interrupted'
    return dict(areas=areas, entries=entries, running=running, jobs=jobs,review=catalog['review'],trials=trials,
                threads=sum(len(a['threads']) for a in catalog['areas']),
                cycles=local_status(catalog['cycles']), best_fixed=catalog['best_fixed'],
                scope=catalog['studies']['overlap'], comparison=load(results)['results'] if results.exists() else None)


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

    areas, entries = data['areas'], data['entries']
    jobs = data['jobs']
    active = [j for j in jobs if j['status'] in ('starting','running')]
    row('NOMAD     /     LUNG TEM     /     '+view.upper(), MINT, True, HEADER,
        datetime.now().astimezone().strftime('%a %d %b  ·  %H:%M %Z'))
    url = f'http://127.0.0.1:{port}'
    row('Basement membrane segmentation and quantification', INK, True, HEADER,
        url if online else 'Monitor reconnecting')
    if view == 'Overview':
        running = data['running']
        label('In progress' if running or active else 'Current state', f"{data['threads']} threads   /   {len(entries)} entries")
        if running:
            for name, task in running[:2]:
                row(name+'    '+task['title'], SKY, True, right=f"{task['done']} / {task['total']}")
                row(task['detail'], MUTED)
        elif active:
            for job in active[:2]:
                row(job['label'],SKY,True,right=job['status'])
                if 'progress' in job:
                    p = job['progress']
                    size = min(52,body//2)
                    filled = p['done']*size//p['total']
                    row('━'*filled+'·'*(size-filled),MINT,right='Ctrl+B  w    /    Trials')
        elif entries:
            row('No active jobs', INK, True, right='See Research for decisions and open questions')
            if jobs:
                row('Last command    '+jobs[-1]['label'], MUTED, right=jobs[-1]['status'])
        if data['comparison']:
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
        label('Research areas', 'Valency   /   records by area')
        for a in areas:
            row(a['title'], SKY, right=f"{a['screened']}/{a['papers']} screened    {a['proposals']} proposed")
        if height-len(lines) >= 5:
            label('Latest journal entry', entries[-1]['date'])
            paragraph(entries[-1]['text'])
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
        for cycle in data.get('cycles',[]):
            budget,used,who = cycle['limits'],cycle['used'],cycle['investigator']
            row(cycle['id']+'    '+cycle['status'],INK,True,
                right=f"{used['turns']}/{budget['turns']} turns  ·  {used['output_tokens']:,} generated tokens")
            event = cycle['last_event']
            row('Investigator    '+(who['task'] if who else event['event']),SKY,
                right=f"{len(cycle.get('five',{}).get('assignments',{}))} five-region assignments")
            for name,allocation in cycle.get('allocations',{}).items():
                current,limit = allocation['used'],allocation['limits']
                suffix = (f"  ·  {current['searches']}/{limit['searches']} searches" if 'searches' in limit
                          else f"  ·  {current['output_tokens']:,} generated tokens")
                row(name.capitalize()+'    '+str(len(allocation['entries']))+' investigations',
                    AMBER if allocation['errors'] else MUTED,
                    right=f"{current['turns']}/{limit['turns']} turns"+suffix)
        unfinished = sorted([t for t in trials if t['status']!='complete'],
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
        label('Released results',url+'/research')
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
        label('Recent entries    /    Toronto time', url+'/journal')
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
    row('Ctrl+B  w   Windows      Ctrl+B  d   Detach', MINT, False, HEADER, 'nomad desk   Reconnect')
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
    print('\033[?25l\033[2J', end='')
    try:
        while True:
            cols, rows = shutil.get_terminal_size()
            if time.monotonic()-last > 12:
                try:
                    with urlopen(f'http://127.0.0.1:{port}/api/health', timeout=1) as response:
                        online = json.load(response).get('service') == 'nomad'
                except (OSError, ValueError):
                    online = False
                last = time.monotonic()
            try:
                frame = screen(view, collect(), cols, rows, port, online)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                frame = '\033[H\033[2JResearch record unavailable. ' + safe(exc)
            if frame != previous:
                print(frame, end='', flush=True)
                previous = frame
            time.sleep(2)
    finally:
        print('\033[0m\033[?25h', end='', flush=True)
