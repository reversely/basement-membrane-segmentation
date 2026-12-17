"""Exercise Torch, gradients and the optimizer inside the numeric boundary on genuine training observations."""
from pathlib import Path

import numpy as np
import pytest

from nomad_harness import five_trial, head_trial, tensor_boundary
from nomad_harness.trial_control import PRIVATE


def test_training_runtime_with_model_rows(tmp_path):
    name = 'five-nonlinear-head'
    if not (PRIVATE/name/'ledger.sqlite').exists():
        pytest.skip('Requires the matched five-region models and training images')
    d,_,config,benchmark,_ = five_trial.setup(name)
    fp = next(iter(benchmark['plan']['folds'].values()))
    field = fp['train'][0]
    x,y,_,_,_ = head_trial.sample(config,field,d['seed_offset'])
    bundle,inputs,out = [tmp_path/k for k in ('source','inputs','output')]
    bundle.mkdir()
    inputs.mkdir()
    np.savez(inputs/'rows.npz',features=x,labels=y)
    (bundle/'worker.py').write_text("""import sys
from pathlib import Path
sys.path.insert(0,sys.argv[2])
import numpy as np
import torch
data=np.load(Path(sys.argv[3])/'rows.npz',allow_pickle=False)
x=torch.from_numpy(data['features']).float()
y=torch.from_numpy(data['labels']).float()
model=torch.nn.Linear(x.shape[1],1)
opt=torch.optim.AdamW(model.parameters())
loss=torch.nn.functional.binary_cross_entropy_with_logits(model(x).flatten(),y)
loss.backward()
opt.step()
np.save('loss.npy',loss.detach().numpy(),allow_pickle=False)
""",encoding='utf-8')
    with tensor_boundary.provision(1) as invoke:
        usage = invoke(bundle,inputs,out,'training',180)
        with pytest.raises(RuntimeError,match='No remaining'):
            invoke(bundle,inputs,out,'training',180)
    assert usage['cpu_seconds']>0
    assert np.isfinite(np.load(out/'loss.npy',allow_pickle=False))
