"""Prepare a minimal development-only investigator packet and verify proposed decisions."""
import json
import math
import re

from .data import MARKED
from .investigator import choice, many, record, string
from .trial_control import AREAS, PUBLIC, digest, read, slug, source


def outcome(name):
    folder = PUBLIC/slug(name)
    plan = read(folder/'registration.json')
    if (plan['design']!=read(folder/'design.json') or source(folder/'protocol.md')!=plan['protocol']
            or plan['design']['proposal']!=name):
        raise ValueError('Proposal changed for '+name)
    result = read(folder/'results.json')
    if result['registration']!=digest(plan) or result['result_digest']!=digest(result['results']):
        raise ValueError('Unbound score release for '+name)
    design,results = plan['design'],result['results']
    search = design['search']
    allowed = {f for f,v in MARKED.items() if v['group']!=search}
    if set(results['fields'])!=allowed or set(plan['inputs'])!={MARKED[f]['group'] for f in allowed}:
        raise ValueError('Incomplete or unapproved development cohort')
    for group,row in plan['inputs'].items():
        valid = {f for f in allowed if MARKED[f]['group']==group}
        if (set(row['receipt']['fields'])!=valid or set(row['receipt']['train_fields'])!=allowed-valid
                or set(results['fits'][group])!=set(design['arms'])):
            raise ValueError('Training and scoring scopes disagree')
        for fit in results['fits'][group].values():
            if (fit['coordinate_digest']!=row['receipt']['coordinate_digest']
                    or set(fit['train_fields'])!=allowed-valid or set(fit['validation_fields'])!=valid):
                raise ValueError('Unexpected training or validation draw')
    return plan,result


def reading(plan):
    directory = AREAS/slug(plan['design']['area'])
    review = plan['review']
    retained = {}
    idea = None
    for item in [directory/'findings.json',*sorted(directory.glob('rounds/*/findings.json'))]:
        if not item.is_file():
            continue
        v = read(item)
        for p in v['papers']:
            if digest(p)==review['papers'].get(p['id']):
                retained[p['id']] = {k:p[k] for k in ('method','finding','limits')}
        for p in v['proposals']:
            if digest(p)==review['proposal']:
                idea = {k:p[k] for k in ('title','prediction','control','reject','measure')}
    if not idea or set(retained)!=set(review['papers']):
        raise ValueError('The registered readings are unavailable')
    return idea,retained


def packet(name,history,options):
    plan,recorded = outcome(name)
    design,r = plan['design'],recorded['results']
    idea,retained = reading(plan)
    group_names = {k:'region'+str(i+1) for i,k in enumerate(sorted(plan['inputs']))}
    field_names = {f:group_names[MARKED[f]['group']]+'.image'+str(i+1)
                   for i,f in enumerate(sorted(r['fields']))}
    scores = {}
    # Stable keys point to exact unrounded values in the released record.
    pointers = {}
    def add(key,path):
        raw = recorded
        for part in path:
            raw = raw[part]
        if raw is None:
            return
        if not isinstance(raw,(float,int)) or not math.isfinite(raw):
            raise ValueError('Invalid score for '+key)
        scores[key] = round(raw,7)
        pointers[key] = dict(path='/'+('/'.join(path)),value=raw)
    for k,c in r['comparisons'].items():
        prefix = ['results','comparisons',k]
        for arm in ('parent','candidate'):
            add('vs.'+k+'.'+arm+'.dice',prefix+['estimate',arm,'dice'])
        add('vs.'+k+'.relative',prefix+['estimate','relative'])
        for metric in c['metrics']:
            add('vs.'+k+'.delta.'+metric,prefix+['metrics',metric])
        for group in group_names:
            for m in ('dice','recall','precision','F','P','Q10'):
                add('vs.'+k+'.'+group_names[group]+'.'+m,prefix+['regions',group,m])
        if 'omission_mean_nm' in r:
            add('vs.'+k+'.missed_nm',['results','omission_mean_nm',k])
            for g,alias in group_names.items():
                add('vs.'+k+'.'+alias+'.missed_nm',['results','omission_regions_nm',k,g])
    for arm in r.get('interactions',{}):
        add('interaction.'+arm,['results','interactions',arm])
    for f,alias in field_names.items():
        for arm in ('parent',r['control'],r['candidate']):
            prefix = ['results','fields',f,'metrics',arm,'whole']
            for key in ('dice','precision','recall'):
                add(alias+'.'+arm+'.'+key,prefix+[key])
            if 'omission_mean_nm' in r:
                add(alias+'.'+arm+'.missed_nm',['results','fields',f,'extra',arm])
    packet = dict(thread=name,comparison=idea,candidate=r['candidate'],control=r['control'],
                  parent=design['parent'],draw=design['seed_offset'],mask_gain=r['mask_gain'],
                  additional_endpoint_gain=r['mechanism_gain'],prediction_met=r['prediction_met'],
                  decision_options=options,prior_decisions=history,reviewed_abstracts=retained,scores=scores)
    # Strip project-specific region identifiers that occur incidentally in review prose.
    packet = json.loads(re.sub(r'\bT\d{2}\b','a region',json.dumps(packet)))
    return packet,pointers


