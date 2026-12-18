"""Separate feasibility findings from localization and segmentation outcomes."""
from nomad_harness.cycle_records import checked_result
from nomad_harness.trial_control import PUBLIC, digest, read, source

from . import dispersion, prerequisite_cycle as controller, prerequisites as design


def describe(d,s,prior):
    if d['primary']=='dispersion':
        groups = prior['allocation_summary']
        changes = [r['weighted_mean_logit']['spatial']-r['weighted_mean_logit']['parent']
                   for r in groups.values()]
        return [f"Mean training logits changed by {min(changes):.3f} to {max(changes):.3f} across the folds.",
                f"The proposed weights must stay within intervals of width {s['logit_width']} logit.",
                f"Concentration must fall by at least {s['minimum_reduction']:.0%} against the randomized median in every fold."]
    return ['The strongest frozen average beat the registered split on both grids.',
            'The omission metric includes chain ends and fully missed chains.',
            'Verify two recovered neighbours around each internal span on both grids, including '+s['target']+'.']


def summary(d,r,prior):
    if d['primary']=='dispersion':
        if r!=dispersion.summarize(r['records'],prior,d['settings']):
            raise ValueError('Unverified concentration bound')
        columns = ['Held group','Original','Lower bound','Upper bound','Max reduction','Ruled out']
        rows = [[g,f"{z['observed']:.5f}",f"{z['lower']:.5f}",f"{z['upper']:.5f}",
                f"{z['best_possible_reduction']:.2%}" if z['best_possible_reduction'] is not None else '—',
                'Yes' if z['ruled_out'] else 'No'] for g,z in r['folds'].items()]
        ok = not r['ruled_out']
        verdict = ('A numerical assignment check is still needed.' if ok else
                   'The required reduction is impossible in '+', '.join(r['ruled_out'])+'.')
        note = 'These are conservative bounds on training weights. No segmentation changed.'
    else:
        from . import gap_inventory
        previous = read(PUBLIC/d['source_trial']/'registration.json')
        summary = gap_inventory.summarize(gap_inventory.routing(previous,prior),r['coverage'],d['settings']['target'])
        if any(r[k]!=v for k,v in summary.items()):
            raise ValueError('The released head paths or weight assignments changed')
        columns = ['Held group','Partition',*d['settings']['grids']]
        rows = [[g,role.capitalize(),*[str(v[k]) for k in d['settings']['grids']]]
                for g,roles in r['distinct_bounded_spans'].items() for role,v in roles.items()]
        ok = r['confirmed']
        verdict = ('Internal omissions were verified in both partitions on both grids.' if ok else
                   'Some partitions lack the required internal omissions.')
        note = ('Distinct bounded spans along marked chains. Training fields recur in different folds. '
                'The counts establish eligibility only. They do not identify anatomical interruptions.')
    return ok,verdict,note,columns,rows


def attach(root,program,topics,by_area,append):
    if program['plan']['policy'].get('kind')!=design.KIND:
        return False
    path = root/'registration.json'
    if not path.is_file():
        return True
    plan,spec,_,review,decision,previous = design.proposal(root)
    d = design.design(root)
    name,prior = d['proposal'],d['source_trial']
    folder = PUBLIC/name
    reg = read(folder/'registration.json')
    receipt = read(path)
    if (reg['design']!=d or read(folder/'design.json')!=d or receipt['registration']!=digest(reg)
            or receipt['name']!=name or name in topics or reg['protocol']!=source(folder/'protocol.md')
            or receipt['source_decision']!=digest(decision) or receipt['review']!=digest(review)):
        raise ValueError('Different prerequisite measurement or parent review')
    rows = program['prerequisite'] = dict(registration=receipt)
    criteria = describe(d,d['settings'],previous['results'])
    q = review['review']
    t = topics[name] = dict(id=name,area=d['area'],title=plan['purpose'],method=spec['method'],
                  status='Registered',trial=name,prior=prior,related=[prior],effects=[],proposals=[],
                  cycle=root.name,evidence_map=spec['evidence'],criterion=criteria,
                  registration=dict(identity=digest(reg),design=d),decision=' '.join(criteria),
                  prediction=q['prerequisites'],control=q['control'],next='Verify against the released inputs.')
    by_area[d['area']]['threads'].append(t)
    topics[prior]['related'].append(name)
    tags = [name,prior]
    append(receipt['completed'],'Registration',t['title'],tags,[name],criteria,name+'-registration',path)
    release = checked_result(name,digest(reg))
    if not release:
        return True
    r = release['results']
    ok,verdict,note,columns,values = summary(d,r,previous['results'])
    t.update(outcome=release,status='Measured' if ok else 'Withheld',decision=verdict,
             next='Reassess the proposed study on the available evidence.',
             observations=dict(run=name,source='experiments/'+name+'/results.json',
                               columns=columns,rows=values,note=note))
    cost = release['cost']
    lines = [verdict,note,' · '.join(columns),*[' · '.join(row) for row in values],
             f"{cost['attempts']} job attempts and {cost['cpu_seconds']:.2f} CPU seconds. No new fits."]
    append(release['completed'],'Measured result',spec['method'],tags,[name],lines,name+'-result',folder/'results.json')
    assessment = root/'assessment.json'
    if assessment.is_file():
        item = rows['assessment'] = controller.verified(root,d,release)
        v = item['assessment']
        t['next'] = v['action'].capitalize()+' · '+v['next']
        topics[prior]['next'] = verdict+' '+t['next']
        topics[prior]['prerequisite'] = dict(trial=name,verdict=verdict,assessment=v)
        append(item['completed'],'Reassessment',spec['method']+' · '+v['action'],tags,[name],
               [v[k] for k in ('finding','counterexample','limitation','next')],name+'-assessment',assessment)
    return True
