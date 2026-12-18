"""Private numeric worker. Do not import submitted source into the host."""
from pathlib import Path
import sys

SOURCE = Path(__file__).resolve().parent
ACTION,PACKAGES,DATA = sys.argv[1:]
sys.path[:0] = [str(SOURCE),PACKAGES]

import numpy as np
import torch


def tests():
    import pytest

    class Observer:
        def __init__(self):
            self.calls = []

        def pytest_runtest_logreport(self,report):
            if report.skipped or report.failed or hasattr(report,'wasxfail'):
                raise AssertionError('Every supplied check must pass')
            if report.when=='call':
                self.calls.append(report.nodeid)

    observer = Observer()
    result = pytest.main(['-q','-p','no:cacheprovider','--disable-warnings','--tb=short',
                          '--rootdir',str(SOURCE),str(SOURCE/'tests')],plugins=[sys.modules[__name__],observer])
    if result!=0 or not observer.calls:
        raise RuntimeError('Missing or failing submitted tests')
    np.save('calls.npy',np.array(len(observer.calls),dtype=np.int64),allow_pickle=False)


def check(logits):
    from penalty import penalty
    a,b = logits
    for n,sample in enumerate((logits,(b,a),(a[:0],b),(a[:0],b[:0]),(a[:3],b[:4]),(a[:1],a[:1],b[:1]))):
        x = tuple(z.clone().requires_grad_(True) for z in sample)
        value = penalty(x)
        if value.shape!=() or value.dtype!=a.dtype or value.device.type!='cpu' or not value.requires_grad:
            raise ValueError('Expected a differentiable scalar')
        value.backward()
        if not all(torch.equal(t,u) for t,u in zip(x,sample,strict=True)):
            raise ValueError('Changed the input')
        grads = [t.grad if t.grad is not None else t.new_zeros(t.shape) for t in x]
        np.save(f'value-{n}.npy',value.detach().numpy(),allow_pickle=False)
        np.save(f'gradient-{n}.npy',torch.cat(grads).numpy(),allow_pickle=False)


if __name__=='__main__':
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    with np.load(Path(DATA)/'logits.npz',allow_pickle=False) as data:
        logits = tuple(torch.from_numpy(data[k]) for k in data.files)
    if ACTION=='tests':
        import pytest

        @pytest.fixture
        def training_logits():
            return tuple(t.clone() for t in logits)

        tests()
    elif ACTION=='check':
        check(logits)
    else:
        raise ValueError('Unknown objective validation action')
