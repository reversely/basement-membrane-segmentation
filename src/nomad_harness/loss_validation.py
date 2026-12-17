"""Independent values and derivatives for both admissible training objectives."""
import json
from pathlib import Path
import shutil
import tempfile

import numpy as np
from scipy.special import expit

from . import fixed_coding, implementation_design, loss_inputs, role_numeric, tensor_boundary
from .cycle import pin
from .trial_control import digest, read, source, stamp


WORKER = Path(__file__).with_name('loss_check_worker.py')


def expected(objective,fields):
    x = np.concatenate(fields)
    grad = np.zeros_like(x)
    if objective=='unchanged' or not len(x):
        return 0.,grad
    if objective=='skeleton-recall':
        kept = [z for z in fields if len(z)]
        p = [expit(z) for z in kept]
        value = sum(float(np.mean(1-t)) for t in p)/len(p)
        return value,np.concatenate([-t*(1-t)/(len(t)*len(p)) for t in p])
    if objective!='weakest-quarter':
        raise ValueError('Unexpected loss')
    k = (len(x)+3)//4
    ids = np.argsort(expit(x),kind='stable')[:k]
    grad[ids] = -expit(-x[ids])/k
    return float(np.logaddexp(0,-x[ids]).mean()),grad


def verify(directory,objective,logits):
    a,b = logits
    checks = []
    for n,sample in enumerate((logits,(b,a),(a[:0],b),(a[:0],b[:0]),(a[:3],b[:4]),(a[:1],a[:1],b[:1]))):
        target,gradient = expected(objective,sample)
        result = role_numeric.array(directory/f'value-{n}.npy',(),np.float64)
        grad = role_numeric.array(directory/f'gradient-{n}.npy',gradient.shape,np.float64)
        if (not np.isclose(result.item(),target,rtol=1e-10,atol=1e-12)
                or not np.allclose(grad,gradient,rtol=1e-10,atol=1e-12)):
            raise ValueError('Independent loss or gradient check failed on case '+str(n))
        checks.append(dict(lengths=list(map(len,sample)),value=result.item(),absolute_error=abs(result.item()-target),
                           gradient_error=float(np.abs(grad-gradient).max(initial=0))))
    return checks


def bundle(folder,worker,patch,tests=None):
    folder.mkdir(parents=True)
    shutil.copyfile(worker,folder/'worker.py')
    for filename,content in {**patch,**(tests or {})}.items():
        if filename not in ('penalty.py','tests/test_penalty.py'):
            raise ValueError('Unapproved source path')
        fixed_coding.check_source(content,test=filename.startswith('tests/'))
        dest = folder/filename
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(content,encoding='utf-8',newline='\n')


def build(folder,assignment,submission,timeout):
    family = assignment['decision']['operator']
    data = loss_inputs.Inputs(assignment['question']['parent'])
    logits,observation = data.logits()
    result = dict(assignment=digest(assignment),revision=submission['revision'],submission=digest(submission),
                  operator=family,worker=source(WORKER),verifier=source(__file__),
                  runtime=tensor_boundary.identity(),inputs=observation,processes={})
    with tempfile.TemporaryDirectory(prefix='nomad-loss-validation-') as tmp:
        root = Path(tmp)
        inputs = root/'inputs'
        inputs.mkdir()
        np.savez(inputs/'logits.npz',*logits)
        with tensor_boundary.provision(3) as invoke:
            for role in ('tests','unchanged','penalty'):
                print('  Isolated build check',role,flush=True)
                patch = {'penalty.py':fixed_coding.PARENT} if role=='unchanged' else submission['patch']
                bundle(root/role,WORKER,patch,submission['tests'] if role=='tests' else None)
                output = root/(role+'-output')
                item = result['processes'][role] = invoke(root/role,inputs,output,'tests' if role=='tests'
                                                         else 'check',timeout)
                if role=='tests':
                    item['passed'] = role_numeric.array(output/'calls.npy',(),np.int64).item()
                    if item['passed']<1:
                        raise ValueError('No executed candidate tests')
                else:
                    item['checks'] = verify(output,'unchanged' if role=='unchanged' else family,logits)
    return dict(result,passed=True,completed=stamp())


def validate(root,folder,assignment,submission):
    path = folder/'validation.json'
    policy,_ = implementation_design.rules(root)
    if not path.exists():
        pin(path,build(folder,assignment,submission,policy['limits']['build_seconds']))
    validation = read(path)
    if (validation['worker']!=source(WORKER) or validation['verifier']!=source(__file__)
            or validation['runtime']!=tensor_boundary.identity() or validation['submission']!=digest(submission)
            or validation['revision']!=submission['revision'] or validation['assignment']!=digest(assignment)
            or validation['operator']!=assignment['decision']['operator'] or validation['passed'] is not True
            or validation['processes']['tests']['passed']<1
            or any(len(validation['processes'][a]['checks'])!=6 for a in policy['arms'])):
        raise ValueError('Unbound source validation')
    with fixed_coding.store_for(root,assignment) as (store,key):
        store.accept(submission['revision'],validation)
        v = store.db.execute('SELECT validation FROM submissions WHERE revision=?',(submission['revision'],)).fetchone()
        if json.loads(v['validation'])!=validation:
            raise ValueError('Different build record')
        for arm in policy['arms']:
            expected_source = submission['patch'] if arm=='penalty' else {'penalty.py':fixed_coding.PARENT}
            for name in fixed_coding.aliases(assignment).values():
                if store.fit_source(key+'-objective/'+arm+'/'+name)!=expected_source:
                    raise ValueError('Unverified fit source')
    return validation
