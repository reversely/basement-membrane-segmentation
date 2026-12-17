"""Policy replay from the recorded T01 brightness implementation and half-contrast probe."""
import json

import pytest

from nomad_harness import native_triggers, operator_build, study_policy as policy
from nomad_harness.data import GROUPS, ROOT
from nomad_harness.research import digest


def read(name):
    return json.loads((ROOT / 'artifacts/reports/inner01' / (name + '.json')).read_text())


def usage(parts):
    # The archived built-in NumPy feature worker ran on CPU without a coding agent.
    return dict(cpu_seconds=sum(v['cpu_seconds'] for v in parts),
                wall_seconds=sum(v['seconds'] for v in parts),
                storage_bytes=sum(v['usage']['output_bytes'] for v in parts),
                agent_tokens=0, accelerator_seconds=0)


def timing(search, operation, parts):
    return dict(search=search, operation=operation, receipt=digest(parts), cost=usage(parts),
                worker_seconds=sum(v['usage']['worker_seconds'] for v in parts))


@pytest.fixture(scope='module')
def archive():
    search, data = next(iter(read('operator-evidence').items()))
    result, probe = data['evaluation'], data['probe']
    binding, jobs = result['binding'], result['records']
    brief = operator_build.physical_brief(sorted(binding['splits']), binding['scope'] + '-observation')
    native = {k: v for k, v in read('inner-receipts').items() if k.split('/')[1] == search}
    raw = native_triggers.diagnose(search, read('mechanisms-evidence')[search + '.json'],
                                   read('losses-evidence')[search + '/results.json'],
                                   read('controls-evidence')[search + '.json'], native=native)
    trigger, = [j for j in raw['training'] if j['parent'] == brief['contract']['parent_operator']]
    registered = next(v for v in read('trials-evidence')['W-brightness.json'] if v['search'] == search)
    timings, operations, records = [], {}, {}
    for g, arms in jobs.items():
        for m, row in arms.items():
            parts = row['parts']
            op = operations[m] = parts['fit']['source']
            timings.append(timing(search, op, list(parts.values())))
            records[m + '/' + g] = parts
    inputs = dict(training=digest(registered['source']), evaluator=result['fields'][min(jobs)][
        min(result['fields'][min(jobs)])]['implementation'])
    fit = policy.implementation(binding, brief, trigger, mechanism_check=registered['check'],
                                inputs=inputs, operations=operations)
    # The second comparison reuses these fitted heads on the measured frozen transformation.
    inference, maps = {}, {}
    for g, fields in probe['outputs'].items():
        for m in fit['arms']:
            parts = maps[m + '/' + g] = [r[m] for r in fields.values()]
            op = digest([operations[m], parts[0]['source'], parts[0]['transformation']])
            inference[m] = dict(kind='map', operation=op, units={s: len(v) for s, v in probe['outputs'].items()})
            timings.extend(timing(search, op, [v]) for v in parts)
    frozen = dict(fit, id=probe['baseline'], mandatory=True, arms=inference,
                  inputs=dict(inputs, fitted=probe['baseline']), evidence=digest(result))
    config = json.loads((ROOT / 'config/study.json').read_text())
    # Stress the accounting with the high-water mark from the actual operator records.
    envelope = {k: max(t['cost'][k] for t in timings) for k in policy.RESOURCES}
    protected = {p: envelope for p in policy.PHASES}
    return dict(search=search, fit=fit, frozen=frozen, timings=timings, records=records,
                maps=maps, probe=probe, allocation=policy.allocate(config, protected),
                config=config, protected=protected)


def schedule(case, briefs, **kwargs):
    allocation = kwargs.pop('allocation', case['allocation'])
    timings = kwargs.pop('timings', case['timings'])
    return policy.schedule(case['search'], allocation, briefs, timings=timings, **kwargs)


def test_fixed_work_equal_shares_and_whole_contrast(archive):
    a = archive['allocation']
    assert a['fixed_fits'] == dict(inner=80, confirmation=40, outer=20, locked=5)
    assert a['share']['fits'] == 24 and a['share']['map_only'] == 12
    for resource in policy.RESOURCES:
        assert a['total'][resource] + len(GROUPS) * a['share'][resource] <= a['limits'][resource]
    fit = archive['fit']
    chosen = schedule(archive, [fit])
    reservation = chosen['reservation']
    assert set(reservation['tasks']) == set(archive['records'])
    assert reservation['cost']['fits'] == len(fit['arms']) * len(fit['splits'])
    assert chosen['actions'][fit['id']]['affected'] == ['T32', 'T40']
    # Move the fit ceiling to one less than this recorded pair needs per search.
    fits = a['total']['fits'] + len(GROUPS) * (reservation['cost']['fits'] - 1)
    limited = policy.allocate(dict(archive['config'], max_successful_fits=fits), archive['protected'])
    refusal = schedule(archive, [fit], allocation=limited)
    assert refusal['reservation'] is None and refusal['actions'][fit['id']]['shortfall'] == {'fits': 1}
    config = dict(archive['config'], max_wall_seconds=a['total']['wall_seconds'] - 1)
    blocked = schedule(archive, [fit], allocation=policy.allocate(config, archive['protected']))
    assert blocked['state'] == 'blocked' and blocked['protected_shortfall'] == {'wall_seconds': 1}


