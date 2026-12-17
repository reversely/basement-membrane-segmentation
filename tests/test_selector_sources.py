"""Reproduce genuine W-selected opportunities without loading a drawing."""
from hashlib import sha256
import numpy as np
import pytest

from interplane import selector_sources as sources
from nomad_harness.data import MANIFEST
from nomad_harness.trial_control import read


def test_registered_microscopy_bytes_and_public_selection_ancestry():
    binding = sources.code()
    initial,followup = read(sources.RELEASE),read(sources.REPLAY)
    assert binding['study']==followup['plan']['parent']==initial['study']
    assert binding['operators']=={k:followup['plan']['code'][k] for k in binding['operators']}
    assert initial['plan']['W']==followup['plan']['W']==binding['weights']
    assert initial['replayed']==len(initial['outcomes']['cases'])
    for k,packet in initial['packets'].items():
        assert packet['site_selection']==followup['packets'][k]['site_selection']
        assert initial['plan']['input_arrays'][k]==followup['plan']['input_arrays'][k]
    def sites(study):
        return [(row['id'],row['field'],row['group'],row['origin'],row['scores'].get('image'))
                for row in study['outcomes']['cases']]
    assert sites(initial)==sites(followup)


def test_full_pool_reproduces_the_original_censored_coordinates_and_flank_strengths():
    root = sources.locations()['microscopy']
    release = read(sources.RELEASE)
    if not (root/release['archive']['name']).is_file() or not (root/'arrays').is_dir():
        pytest.skip('Needs the released microscopy archive and original acquisition arrays')
    sources_by_field = sources.published()
    assert set(sources_by_field)==set(MANIFEST['fields'])
    total = 0
    for f,record in sources_by_field.items():
        image,sites = sources.candidates(record)
        foot = record['footprint']
        print(f,len(sites),'eligible bands,',len(record['sites']),'exactly reproduced',flush=True)
        assert sites[:foot['selected']]==record['sites'] and len(sites)==foot['eligible']
        total += foot['selected']
        assert sha256(image).hexdigest()==foot['censored']
        assert not image.flags.writeable
        for s in sites:
            assert not set(np.array(s['rows'])[s['stations']]).intersection(foot['withheld'])
    assert total==release['replayed']
