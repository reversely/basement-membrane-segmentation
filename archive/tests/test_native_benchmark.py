import json

import pytest

from nomad_harness.ledger import Ledger
from nomad_harness.native_benchmark import report


def test_native_report_requires_matched_regions_and_weights_fields_equally(tmp_path):
    db = Ledger(tmp_path/'ledger.sqlite')
    db.init('native-test', {'profile':'native-benchmark'})
    db.set_state('running')
    cases = [('T01','L',{'T05':.1,'T11':.3}), ('T01','W',{'T05':.4,'T11':.4}),
             ('T24','L',{'T26':.5})]
    for group, method, fields in cases:
        key = db.enqueue('native',group,group,method)
        receipt = {'fields':{f:{'dice':v} for f,v in fields.items()}}
        db.db.execute("UPDATE jobs SET state='committed',receipt=? WHERE key=?",(json.dumps(receipt),key))
    db.db.commit()
    report(db,tmp_path)
    result=json.loads((tmp_path/'results.json').read_text())
    assert result['synthetic'] is False
    assert result['region_dice']['T01']['L']==pytest.approx(.2)
    assert result['complete_paired_regions']==1
    assert result['equal_region_mean_change']==pytest.approx(.2)
    assert 'T24' not in result['paired_W_minus_L']
    assert 'pending' in (tmp_path/'report.md').read_text(encoding='utf-8')
    db.close()