def test_approved_predictions_priority_and_aliases(archive):
    fit, frozen = archive['fit'], archive['frozen']
    # The archived trigger ID and public brief ID identify the same scientific inputs.
    alias = dict(fit, id=fit['evidence'])
    before = schedule(archive, [frozen, fit, alias])
    after = schedule(archive, [alias, fit, frozen], timings=archive['timings'][::-1])
    assert before == after and before['ranked'][0] == frozen['id']
    assert len(before['ranked']) == 2
    assert before['actions'][max(fit['id'], alias['id'])]['state'] == 'duplicate'
    assert before['actions'][frozen['id']]['separated'] == [sorted(frozen['predictions'])]
    assert before['reservation']['cost']['map_only'] == 1
    assert before['reservation']['cost']['fits'] == 0
    one = dict(fit, compatible=fit['compatible'][:1])
    assert schedule(archive, [one])['actions'][fit['id']]['state'] == 'invalid'
    condition = fit['support'][0]
    localized = dict(condition, regions=[condition['regions'][0]])
    repeated = dict(fit, support=[localized, localized])
    assert schedule(archive, [repeated])['reservation'] is None
    with pytest.raises(ValueError, match='Foreign'):
        policy.schedule(fit['splits'][0], archive['allocation'], [fit])
    waiting = dict(frozen, prerequisites={fit['evidence']: 'pending'})
    assert schedule(archive, [waiting, fit])['ranked'] == [fit['id']]
    assert policy.replay(before, archive['allocation'], [alias, fit, frozen],
                         timings=archive['timings'][::-1]) == before


def test_signed_region_count_keeps_contradictions_and_ties(archive):
    summary = archive['probe']['summary']
    fit = archive['fit']
    for endpoint in ('F', 'F_retention'):
        effects = {g: v[endpoint] if endpoint in v else v['original'][endpoint]
                   for g, v in summary['regions'].items()}
        proof = policy.signed_support(archive['search'], fit['parent'], fit['family'],
                                      ' vs '.join(fit['comparisons'][0]), endpoint, effects)
        assert proof['signs'] == summary['signs'][endpoint]
        if endpoint == 'F_retention':
            assert proof['signs']['result'] == 'mixed' and len(proof['regions']) == 2
            assert schedule(archive, [dict(fit, support=[proof])])['reservation'] is None


def test_cold_operation_reserves_only_one_bounded_field(archive):
    frozen = archive['frozen']
    operation = next(iter(frozen['arms'].values()))['operation']
    known = [s for s in archive['timings'] if s['operation'] != operation]
    absent = schedule(archive, [frozen], timings=known)
    assert absent['actions'][frozen['id']]['state'] == 'missing_probe_bound'
    bounded = dict(frozen, probes={operation: archive['protected']['inner']})
    plan = schedule(archive, [bounded], timings=known)['reservation']
    task, = plan['tasks'].values()
    assert task['field'] in archive['probe']['outputs'][task['fold']]
    assert task['kind'] == 'timing' and task['units'] == 1
    assert plan['cost']['map_only'] == plan['cost']['fits'] == 0
    assert schedule(archive, [bounded])['reservation']['kind'] == 'comparison'


def test_incomplete_job_costs_and_retries(archive):
    fit = archive['fit']
    reservation = schedule(archive, [fit])['reservation']
    job = min(reservation['tasks'])
    # Withhold the original inference receipts. A fitted head alone fails the job contract.
    partial = archive['records'][job]['fit']
    failure = policy.finish(reservation, job, outcome='failed', cost=usage([partial]), receipt=digest(partial))
    live = schedule(archive, [fit], attempts=[failure], reservations=[reservation])
    assert live['state'] == 'wait' and live['account']['fits'] == 0
    assert live['account']['spent'] == failure['cost']
    successful = [policy.finish(reservation, k, outcome='committed', cost=usage(parts.values()),
                                receipt=digest(parts)) for k, parts in archive['records'].items() if k != job]
    attempts = [failure, *successful]
    retry = schedule(archive, [fit], attempts=attempts)
    assert retry['account']['fits'] == len(successful)
    assert list(retry['reservation']['tasks']) == [job]
    assert retry['reservation']['tasks'][job]['attempt'] == 2
    assert retry['reservation']['cost']['fits'] == 1
    assert retry == schedule(archive, [fit], attempts=attempts[::-1])
    with pytest.raises(ValueError, match='Duplicate'):
        schedule(archive, [fit], attempts=attempts + [failure])
    second = policy.finish(retry['reservation'], job, outcome='failed', cost=usage([partial]), receipt=digest(partial))
    denied = schedule(archive, [fit], attempts=[*attempts, second])
    assert denied['actions'][fit['id']]['state'] == 'exhausted' and denied['reservation'] is None


def test_frozen_comparison_waits_for_every_arm_and_terminal_finding(archive):
    frozen = archive['frozen']
    reservation = schedule(archive, [frozen])['reservation']
    attempts = [policy.finish(reservation, job, outcome='committed', cost=usage(parts), receipt=digest(parts))
                for job, parts in archive['maps'].items()]
    waiting = schedule(archive, [frozen], attempts=attempts, reservations=[reservation])
    assert waiting['state'] == 'wait' and waiting['account']['map_only'] == 1
    assert not any(waiting['account']['held'].values())
    half = archive['probe']['summary']['mean']['half']
    terminal = dict(search=archive['search'], key=reservation['key'], receipt=digest(archive['probe']),
                    outcome='accepted' if half['dice'] > 0 else 'rejected',
                    reason=f"Measured half-contrast Dice difference {half['dice']}",
                    jobs={r['job']: r['receipt'] for r in attempts})
    closed = schedule(archive, [frozen], attempts=attempts, completed=[terminal])
    assert closed['actions'][frozen['id']]['state'] == 'rejected' and closed['reservation'] is None
    with pytest.raises(ValueError, match='complete matched'):
        schedule(archive, [frozen], attempts=attempts[:-1], completed=[terminal])
