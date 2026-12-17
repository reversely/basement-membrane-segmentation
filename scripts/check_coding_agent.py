#!/usr/bin/env python3
"""Exercise a real coding backend on the D ablation's implementation contract."""
import json
import argparse
from pathlib import Path

from nomad_harness.research import ResearchStore, AgentSession, digest
from nomad_harness.coding_agent import codex_turn
from nomad_harness.candidate_build import validate_submission
from nomad_harness.data import MARKED, MANIFEST, _read_array

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--id', default='agentcheck01')
    parser.add_argument('--data-root', type=Path, default=ROOT/'.nomad/inputs/nomad')
    args = parser.parse_args()
    if not args.id.replace('-', '').replace('_', '').isalnum():
        parser.error('Invalid ID')
    root = ROOT/'.nomad'/args.id
    if root.exists():
        raise RuntimeError('Acceptance run already exists; preserve its history')
    store = ResearchStore(root/'research.sqlite')
    budget = dict(fits=8, cpu_seconds=120, wall_seconds=300, storage_bytes=8*1024**2, agent_tokens=500000)
    store.add_search('acceptance', budget)
    store.publish_evidence('contract-case', 'acceptance', {
        'profile': 'operator-acceptance', 'purpose': 'Verify actual code generation and independent validation',
        'scientific_finding': False, 'instruction': 'Implement the defined D no-500 operator; do not train or invent results.'})
    parent = {'candidate.py': '''import numpy as np
from scipy import ndimage as ndi

def features(image, pitch):
    x = image.astype(np.float32) / 255.0
    columns = [x]
    for radius in (50, 100, 250, 500):
        width = 2 * round(radius / pitch) + 1
        mean = ndi.uniform_filter(x, width, mode="reflect")
        std = np.sqrt(np.maximum(ndi.uniform_filter(x*x, width, mode="reflect") - mean**2, 0))
        columns.extend((mean, std))
    return np.stack(columns, axis=-1)
'''}
    brief = dict(question='Implement the prescribed W-no500 ablation for a harness acceptance check. Remove only the 500 nm mean/std channels; preserve intensity and 50/100/250 nm channels exactly.',
                 family='D', parent_hash=digest(parent), parent_files=parent, write_scope=['candidate.py'],
                 evidence_ids=['contract-case'], arms=['W-no500', 'W'], comparisons=[['W-no500', 'W']],
                 implementations={'W-no500': 'candidate', 'W': 'parent'},
                 splits=['dev1', 'dev2', 'dev3', 'dev4'],
                 predictions={'implementation': 'Seven float32 channels with the prescribed reflected physical windows'},
                 contract={'feature_dimension': 7, 'operator': 'W-no500'}, priority=0)
    store.add_brief('D-contract', 'acceptance', brief, budget)
    response = codex_turn(AgentSession(store, 'acceptance'), root/'agents', timeout=180)
    if response.get('revision'):
        spec = next(iter(MARKED.values()))['image']
        image = _read_array(args.data_root,spec,tuple(MANIFEST['shape_yx']))
        validation = validate_submission(store,response['revision'],root/'builds',
                                         image=image,pitch=spec['axis_i_step_nm'])
        response['validation'] = validation
        if validation['passed']:
            store.accept(response['revision'], validation)
    (root/'result.json').write_text(json.dumps(response, indent=2)+'\n')
    print(json.dumps(response, indent=2))
    store.close()


if __name__ == '__main__':
    main()
