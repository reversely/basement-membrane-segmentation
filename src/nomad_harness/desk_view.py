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
from .desk import command_history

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
    catalog = load(PROGRESS/'research-areas.json')
    areas = []
    for area in catalog['areas']:
        folder = PROGRESS/'literature'/area['id']
        if not (folder/'queries.json').exists():
            continue
        queries = load(folder/'queries.json')
        receipts = [load(folder/'searches'/(q['id']+'.json')) for q in queries
                    if (folder/'searches'/(q['id']+'.json')).is_file()]
        ids = {p['id'] for r in receipts for p in r['papers']}
        screening = load(folder/'screening.json') if (folder/'screening.json').exists() else []
        findings = load(folder/'findings.json') if (folder/'findings.json').exists() else {}
        screened = {s['id'] for s in screening}
        areas.append(dict(title=area['title'], searches=len(receipts), total=len(queries), papers=len(ids),
                          screened=len(ids & screened), selected=sum(s['status']=='included' for s in screening),
                          proposals=len(findings.get('proposals', [])), conclusion=findings.get('conclusion', '')))
    running = []
    for db in STATE.glob('*/ledger.sqlite'):
        running.extend((db.parent.name, op) for op in operations(db.parent) if op['status'] == 'running')
    entries = []
    for section in (PROGRESS/'research-journal.md').read_text(encoding='utf-8').split('\n## ')[1:]:
        header, tags, text, *_ = section.split('\n\n')
        stamp, title = header.split(' | ', 1)
        entries.append(dict(date=stamp.split(' · ')[-1], title=title, text=text,
                            stage=tags.split('**')[1] if tags.startswith('**') else ''))
    results = REPORTS/catalog['studies']['overlap']/'comparison.json'
    return dict(areas=areas, entries=entries, running=running, jobs=command_history(),
                threads=sum(len(a['threads']) for a in catalog['areas']),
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
        elif entries:
            row('No active jobs', INK, True, right='Waiting for a registered comparison')
            if jobs:
                row('Last command    '+jobs[-1]['label'], MUTED, right=jobs[-1]['status'])
        if data['comparison']:
            result = data['comparison']
            totals = result['means']
            label('Fixed comparison    /    '+data['scope'], 'Same collection  ·  exploratory')
            row('Metric                Original W+E      Overlap      Change       Relative', MUTED)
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
        for area in areas:
            label(area['title'], f"{area['searches']}/{area['total']} searches")
            bar = min(24, body//3)
            fraction = int(bar * area['screened'] / area['papers']) if area['papers'] else 0
            row('━'*fraction+'·'*(bar-fraction)+f"    {area['screened']}/{area['papers']} screened",
                SKY, right=f"{area['selected']} included    {area['proposals']} proposals")
            paragraph(area['conclusion'] or 'Screening evidence and recording transfer limits.', 3)
        label('Evidence and decisions')
        row(url+'/research', SKY)
        row('Research proposals require a separate experiment decision.', MUTED)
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
