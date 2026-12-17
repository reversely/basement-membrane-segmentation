"""The implementation and investigator cannot expand the endpoints or infer specimen identity."""
from .trial_control import PUBLIC, digest, read, slug, source


def authority(name):
    folder = PUBLIC/slug(name)
    submission = read(folder/'registration.json')
    design,group = submission['design'],submission['matrix']
    program = PUBLIC.parent/'cycles'/slug(design['cycle'])
    review = read(program/'matrices'/name/'review.json')
    if (digest(review)!=submission['review'] or source(program/'combinations.md')!=submission['rules']
            or digest(read(program/'combinations.json'))!=submission['policy']
            or source(folder/'protocol.md')!=submission['protocol'] or digest(group)!=design['group']):
        raise ValueError('Changed review or locked comparison')
    return dict(registration=digest(submission),policy=submission['policy'],review=submission['review'],
                endpoint='dice',unit='acquisition region',average='equal fields within region, equal regions',
                primary=group['primary'],comparator=group['best_single'],grid='original',
                accepted_if='positive over the best single and every immediate subset',
                forecast=review['findings']['prediction'],
                authority='The measured eligibility criteria come from the registered combination policy. '
                          'The investigator supplies a forecast, alternatives and paper readings only.',
                limitations=['The export groups overlapping acquisitions. Independent specimens are not established. '
                             'Specimen-clustered intervals are unavailable and cannot be decision criteria.',
                             'Precision and recall use the registered training threshold. No matching or '
                             'recalibration on validation labels is authorized.',
                             'The singles retain their matched controls. The complete factorial crosses the '
                             'candidate changes and their absence, without additional control factors.'])


def verify(name):
    approval = read(PUBLIC/slug(name)/'authority.json')
    if approval!=authority(name):
        raise ValueError('Unexpected authority for the registered matrix')
    return approval


def verify_release(name,results):
    approval = verify(name)
    if results['candidate']!=approval['primary'] or results['control']!=approval['comparator']:
        raise ValueError('Changed primary contrast')
    expected = {k for k,row in results['effects'].items()
                if len(row['additions'])>1 and row['best']['delta'][approval['endpoint']]>0
                and all(r['delta'][approval['endpoint']]>0 for r in row['additions'].values())}
    if expected!=set(results['accepted']) or (approval['primary'] in expected)!=results['prediction_met']:
        raise ValueError('Matrix decision diverged from the fixed eligibility rule')
    return sorted(expected)
