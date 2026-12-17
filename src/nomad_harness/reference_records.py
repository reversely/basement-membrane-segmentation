"""Auditable source-specific study records, including observations that are not predictions."""
from . import reference_cycle
from .trial_control import PUBLIC, digest, read, slug


def attach(root,program,topics,by_area,append):
    program['references'] = []
    if not (root/'references.json').exists():
        return
    spec,identity = reference_cycle.rules(root)
    key,area = spec['reference'],spec['area']
    folder = root/'references'/slug(key)
    registration = folder/'registration.json'
    if not registration.is_file():
        return
    plan = read(registration)
    origin = plan['trigger']
    if (plan['policy']!=identity or plan['reference']!=read(reference_cycle.STUDY/'reference.json')
            or plan['filters']!=spec['filters'] or origin!=reference_cycle.trigger(root,spec,plan['origins'])):
        raise ValueError('Original-source trigger changed')
    history = dict(plan=plan)
    program['references'].append(history)
    primary = origin['trial']
    tags = [key,'cofi-coarse','cofi-prompts','cofi-decoder']
    controls = [
        ('What does CoFi remove before prompting?','Native component gates',
         'A single pixel extent rule removes different fractions of marked course at different pitches.',
         'Count every connected component, then apply the upstream area test and extent test in order.',
         'Measure stage losses separately from prediction quality.'),
        ('Can three examples teach a dense coarse mask?','DeepLabV3 with a ResNet-50 backbone',
         'A dense readout on three training images can recognize enough membrane to supply positive prompts.',
         'Keep validation groups out of support. Record raw probabilities and thresholded masks before refinement.',
         'Measure the raw mask before attributing a change to filtering or decoding.'),
        ('Where do the positive and negative points land?','Farthest-first point selection',
         'Pruning can exclude real course from the positive pool and introduce negative prompts there.',
         'Use the same source map, samples and point budgets. Compare unscreened and screened prompt pools.',
         'Measure foreground coverage and negative points on marked tissue after every prediction is sealed.'),
        ('Does the prompted decoder improve the coarse mask?','Original SAM ViT-H',
         'Refinement improves held-out lung Dice beyond the coarse mask and unfiltered prompts.',
         'Use identical images, support, source probabilities and decoder. Retain the no-pruning control.',
         'Check whether the score improves at the expense of longer missing stretches.')]
    for name,(title,method,prediction,control,step) in zip(tags,controls,strict=True):
        if name in topics:
            raise ValueError('Duplicate original-method thread')
        t = dict(id=name,area=area,title=title,method=method,status='Review',
                 related=[primary,*[i for i in tags if i!=name]],prior=primary,
                 prediction=prediction,control=control,decision='The repository specifies the method. '
                 'Its lung prediction quality is unmeasured.',next=step,effects=[],proposals=[])
        by_area[area]['threads'].append(t)
        topics[name] = t
    topics[primary]['related'].append(key)
    start = (f"{origin['arm']} reached {origin['dice']:.2%} on the five studied regions. "
             'It had the highest Dice among individual changes that cleared all controls and still had '
             'a repeated loss in course coverage, placement or route choice.')
    append(plan['registered'],'Source review','CoFi · separate recognition, selection and decoding',
           [primary,*tags],[primary],[start,
            'Phase 2 already covered CoFi and GBMSeg. The earlier three-field check concerned annotations only. '
            'The source restores probabilities to native dimensions before requiring at least 1,000 pixels, '
            'then either width or height of at least 275 pixels.',
            'The published code loads original SAM ViT-H. The README describes SAM 2. A 74.54% renal result '
            'is a different population and cannot supply an estimate for lung tissue.'],
           root.name+'-reference-'+key,registration)
    path = folder/'audit.json'
    if not path.is_file():
        return
    audit = history['audit'] = read(path)
    fields = audit['fields']
    if digest(plan)!=audit['registration'] or digest(fields)!=audit['result']:
        raise ValueError('Unbound component audit')
    reference_cycle.validate_drawings(fields,plan['filters'])
    rows = [[field,f"{r['pitch_nm']:.2f}",f"{r['extent_um']:.2f}",r['before'],r['after_area'],
             r['after_extent'],r['lost_area'],r['lost_extent'],f"{r['fraction_removed']:.2%}"]
            for field,r in fields.items()]
    affected = [f for f,r in fields.items() if r['fraction_removed']>0]
    groups = sorted({fields[f]['region'] for f in affected})
    losses = (f"The two gates removed marked pixels in {len(affected)} of {len(fields)} fields. "
              +('Affected regions include '+', '.join(groups)+'. '
                 +', '.join(f"{f} lost {fields[f]['fraction_removed']:.2%}" for f in affected)+'.' if affected else ''))
    note = ('Native drawing components. Area and extent losses count pixels at each step. '
            'No prediction was made and no drawing supplied model prompts.')
    topics[key].update(status='Measured',decision=losses,observations=dict(run=plan['study'],
        source=path.relative_to(PUBLIC.parent).as_posix(),columns=['Field','nm/px','275 px in µm','Before',
        'After area','After extent','Area loss','Extent loss','Removed'],rows=rows,note=note))
    append(audit['completed'],'Diagnostic','CoFi · eligibility of marked tissue before point selection',
           [key,'cofi-prompts'],[],[losses,note,*[f"{r[0]} · {r[3]} components → {r[4]} → {r[5]}. "
           f"{r[6]:,} marked pixels lost at area, {r[7]:,} at extent. Combined removal {r[8]}." for r in rows]],
           root.name+'-gate-'+key,path)
    path = folder/'proposal.json'
    if not path.is_file():
        return
    proposal = history['proposal'] = read(path)
    question = proposal['hypotheses']
    if (proposal['audit']!=digest(audit) or proposal['response_digest']!=digest(question)
            or proposal['packet']!=digest(reference_cycle.brief(spec,plan,audit))):
        raise ValueError('Changed CoFi question')
    metric = question['evidence'].split('/')[-1]
    outcome = dict(omission_nm='longest missed stretch',F='faint-site reach',P='route choice',R='recovery')[metric]
    append(proposal['completed'],'Follow-up question','CoFi · investigate '+outcome,[primary,*tags],[primary],
           [question['hypothesis'],question['competing'],question['limitation'],*question['queries']],
           root.name+'-question-'+key,path)
    path = folder/'review.json'
    if not path.is_file():
        return
    review = history['review'] = read(path)
    findings = review['review']
    if 'revision' in review:
        old,revision = review['rejected'],review['revision']
        corrected = revision['decision']
        if (old['response_digest']!=digest(old['draft']) or revision['response_digest']!=digest(corrected)
                or corrected['action']!='bind' or dict(old['draft'],sources=corrected['sources'])!=findings):
            raise ValueError('Source revision altered the reviewed experiment')
        append(old['completed'],'Review returned','CoFi · evidence types mixed in the source list',tags,[],
               ['The investigator included local observations and the repository URL in a list '
                'reserved for screened paper IDs. This response had no authority to start training.',old['reason']],
               root.name+'-rejected-'+key,path)
    sources = history['searches'] = [read(folder/(slug(q['id'])+'.json')) for q in read(folder/'queries.json')]
    ids = {p['id'] for r in sources for p in r['papers']}
    included = {s['id'] for s in findings['screening'] if s['status']=='included'}
    if (review['proposal']!=digest(proposal) or review['response_digest']!=digest(findings)
            or review['searches']!=[digest(r) for r in sources]
            or any(s['plan']!=digest(proposal) or s['server']!='valency' for s in sources)
            or [r['query']['arguments']['query'] for r in sources]!=question['queries']
            or ids!={r['id'] for r in findings['screening']} or len(ids)!=len(findings['screening'])
            or set(findings['sources'])-included):
        raise ValueError('Unbound original-source screening')
    for name in tags:
        topics[name]['next'] = findings['next_step']
    title = {'compare':'compare three prompt policies','close':'close this comparison',
             'defer':'identify the missing evidence'}[findings['action']]
    append(review['completed'],'Literature review','CoFi · '+title,tags,[],
           [findings[k] for k in ('finding','limitation','prediction','control','harm','reject_if','next_step')],
           root.name+'-screen-'+key,path)
