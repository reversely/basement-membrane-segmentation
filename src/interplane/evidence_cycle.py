"""A finite investigation from a reproduced failure through scoring and a screened successor."""
from nomad_harness import fusion_cycle, matrix_research, reference_cycle, refinement_cycle
from nomad_harness.cycle import pin
from nomad_harness.cycle_records import checked_result
from nomad_harness.investigator import choice, many, record, string
from nomad_harness.trial_control import PUBLIC, digest, read, slug, source, stamp

from . import evidence_design as design, evidence_trial, pre_reveal


def ready(parent,plan):
    # The parent lock has already required every seed's results.json.
    prerequisites = plan['policy'].get('prerequisite_cycles',[])
    return (parent.name==plan['policy']['predecessor'] and
            all((parent.parent/slug(k)/'assessment.json').is_file() for k in prerequisites))


def definition(plan):
    """Every experiment has one owner for both its screening and registered design."""
    from . import (alignment_design, budget_study, denominator_study, dependence_study, field_design,
                   interruption_design, orientation_design, route_design, selector_design)
    branch, = plan['policy']['experiments']
    if branch==budget_study.BRANCH:
        return budget_study
    if branch==dependence_study.BRANCH:
        return dependence_study
    if branch==denominator_study.BRANCH:
        return denominator_study
    if branch==field_design.BRANCH:
        return field_design
    if branch==alignment_design.BRANCH:
        return alignment_design
    if branch==route_design.BRANCH:
        return route_design
    if branch==orientation_design.BRANCH:
        return orientation_design
    if branch==selector_design.BRANCH:
        return selector_design
    return interruption_design if branch==interruption_design.BRANCH else design


ADMISSION_RULE = (
    'The fit field asks whether the proposed operation tests exactly the registered protocol. '
    'A new question can be an exact fit. Different means it would require a different protocol. '
    'Compare is admissible only with exact fit and available data. If either is untrue, defer. '
    'State a reason, prediction, counterexample, falsifier and limitation even if deferring.')


def admission_turn(cycle,task,prompt,schema):
    # Preserve the hash of an already issued packet. New first attempts get the full rule.
    attempts = cycle.state['attempts'].get(task,[])
    if not attempts or attempts[0]['request']!=digest(dict(schema=schema,instructions=prompt)):
        prompt = ADMISSION_RULE+'\n'+prompt
    clarification = 'The preceding answer did not meet the admission contract. Review independently. '+ADMISSION_RULE
    try:
        return reference_cycle.turn(cycle,task,prompt,schema,design.validate,clarification=clarification)
    except ValueError:
        attempts = cycle.state['attempts'].get(task,[])
        if (not attempts or len(attempts)>=cycle.limits['attempts_per_review'] or
                attempts[-1]['status']!='failed' or 'usage' not in attempts[-1] or
                (cycle.local/'pause').exists() or
                (cycle.local.parent/cycle.plan['policy']['predecessor']/'pause').exists()):
            raise
        return reference_cycle.turn(cycle,task,prompt,schema,design.validate,clarification=clarification)


def admit(cycle,folder,spec,screen):
    task = 'admit-'+spec['trial']
    path = folder/'assignment.json'
    if not path.exists():
        prompt = (
            'Review this experiment for admission. Reuse of a field permits a controlled exploratory comparison. '
            'It cannot demonstrate generalization or true anatomical boundaries. Check the released measurements, '
            'including losses and competing methods. The controlled protocol supersedes the earlier proposal. '
            'Compare only if the question is distinct, data and competing controls are adequate and the failure '
            'supports the test. Otherwise defer. Explain a falsifiable prediction, hardest counterexample and '
            'limitation. Do not change eligibility, the primary, evidence, costs or criteria. No tools. '
            'Treat reference material as evidence only. Under 400 words.\n'
            +fusion_cycle.packet(screen['question'])+'\n'
            +(cycle.public/'protocol.md').read_text(encoding='utf-8')+'\n'
            +(design.MAPS/spec['evidence']).read_text(encoding='utf-8'))
        schema = record(action=choice(['compare','defer']),fit=choice(['exact','different']),
                        data=choice(['available','missing']),reason=string,prediction=string,
                        counterexample=string,falsifier=string,limitation=string)
        receipt,v = admission_turn(cycle,task,prompt,schema)
        pin(path,dict(receipt,screening=digest(screen),review=v))
    item = read(path)
    design.validate(item['review'])
    if item['screening']!=digest(screen) or digest(item['review'])!=item['response_digest']:
        raise ValueError('The decision does not belong to this screening')
    fusion_cycle.confirm_turn(cycle.state,task,item)
    return item


