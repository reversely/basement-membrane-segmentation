"""Check a complete real training fold without predicting or evaluating a held field."""
from time import perf_counter, process_time

import pytest
from threadpoolctl import threadpool_limits

from interplane import evidence_design, reference_maps, reference_study
from nomad_harness.data import GROUPS
from nomad_harness.trial_control import PRIVATE


def test_provenance_and_cost_of_source_fold(tmp_path):
    seeds = ['centerline-joint-t28-0','five-split-depth']
    if not all((PRIVATE/t/'ledger.sqlite').is_file() for t in seeds):
        pytest.skip('Requires the original trained and adjudicated depth comparison')
    start,cpu = perf_counter(),process_time()
    q = evidence_design.references(seeds,dict(primary='local',recurrence=2))
    d = dict(q,source_trial=seeds[0],limits=dict(max_fits=0))
    inputs,context = reference_study.dependencies(d)
    with threadpool_limits(limits=2,user_api='blas'):
        worker = reference_study.Comparator(d,inputs,context)
        held = sorted(GROUPS)[0]
        fields = worker.folds[held]['train']
        worker.banks,worker.training = {},{}
        for f in fields:
            out = tmp_path/f
            out.mkdir()
            worker.banks[held,f] = out,worker.bank(held,f,out)
        for f in fields:
            print('Project training field',f,flush=True)
            out = tmp_path/f
            row = worker.project(held,f,out,True)
            assert set(row['sources'])==set(reference_maps.exclusion(worker.folds,held,f,True))
            worker.training[held,f] = out,row
        for arm in (*worker.anchors,*d['arms']):
            print('Verify training calibration',arm,flush=True)
            record = worker.calibrate(held,arm,tmp_path)
            assert set(record['inputs'])==set(fields)
        print('Measured training fold',held,len(fields),'fields',perf_counter()-start,
              'seconds',process_time()-cpu,'CPU seconds',
              sum(p.stat().st_size for p in tmp_path.rglob('*') if p.is_file()),'bytes')
