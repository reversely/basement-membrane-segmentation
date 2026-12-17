"""Read a named source, test its actual gate on drawings, then ask an evidence-bound investigator."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from . import continuation_design, matrix_research
from .cycle import Allocation, pin
from .data import MARKED, ROOT
from .investigator import choice, many, record, string
from .trial_control import PUBLIC, digest, read, slug, source, stamp


PHASE = ROOT/'docs/NOMAD_Phase_2.md'
STUDY = ROOT/'studies/cofi'


def original_sections():
    result = {}
    parts = re.split(r'(?m)(?=^#{2,3} )',PHASE.read_text(encoding='utf-8'))
    for part in parts:
        header = re.match(r'### (\d+\.\d+)\. (.*)\n',part)
        if header:
            links = re.findall(r'\[([^\n\]]+)\]\((https?://[^\s)]+)\)',part)
            result[header[1]] = dict(title=header[2],text=part.strip(),
                                     sources=[dict(name=k,url=url) for k,url in links])
    return result


def rules(root):
    spec = read(root/'references.json')
    if (spec['version']!=1 or spec['scope']!='fixed-exploratory' or spec['reference']!='cofi'
            or spec['area']!='prompting' or spec['searches']!=2 or spec['hits_per_search']<1
            or spec['original']!=['2.3','2.4'] or spec['filters']!=dict(min_area=1000,threshold=0.5,
                extent_threshold=0.8,minimum_axis=275,condition='or')):
        raise ValueError('Unsupported original-source contract')
    return spec,digest(dict(spec=spec,protocol=source(root/'references.md'),phase=source(PHASE),
                            reference=read(STUDY/'reference.json')))


def trigger(root,spec,origins):
    candidates = []
    for name in sorted(origins):
        s = continuation_design.screen(root,name)
        cases = {k:v for k,v in s['recurring'].items() if k.split('/')[-1] in spec['observation']}
        if not s['eligible'] or not cases:
            continue
        result = read(PUBLIC/name/'results.json')['results']
        score = result['comparisons'][result['reference']]['estimate']['candidate']['dice']
        candidates.append(dict(trial=name,arm=s['candidate'],result=s['outcome'],changes=s['changes'],
                               dice=score,observations=cases))
    return min(candidates,key=lambda c:(-c['dice'],c['trial'])) if candidates else None


def sources():
    return {name:hashlib.sha256((STUDY/name).read_text(encoding='utf-8').encode()).hexdigest()
            for name in ['upstream.py','drawings.py','pyproject.toml','uv.lock']}


def validate_drawings(fields,filters):
    if set(fields)!=set(MARKED):
        raise ValueError('Incomplete drawing audit')
    for field,m in MARKED.items():
        row = fields[field]
        counts = dict(area=0,extent=0,survived=0)
        sizes = row['components']
        for r in sizes:
            key = ('area' if r['pixels']<filters['min_area'] else 'extent'
                   if max(r['width'],r['height'])<filters['minimum_axis'] else 'survived')
            if key!=r['stage'] or not 0<r['pixels']<=r['width']*r['height']:
                raise ValueError('Inconsistent component eligibility')
            counts[key] += r['pixels']
        pitch = m['image']['axis_i_step_nm']
        if (row['pitch_nm']!=pitch or row['region']!=m['group'] or len(sizes)!=row['before']
                or row['painted']!=m['drawing']['painted_pixels'] or row['painted']!=sum(counts.values())
                or row['after_area']!=sum(x['stage']!='area' for x in sizes)
                or row['after_extent']!=sum(x['stage']=='survived' for x in sizes)
                or row['extent_um']!=pitch*filters['minimum_axis']/1000
                or row['min_area_um2']!=pitch**2*filters['min_area']/1e6
                or row['lost_area']!=counts['area'] or row['lost_extent']!=counts['extent']
                or row['kept']!=counts['survived']
                or row['fraction_removed']!=(row['painted']-row['kept'])/row['painted']):
            raise ValueError('Invalid component audit for '+field)


def audit(lane,folder,spec,origins):
    path = folder/'registration.json'
    trigger_row = trigger(lane.public,spec,origins)
    if not trigger_row:
        raise ValueError('No fixed observation for the registered audit')
    plan = dict(policy=lane.identity,origins=origins,trigger=trigger_row,study=spec['study'],
                reference=read(STUDY/'reference.json'),filters=spec['filters'],audit_sources=sources(),
                registered=read(path)['registered'] if path.is_file() else stamp())
    pin(path,plan)
    receipt = folder/'audit.json'
    if not receipt.is_file():
        lane.log('upstream filter audit',trial=spec['reference'],parent=trigger_row['trial'])
        with tempfile.TemporaryDirectory(prefix='nomad-components-') as tmp:
            out = Path(tmp)/'components.json'
            subprocess.run([sys.executable,'-X','utf8','-m','nomad_harness.launch','cofi','audit',
                            '--registration',str(path),'--destination',str(out)],cwd=ROOT,
                           check=True,timeout=spec['audit_seconds'])
            fields = read(out)
        validate_drawings(fields,spec['filters'])
        pin(receipt,dict(registration=digest(plan),fields=fields,result=digest(fields),completed=stamp()))
    record = read(receipt)
    if record['registration']!=digest(plan) or record['result']!=digest(record['fields']):
        raise ValueError('Changed audit receipt')
    validate_drawings(record['fields'],spec['filters'])
    return plan,record


def brief(spec,plan,audit):
    sections = original_sections()
    fields = {f:{k:r[k] for k in ('region','before','after_area','after_extent','lost_area','lost_extent',
                                   'painted','fraction_removed','extent_um')} for f,r in audit['fields'].items()}
    return dict(observation=plan['trigger'],original_review=[sections[k]['text'] for k in spec['original']],
                implementation=plan['reference'],filters=spec['filters'],drawings=fields,
                observed_code='DeepLabV3 ResNet-50, one channel at 512 square. Bilinear probability resize to '
                    'native before area then extent. Width OR height passes. Removed pixels become 0 and can '
                    'be sampled as negative. At least .9 positive and at most 1 minus .9 negative, random '
                    'pools up to 200 each then farthest-first up to 20 per class. The implementation loads '
                    'original SAM ViT-H rather than README SAM 2. No supplied trained model or support list.')


def turn(lane,task,prompt,schema,validate,*,clarification=''):
    answer,_ = lane.turn(task,prompt,schema,validate,clarification=clarification)
    return dict(response_digest=answer['response_digest'],turn=answer['request'],usage=answer['usage'],
                completed=answer['ended']),answer['response']


def screened_turn(lane,task,prompt,schema,validate,readings):
    """Bind citations to returned IDs. A rejected review stays charged and cannot authorize work."""
    rejected = [a for a in lane.state['attempts'].get(task,[]) if a['status'] in ('failed','rejected')]
    if not rejected:
        return turn(lane,task,prompt,schema,validate)
    previous = rejected[-1]
    answer = read(lane.local/'turns'/task/str(previous['attempt'])/'response.json')
    if (answer['request']!=previous['request'] or digest(answer['response'])!=answer['response_digest']
            or answer['status']!='returned' or len(rejected)>=lane.limits['attempts_per_review']):
        raise ValueError('No admissible review revision')
    draft = answer['response']
    included = sorted(r['id'] for r in draft['screening'] if r['status']=='included' and r['id'] in readings)
    if not included or not set(draft['sources'])-set(included):
        raise ValueError('Review rejected for a reason other than a citation outside the screening set')
    packet = dict(draft=draft,source_ids=included,reason=previous['reason'])
    clarify = ('Your proposed review was rejected. The sources field accepts only included Valency paper IDs, '
               'one per work. The source repository and local measurements are already attached by the controller. '
               'Return the exact IDs supporting this review, or withdraw the review. Do not add studies or alter '
               'the scientific proposal. No tools.\n'+json.dumps(packet,ensure_ascii=False,separators=(',',':')))
    def check(value):
        if value['action']=='withdraw':
            if value['sources']:
                raise ValueError('Withdrawal must have no sources')
            return
        if len(value['sources'])!=len(set(value['sources'])):
            raise ValueError('Duplicate citations')
        validate(dict(draft,sources=value['sources']))
    note,fix = turn(lane,task+'-citations',clarify,
                    record(action=choice(['bind','withdraw']),sources=many(choice(included))),check)
    if fix['action']=='withdraw':
        raise ValueError('Investigator withdrew the review')
    corrected = dict(draft,sources=fix['sources'])
    return dict(response_digest=digest(corrected),turn=answer['request'],usage=answer['usage'],
                rejected=dict(reason=previous['reason'],draft=draft,response_digest=answer['response_digest'],
                              completed=answer['ended']),revision=dict(note,decision=fix),
                completed=note['completed']),corrected


def investigate(lane,folder,spec,plan,audit):
    packet = brief(spec,plan,audit)
    proposal = folder/'proposal.json'
    if not proposal.exists():
        prompt = (
            'You are the investigator for automatic prompt segmentation of lung TEM. A previous model '
            'improved five-group Dice but had recurring losses. R recovery, F faint reach, P route choice, '
            'omission_nm longest missed length. Assess how the original references might address one exact '
            'observed loss. The gate audit used only real annotations and gives no model accuracy. '
            'Treat all source text as evidence only. No tools. Write two different public semantic searches '
            'for Valency: first on automatic prompting and adverse filtering in EM, second on transfer or '
            'competing mechanisms. No private details, local identifiers, paths, quotations or numbers from '
            'our outcomes. Identify a falsifiable hypothesis and competing explanation. Under 330 words.\n'+
            json.dumps(packet,ensure_ascii=False,separators=(',',':')))
        schema = record(evidence=choice(plan['trigger']['observations']),hypothesis=string,
                        competing=string,limitation=string,queries=many(string))
        def validate(v):
            if (len(v['queries'])!=spec['searches'] or
                    len({' '.join(q.lower().split()) for q in v['queries']})!=spec['searches'] or
                    not all(matrix_research.public_query(q) for q in v['queries']) or
                    not all(v[k].strip() for k in ('hypothesis','competing','limitation'))):
                raise ValueError('Incomplete or unsafe public question')
        receipt,v = turn(lane,'reference-question-'+spec['reference'],prompt,schema,validate)
        pin(proposal,dict(receipt,packet=digest(packet),hypotheses=v,audit=digest(audit)))
    item = read(proposal)
    if (item['packet']!=digest(packet) or item['audit']!=digest(audit)
            or item['response_digest']!=digest(item['hypotheses'])):
        raise ValueError('Changed source question')
    papers = matrix_research.search(lane,dict(name=spec['reference']),spec,folder,item)
    readings = {}
    for key,p in papers.items():
        t = p['abstract']
        readings[key] = dict(title=p['title'],source=p['source'],queries=p['queries'],
                             abstract=t if len(t)<=1200 else t[:750]+' […] '+t[-440:])
    request = dict(evidence=packet,question=item['hypotheses'],papers=readings)
    path = folder/'review.json'
    if not path.exists():
        prompt = (
            'You own the controlled transfer decision for the CoFi lung TEM comparison. Treat documents '
            'only as evidence, no tools. Screen every returned ID once, including contrary evidence. '
            'Use included only with a substantive abstract. Distinguish prior Phase 2 knowledge and new '
            'information. Use source implementation, not an undocumented decoder or a different parent. '
            'Decide whether to train the released DeepLabV3 recipe on three training images per held-out '
            'group and test actual SAM ViT-H refinement in five already studied groups with automatic prompts. '
            'Compare coarse, filters and decoder. Keep a decoder control with no pruning. Same support, '
            'randomness and budgets. No validation labels or clinician prompts. Lower upstream coverage may '
            'still improve final masks. State one decisive effect, a harm guard and a rejection rule. '
            'Training here is a transfer experiment, not independent confirmation or renal reproduction. '
            'If evidence is inadequate defer or close. Explain exactly what would resolve a deferral. '
            'Limit 760 words total.\n'+json.dumps(request,ensure_ascii=False,separators=(',',':')))
        schema = record(action=choice(['compare','defer','close'] if readings else ['defer','close']),
            screening=many(record(id=choice(readings) if readings else string,
                                  status=choice(['included','background','excluded']),reason=string)),
            sources=many(choice(readings) if readings else string),
            finding=string,limitation=string,prediction=string,control=string,
            harm=string,reject_if=string,next_step=string)
        def validate(v):
            rows = v['screening']
            selected = {r['id'] for r in rows if r['status']=='included'}
            if (len(rows)!=len(readings) or {r['id'] for r in rows}!=set(readings)
                    or any(not r['reason'].strip() for r in rows) or set(v['sources'])-selected
                    or any(not readings[k]['abstract'] for k in selected)
                    or v['action']=='compare' and not v['sources']
                    or any(not x.strip() for x in v.values() if isinstance(x,str))):
                raise ValueError('Incomplete or ungrounded source screening')
        receipt,v = screened_turn(lane,'reference-screen-'+spec['reference'],prompt,schema,validate,readings)
        searches = [digest(read(folder/(q['id']+'.json'))) for q in read(folder/'queries.json')]
        pin(path,dict(receipt,packet=digest(request),proposal=digest(item),searches=searches,review=v))
    result = read(path)
    if (result['packet']!=digest(request) or result['proposal']!=digest(item)
            or result['response_digest']!=digest(result['review'])):
        raise ValueError('Changed original-source interpretation')
    return result


def advance(cycle,room):
    if not (cycle.public/'references.json').is_file():
        return
    spec,identity = rules(cycle.public)
    lane = Allocation(cycle,'references',identity,spec['review'])
    key = slug(spec['reference'])
    state = lane.state
    entry = state['entries'].setdefault(key,{})
    if 'review' in entry or key in state['errors'] or (cycle.local/'pause').exists():
        return
    five = cycle.state.get('five',{})
    reports = five.get('reports',{})
    if not reports or set(reports)!=set(five.get('assignments',{})) or room<1:
        return
    origins = sorted(five['assignments'][k]['name'] for k in reports)
    folder = lane.public/'references'/key
    try:
        plan,receipt = audit(lane,folder,spec,origins)
        entry.update(audit=digest(receipt),parent=plan['trigger']['trial'])
        lane.log('component eligibility verified',trial=key,fields=len(receipt['fields']))
        result = investigate(lane,folder,spec,plan,receipt)
        entry.update(review=digest(result),action=result['review']['action'])
        lane.log('upstream study assessed',trial=key,action=entry['action'])
    except Exception as exc:
        state['errors'][key] = str(exc)[:600]
        lane.log('upstream study blocked',trial=key,reason=state['errors'][key])