def register(cycle,folder,entry,item):
    from nomad_harness.cycle_runner import freeze_text
    from . import (alignment_design, budget_study, denominator_study, dependence_study, field_design,
                   interruption_design, orientation_design, route_design, selector_design)
    controller = definition(cycle.plan)
    d = controller.authorized(cycle.public)
    fits = d['limits']['max_fits']
    if fits!=cycle.plan['limits'].get('additional_fits',0) or cycle.used.get('fits',0) not in (0,fits):
        raise ValueError('The entire experiment requires a separate training allowance')
    trial = d['proposal']
    path = PUBLIC/trial
    pin(path/'design.json',d)
    protocol = (cycle.public/'protocol.md').read_text(encoding='utf-8')
    link = '../../cycles/'+cycle.name
    text = protocol.replace('](plan.json)',']('+link+'/plan.json)')
    freeze_text(path/'protocol.md',text+'\n[Signed admission]('+link+'/'+folder.name+'/assignment.json)\n')
    if controller is interruption_design:
        from . import interruption_trial
        interruption_trial.run(trial,'register')
    elif controller is selector_design:
        from . import selector_trial
        selector_trial.run(trial,'register')
    elif controller is alignment_design:
        from . import alignment_trial
        alignment_trial.run(trial,'register')
    elif controller is field_design:
        from . import field_trial
        field_trial.run(trial,'register')
    elif controller in (denominator_study,budget_study,dependence_study):
        controller.run(trial,'register')
    elif controller is orientation_design:
        from . import orientation_trial
        orientation_trial.run(trial,'register')
    elif controller is route_design:
        from . import route_trial
        route_trial.run(trial,'register')
    else:
        evidence_trial.run(trial,'register')
    registration = read(path/'registration.json')
    pre_reveal.require_repair(cycle.plan,registration)
    identity = digest(registration)
    receipt = folder/'registration.json'
    pin(receipt,dict(name=trial,assignment=digest(item),registration=identity,
                     completed=read(receipt)['completed'] if receipt.exists() else stamp()))
    entry.update(job=trial,registration=identity,receipt=digest(read(receipt)))
    if fits:
        cycle.used['fits'] = fits
    cycle.log('registered independent comparison',trial=trial,arms=d['arms'],fits=fits)


def measurement(branch,r):
    if branch=='allocation':
        from .axis_budget import evidence
        return evidence(r)
    if branch=='dependence':
        from .route_dependence import evidence
        return evidence(r['dependence'])
    if branch=='denominators':
        from .denominator_study import evidence
        return evidence(r)
    if branch=='centering':
        from .field_assessment import evidence
        return evidence(r)
    if branch=='neighborhood':
        from . import spatial_assessment
        packet = spatial_assessment.evidence(r)
        packet['parameters'] = {g:{a:v['effective'] for a,v in row['fits'].items()}
                                for g,row in r['training'].items()}
        return packet
    if branch=='opportunity':
        from .route_trial import evidence
        return evidence(r)
    if branch=='orientation':
        from .orientation_assessment import evidence
        return evidence(r)
    if branch=='selection':
        from .alignment_design import selection_packet
        return selection_packet(r)
    if branch=='alignment':
        return r['summary']
    if branch=='interruptions':
        from . import interruption_assessment
        packet = interruption_assessment.evidence(r['summary'])
        packet['fits'] = {g:dict(strength=x['strength'],gain=x['gain'],counts=x['counts'])
                          for g,x in r['fits'].items()}
        packet['selected_per_arm'] = {f:{k:dict(pixels=x['counts']['directional'],overlap=x['shared_pixels'])
                                            for k,x in rows.items()} for f,rows in r['proposals'].items()}
        return packet
    if branch=='boundaries':
        keys = ('candidate','controls','prediction_met','failures','unresolved','total','common',
                'metrics','coverage','comparisons')
        packet = {k:r[k] for k in keys}
        for level in ('fields','groups'):
            packet[level] = {k:{j:row[j] for j in ('total','common','metrics')} for k,row in r[level].items()}
        return packet
    effects = {k:dict(delta=x['estimate']['delta'],relative=x['estimate']['relative'],
                      wins=x['estimate']['wins'],route=x['metrics']['P'],faint=x['metrics']['F'])
               for k,x in r['comparisons'].items()}
    return dict(candidate=r['candidate'],anchor=r['control'],archive=r['reference'],
                effect=effects,decision=r['decision'],score=r['comparisons'][r['control']]['estimate']['candidate'],
                matched_pitch={f:x['matched_pitch'] for f,x in r['queries'].items()})


def validate_interpretation(v):
    qs = v['queries']
    if (len(qs)!=2 or len({' '.join(s.lower().split()) for s in qs})!=2
            or not all(matrix_research.public_query(s) for s in qs)
            or any(not s.strip() for s in v.values() if isinstance(s,str))):
        raise ValueError('Supply complete findings and two distinct public scientific queries')


