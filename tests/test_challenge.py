"""Keep the organizers' source and INTERPLANE methods independently inspectable."""
import hashlib
import json
from pathlib import Path

import pytest

from nomad_harness import challenge
from nomad_harness.data import MANIFEST, MARKED, ROOT


@pytest.mark.parametrize('name', ['markdown-it','katex','mermaid'])
def test_browser_renderer_is_the_pinned_distribution(name):
    folder = ROOT/'third_party'/name
    record = json.loads((folder/'SOURCE.json').read_text(encoding='utf-8'))
    assert any(name.endswith('/LICENSE') for name in record['files'])
    for name,identity in record['files'].items():
        assert hashlib.sha256((folder/Path(name).name).read_bytes()).hexdigest()==identity


def test_references_are_bound_to_the_real_upload():
    folder = ROOT/'.nomad'
    if not all((folder/challenge.SOURCE[k]['path']).is_file() for k in ('document','figure')):
        pytest.skip('Run the lung input fetcher to check both original references')
    data = challenge.document(folder)
    assert hashlib.sha256(data['markdown'].encode('utf-8')).hexdigest()==data['source']['document']['sha256']
    assert ']('+challenge.SOURCE['figure']['remote']+')' in data['markdown']
    assert data['study']['shape']==MANIFEST['shape_yx']
    rows = {r['field']:r for r in data['study']['fields']}
    assert set(rows)==set(MANIFEST['fields'])
    assert {k for k,v in rows.items() if v['marked']}==set(MARKED)
    for k,item in MANIFEST['fields'].items():
        assert rows[k]['pitch_x']==item['image']['axis_j_step_nm']
        assert rows[k]['pitch_y']==item['image']['axis_i_step_nm']
        assert rows[k]['region']==item['group']
    with pytest.raises(ValueError,match='differs'):
        challenge.verified(folder/challenge.SOURCE['figure']['path'],'document')
