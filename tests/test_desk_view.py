"""Read the same live operation records and published studies as the attached workspace."""
from nomad_harness import desk_view


def test_jobs_skip_publication_and_trials_reconcile_earlier_failures():
    commands = desk_view.Commands()
    before = desk_view._published.cache_info()
    jobs = desk_view.collect('Jobs', commands)
    assert set(jobs) == {'jobs'}
    # Live progress belongs to the frame, never to the retained command history.
    assert all(row is not source and row['id'] == source['id']
               for row, source in zip(jobs['jobs'], commands.jobs, strict=True))
    assert all('progress' not in source for source in commands.jobs)
    assert desk_view._published.cache_info() == before
    trials = desk_view.collect('Trials', commands)
    assert set(trials) == {'trials', 'cycles', 'queue'}
    replacements = desk_view.trial_records.replacements(desk_view.research())
    for trial in trials['trials']:
        key = trial['id'],trial['registration']
        if key in replacements and trial.get('ledger_status',trial['status'])=='blocked':
            assert trial['status']=='superseded'
            assert trial['superseded_by']==replacements[key]
        if trial['status']=='blocked':
            assert key not in replacements
    assert all('cpu_seconds' in trial for trial in trials['trials'])
    assert all('limits' in cycle for cycle in trials['cycles'])
    view = desk_view.screen('Trials',trials,130,48,8765,True)
    assert 'CONTROLLED COMPARISONS' in view
    for item in trials['queue']:
        assert item['id'] not in {r['id'] for r in trials['trials']}
        assert 'Queued    '+item['id'] in view


def test_public_views_share_the_current_publication():
    commands = desk_view.Commands()
    journal = desk_view.collect('Journal', commands)
    assert journal.get('entries'), journal.get('issue')
    research = desk_view.collect('Research', commands)
    assert research.get('areas') and research['review'], research.get('issue')
    overview = desk_view.collect('Overview', commands)
    assert {'jobs', 'running', 'entries', 'areas', 'review'} <= overview.keys(), overview.get('issue')
    version = desk_view.publication_version()
    published = desk_view._published(version)
    hits = desk_view._published.cache_info().hits
    assert desk_view._published(version) is published
    assert desk_view._published.cache_info().hits == hits + 1
    assert 'issue' not in published


def test_live_classification_preserves_the_published_map():
    catalog = desk_view.research()
    before = [(t['id'],t['status'],t['decision']) for a in catalog['areas'] for t in a['threads']]
    live = desk_view.trial_records.live(catalog,commands=desk_view.Commands().read())
    assert before==[(t['id'],t['status'],t['decision']) for a in catalog['areas'] for t in a['threads']]
    for a,b in zip(catalog['areas'],live['areas'],strict=True):
        assert all(t is not u for t,u in zip(a['threads'],b['threads'],strict=True))
    for t in live['trials']:
        if t['status']=='superseded':
            assert t['ledger_status']=='blocked'
            assert t['superseded_by'] in {k['id'] for k in live['trials']}

def test_monitor_report_preserves_ledger_identities_across_the_wire():
    import json
    packet = json.loads(json.dumps(desk_view.publication()))
    assert 'issue' not in packet['report']
    assert packet['revision'] is None or len(packet['revision'])==64
    decoded = desk_view._edition(packet)
    original = desk_view.trial_records.replacements(desk_view.research())
    assert decoded['replacements']==original
    assert decoded['entries'] and decoded['threads']>=len(decoded['areas'])
    assert 'replacements' not in packet['report']
    commands = desk_view.Commands()
    for view in ('Overview','Research','Journal','Trials'):
        report = desk_view.collect(view,commands,lambda:decoded)
        assert 'issue' not in report
        frame = desk_view.screen(view,report,130,48,8765,True)
        assert view.upper() in frame