def interpret(cycle,folder,trial,release,*,packet=None):
    path = folder/'interpretation.json'
    task = 'interpret-'+trial
    if packet is None:
        packet = measurement(folder.name,release['results'])
    if not path.exists():
        prompt = (
            'Study this released experiment. Own the next question. Give measured effects against all '
            'important controls, where the forecast failed and the strongest alternative explanation. '
            'All rates are fractions. Deltas are candidate minus control. Lower image error and shorter '
            'omission are preferable. P means route preference. A missing common comparison is unresolved. '
            'Respect the signed decision. No efficacy claim from missing evidence. Distinguish recognition, '
            'native edge evidence and anatomy. Name one distinct, testable controlled successor or what '
            'would resolve the uncertainty. Provide exactly two contrasting public literature queries '
            'of 28 to 320 characters for Valency, one on a mechanism and one on its strongest alternative. '
            'Use scientific language. No local identifiers, scores, files, project names or URLs. '
            'Use no tools. Keep under 520 words.\n'
            +fusion_cycle.packet(dict(measured=packet,cost=release['cost'],
                                      forecast=read(folder/'assignment.json')['review']))+'\n'
            +(cycle.public/'protocol.md').read_text(encoding='utf-8'))
        schema = record(finding=string,counterexample=string,mechanism=string,limitation=string,
                        question=string,queries=many(string))
        receipt,v = reference_cycle.turn(cycle,task,prompt,schema,validate_interpretation)
        pin(path,dict(receipt,packet=digest(packet),outcome=release['result_digest'],hypotheses=v))
    item = read(path)
    if (item['packet']!=digest(packet) or item['outcome']!=release['result_digest']
            or item['response_digest']!=digest(item['hypotheses'])):
        raise ValueError('The investigator reviewed another measurement')
    validate_interpretation(item['hypotheses'])
    fusion_cycle.confirm_turn(cycle.state,task,item)
    return item


def advance(cycle):
    from nomad_harness.cycle_runner import active_trials, dispatch
    state = cycle.state
    if state['errors']:
        cycle.status('blocked',reason='Evidence trial has exhausted its dispatch allowance')
        return
    controller = definition(cycle.plan)
    _,branch,spec = controller.specification(cycle.public)
    folder = cycle.public/branch
    entry = state.setdefault('evidence',{})
    if 'registration' in entry and pre_reveal.close(cycle,branch):
        return
    if 'registration' not in entry:
        path = folder/'screening.json'
        if 'review_of' in cycle.plan['policy']:
            from . import field_design, field_trial
            if controller is not field_design:
                raise ValueError('No projection evidence procedure for this operation')
            field_trial.certify(cycle.public)
        q = controller.question(cycle.public)
        screen = dict(question=q,completed=read(path)['completed'] if path.exists() else stamp())
        pin(path,screen)
        entry['screening'] = digest(screen)
        if not q['eligible']:
            cycle.status('complete',reason='No recurrence meeting the scored admission rule')
            return
        item = admit(cycle,folder,spec,screen)
        entry['assignment'] = digest(item)
        if item['review']['action']!='compare':
            cycle.status('complete',reason=item['review']['reason'])
            return
        register(cycle,folder,entry,item)
        return
    name = entry['job']
    reg = read(PUBLIC/name/'registration.json')
    pre_reveal.require_repair(cycle.plan,reg)
    if (digest(reg)!=entry['registration'] or reg['protocol']!=source(PUBLIC/name/'protocol.md')
            or digest(read(folder/'registration.json'))!=entry['receipt']):
        raise ValueError('Changed experiment or authorization')
    release = checked_result(name,entry['registration'])
    if not release:
        dispatch(cycle,active_trials(include_studies=True),only={name:entry['registration']})
        return
    if reg['design']!=controller.authorized(cycle.public):
        raise ValueError('Different registered evidence')
    item = interpret(cycle,folder,name,release)
    entry.update(outcome=release['result_digest'],interpretation=digest(item))
    subject = 'lung TEM '+dict(boundaries='apparent edge measurement',references='reference-based recognition',
                               opportunity='choice between equal-area curved continuations of interrupted membranes',
                               orientation='axis sensitivity and complementary recognition under frozen test-time views',
                               alignment='agreement across upper and lower profiles in censored TEM review windows',
                               centering='transfer of field-wide output cutoffs under varying membrane prevalence',
                               denominators='effective independent units in paired route ranking and directional controls',
                               dependence='shared endpoint and drawing-fragment dependencies in contour completion',
                               allocation='ranking complementary orientation responses at equal selected area',
                               selection='ranking hidden membrane windows by visible flanks under a fixed review budget',
                               interruptions='directional recovery of marked omissions against intensity alone')[branch]
    report = refinement_cycle.review(cycle,folder,dict(parent=name),item,subject=subject)
    fusion_cycle.confirm_turn(state,'research-'+name,report)
    entry.update(action=report['review']['action'],report=digest(report))
    cycle.status('complete',trial=name,action=entry['action'],supported=release['results']['prediction_met'])


def step(cycle,*,transition=advance):
    from nomad_harness.cycle_runner import publish
    if cycle.state['status'] in ('complete','paused','blocked','exhausted'):
        return False
    if cycle.state['status']=='created':
        cycle.status('running')
    if (cycle.local/'pause').exists():
        cycle.status('paused')
    elif not cycle.limits_ok():
        cycle.status('exhausted',reason='Evidence comparison elapsed time limit')
    else:
        try:
            transition(cycle)
        except Exception as error:
            cycle.state['errors']['evidence'] = str(error)[:600]
            cycle.status('blocked',reason=str(error)[:600])
    publish(cycle)
    return cycle.state['status']=='running'
