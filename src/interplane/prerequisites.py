"""Check a literature proposal's prerequisites, without fitting or revising a mask."""
from pathlib import Path

from nomad_harness import trial_control
from nomad_harness.cycle_records import PROGRAMS, checked_result
from nomad_harness.trial_control import PUBLIC, Trial, digest, read, slug, source

from . import successor, verified_panel

KIND = 'proposal-prerequisites'
OPERATOR = 'prerequisite-check'


def proposal(root):
    plan = read(root/'plan.json')
    spec = plan['policy']['check']
    name, = plan['seeds']
    previous = read(PUBLIC/slug(name)/'registration.json')
    design = previous['design']
    if (root.name!=plan['id'] or plan['policy']['kind']!=KIND
            or design['operator']!='joint-readouts' or spec['area']!=design['area']
            or spec['source_branch']!=design['branch'] or spec['limits']['max_fits']!=0
            or spec['measurement'] not in ('dispersion','gaps') or Path(spec['evidence']).name!=spec['evidence']):
        raise ValueError('The proposed check does not match the released training panel')
    parent = PROGRAMS/slug(design['cycle'])/slug(spec['source_branch'])
    review = read(parent/'followup'/'review.json')
    if digest(review)!=spec['source_review'] or review['review']['action']!='propose':
        raise ValueError('A signed, matching research proposal is required')
    decision = successor.verify(parent,name,review)
    if decision['decision']=='exclude':
        raise PermissionError('The source policy excludes this intervention')
    release = checked_result(name,digest(previous))
    r = release['results']
    settings = spec['settings']
    if spec['measurement']=='dispersion':
        successor.require(parent,name)
        if (not r['assignments'] or not 0<settings['logit_width'] or not 0<settings['minimum_reduction']<=1
                or not all(x['passed'] and x['weighted_mean_logit']['spatial']<x['weighted_mean_logit']['ordered']
                           for x in r['allocation_summary'].values())):
            raise ValueError('The measured dispersion and difficulty did not change together')
    else:
        controls = dict(original=r['original']['comparisons'],overlap=r['comparisons'])
        if (settings['grids']!=design['grids'] or set(settings['grids'])!=set(controls)
                or settings['arm'] not in design['arms']
                or settings['target'] not in previous['inputs']
                or not all(controls[k][k+'-'+settings['arm']]['estimate']['delta']['dice']<0
                           for k in settings['grids'])):
            raise ValueError('The proposed head pair does not match the competing arm')
    return plan,spec,previous,review,decision,release


def design(root):
    plan,spec,previous,report,decision,release = proposal(root)
    parent = previous['design']
    arm = spec['measurement']
    return dict(operator=OPERATOR,proposal=slug(spec['trial']),cycle=root.name,area=spec['area'],
                source_trial=parent['proposal'],parent=digest(previous),outcome=release['result_digest'],
                study=parent['study'],seed_offset=parent['seed_offset'],search=parent['search'],
                limits=spec['limits'],plan=digest(plan),protocol=source(root/'protocol.md'),
                evidence=source(PUBLIC.parent/'maps'/spec['evidence']),review=digest(report),inputs=digest(decision),
                primary=arm,arms=[arm],settings=spec['settings'])


def measurement(arm):
    if arm=='dispersion':
        from . import dispersion
        return dispersion,[dispersion]
    if arm=='gaps':
        from . import gap_inventory, internal_gaps
        return gap_inventory,[gap_inventory,internal_gaps]
    raise ValueError('Unknown prerequisite measurement')


def run(name,action):
    area = PUBLIC/slug(name)
    d = read(area/'design.json')
    if d!=design(PROGRAMS/slug(d['cycle'])) or d['proposal']!=name:
        raise ValueError('The numerical check no longer belongs to the signed question')
    reg,result,context = verified_panel.load(d['source_trial'])
    if digest(reg)!=d['parent'] or digest(result)!=d['outcome']:
        raise ValueError('Changed signed training panel')
    worker,modules = measurement(d['primary'])
    sources = reg['sources'].copy()
    for path in [__file__,verified_panel.__file__,successor.__file__,*(m.__file__ for m in modules)]:
        sources[Path(path).name] = source(path)
    registration = dict(design=d,inputs=reg['inputs'],sources=sources,encoder=reg['encoder'],
                        protocol=source(area/'protocol.md'),controller=source(trial_control.__file__))
    def execute(active):
        data = verified_panel.training(reg,context)
        if d['primary']=='dispersion':
            return worker.pipeline(data,result,d['settings'],active)
        return worker.pipeline(data,reg,result,active)
    return Trial(name,registration).perform(action,execute)
