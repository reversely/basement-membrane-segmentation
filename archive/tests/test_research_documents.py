"""Each evidence thread must open a study flowchart and a tabular evidence map."""
import re

import pytest

from nomad_harness.cycle_records import ordered_programs
from nomad_harness.dashboard import METHOD_PAGES, PROJECT


def pages():
    for root,plan in ordered_programs():
        for spec in plan['policy'].get('experiments',{}).values():
            if 'evidence' in spec:
                yield pytest.param(root,spec['evidence'],id=spec['trial'])


@pytest.mark.parametrize('root,evidence',pages())
def test_visible_research_paths_have_a_protocol_diagram_and_an_evidence_table(root,evidence):
    protocol = PROJECT/METHOD_PAGES['/method/studies/'+root.name]
    assert protocol==root/'protocol.md'
    companion = root/'figures.md'
    text = protocol.read_text(encoding='utf-8')
    if companion.is_file():
        text += '\n'+companion.read_text(encoding='utf-8')
    assert re.search(r'^```mermaid\s*\nflowchart\s+\w+\s*\n.+?--.+?^```\s*$',text,re.M|re.S), root
    path = PROJECT/METHOD_PAGES['/method/maps/'+evidence.removesuffix('.md')]
    assert path.name==evidence
    assert re.search(r'^\|[^\n]+\|\n\| *:?-{2,}',path.read_text(encoding='utf-8'),re.M),path


@pytest.mark.parametrize('root,evidence',pages())
def test_screened_readings_follow_the_registration(root,evidence):
    from interplane.map_sources import citations
    from nomad_harness.trial_control import digest, read
    plan = read(root/'plan.json')
    required = {x['source_review'] for x in plan['policy']['experiments'].values()
                if x.get('evidence')==evidence and x.get('source_review')}
    for review in citations(evidence):
        record = read(PROJECT/review['source'])
        assert review['review']==digest(record)
        assert [p['id'] for p in review['papers']]==list(dict.fromkeys(record['review']['sources']))
        assert review['screened']==len(record['review']['screening'])
        assert all(p['url'].startswith('https://') and p['title'] and p['reason'] for p in review['papers'])
        required.discard(review['review'])
    assert not required