def decision_schema(packet):
    opts = packet['decision_options']
    return record(action=choice(opts),rationale=string,alternative=string,
                  evidence=many(string),sources=many(string),next_experiment=string,
                  prediction=string,matched_control=string,reject_if=string,query=string)


def request(packet):
    return (
      'You are the scientific investigator of one lung TEM basement membrane segmentation experiment. '
      'The experiment is complete. You own the next decision. Read the scores, identify the broadest '
      'useful change or failure, compare the closest rival explanation and select a justified action. '
      'Never assume all unmarked tissue is negative. No diagnostic or external performance claims. '
      'Only these development data are allowed. Do not access files, execute commands, call tools or delegate. '
      'These scores average fields within regions then weight regions equally. Deltas are candidate minus '
      'the named comparator as fractions, multiply by 100 for percentage points. Row values by image are '
      'absolute. F is faint reach, P route preference, R recovery, Q10 review hits, higher is better. '
      'Shorter missed_nm and lower Err are better. Draws use new training pixels from the same images. '
      'Study an intervention only if its effect is distinct from changes already tested. A control can '
      'explain away an apparent benefit. Address field reversals and costs. Cite 4 to 8 exact keys from '
      'scores in evidence including both overall Dice deltas and at least one field. Cite relevant IDs '
      'from reviewed_abstracts in sources. Describe a specific falsifiable next experiment, control and stop '
      'rule, or explain what new evidence would reopen a closed thread. Use query only for research, '
      'a single public semantic literature query with no project identifiers, private data or scores. '
      'Otherwise use an empty string. Keep the entire answer under 650 words. Return the required JSON.\n'
      +json.dumps(packet,ensure_ascii=False,separators=(',',':')))


def validate(packet,pointers,decision):
    if set(decision)!=set(decision_schema(packet)['required']):
        raise ValueError('Decision is missing required fields')
    action = decision['action']
    if action not in packet['decision_options']:
        raise ValueError('Unauthorized action')
    for k in ('rationale','alternative','next_experiment','prediction','matched_control','reject_if'):
        if not isinstance(decision[k],str) or not 10<=len(decision[k].strip())<=2000:
            raise ValueError('Missing investigator argument for '+k)
    citations = decision['evidence']
    if not isinstance(citations,list):
        raise ValueError('Missing numeric evidence')
    keys = []
    for citation in citations:
        if not isinstance(citation,str):
            raise ValueError('Expected a named observation')
        key,separator,value = citation.partition('=')
        key = key.strip()
        if key not in packet['scores'] or (separator and float(value)!=packet['scores'][key]):
            raise ValueError('Unknown or inaccurate score citation '+key)
        keys.append(key)
    mandatory = {'vs.'+k+'.delta.dice' for k in ('parent',packet['control'])}
    if (not isinstance(keys,list) or len(set(keys))!=len(keys) or not 4<=len(keys)<=8
            or not mandatory.issubset(keys) or set(keys)-pointers.keys()
            or not any('.image' in k for k in keys)):
        raise ValueError('Both paired Dice deltas and at least one observed image are required')
    sources = decision['sources']
    if (not isinstance(sources,list) or not sources or set(sources)-packet['reviewed_abstracts'].keys()):
        raise ValueError('Cite only the screened sources for this experiment')
    query = decision['query']
    if action=='research':
        if (not 24<=len(query)<=360 or re.search(r'(?i)T\d{2}|https?:|[\\/]|%|@|[{}]|[\r\n]|inner\d|region\d|image\d',query)):
            raise ValueError('Literature queries must concern public methods only')
    elif query:
        raise ValueError('Unexpected literature request')
    return {k:pointers[k] for k in keys}
