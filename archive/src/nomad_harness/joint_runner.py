"""Lease-fenced dispatch for the paired native-channel and frozen-encoder experiment."""
import json
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

import psutil

from . import joint, joint_worker
from .data import MARKED
from .encoder import sha256
from .engine import _evaluate, terminate_worker
from .ledger import canonical, digest_bytes
from .supervision import stop_tree


def implementation():
    return dict(operator=sha256(joint.__file__),worker=sha256(joint_worker.__file__),
                runner=sha256(__file__))


def recover(root):
    record = root/'joint-worker.json'
    if not record.exists():
        return
    previous = json.loads(record.read_text())
    try:
        worker = psutil.Process(previous['pid'])
        args = worker.cmdline()
        if (worker.create_time()==previous['created'] and
                args[-4:-1]==['-m','nomad_harness.joint_worker',previous['role']]
                and Path(args[-1]).parent.parent.parent==root/'staging'):
            stop_tree(worker)
    except psutil.NoSuchProcess:
        pass
    record.unlink()


def run_role(root, work, request, role, log, timeout):
    path = work/'request.json'
    path.write_text(canonical(request))
    process = subprocess.Popen([sys.executable,'-m','nomad_harness.joint_worker',role,str(path)],
                               stdout=log,stderr=log,start_new_session=True)
    record = root/'joint-worker.json'
    try:
        record.write_text(canonical(dict(pid=process.pid,created=psutil.Process(process.pid).create_time(),
                                         role=role)))
        if process.wait(timeout=timeout):
            raise RuntimeError(f'Joint {role} worker exited with status {process.returncode}')
        return json.loads((work/(role+'.receipt.json')).read_text())
    finally:
        if process.poll() is None:
            terminate_worker(process)
        record.unlink(missing_ok=True)


def store(root, path):
    digest = sha256(path)
    target = root/'objects'/(digest+'.npz')
    if target.exists():
        if sha256(target)!=digest:
            raise ValueError('Corrupt model or map in object store')
    else:
        path.replace(target)
    return target


def run_job(ledger, row, root, config, log):
    started = time.monotonic()
    token = uuid.uuid4().hex
    if not ledger.lease(row['key'],token):
        return
    work = root/'staging'/token
    try:
        train, infer = work/'fit',work/'inference'
        train.mkdir(parents=True)
        infer.mkdir()
        fold,search = row['fold'],row['search']
        reference = ledger.db.execute(
            "SELECT receipt FROM jobs WHERE key=? AND state='committed'",
            (f'inner/{search}/{fold}/W+E/0',)).fetchone()
        if not reference or search==fold:
            raise ValueError('Missing or invalid joint parent')
        parent = json.loads(reference[0])
        training = [f for f,v in MARKED.items() if v['group'] not in (search,fold)]
        validation = [f for f,v in MARKED.items() if v['group']==fold]
        request = {k:config[k] for k in ('runtime','encoder_identity','data_root','encoder_cache')}
        revision = implementation()
        if revision!=config['joint_revision']:
            raise ValueError('Joint worker source differs from plan')
        request.update(method=row['method'],**revision)
        timeout = config['worker_timeout_seconds']
        result = run_role(root,train,dict(request,fields=training,seed_offset=row['seed_offset']),
                          'train',log,timeout)
        if (result['train_fields']!=training or result['training_coordinates']!=parent['training_coordinates']
                or sha256(train/'state.npz')!=result['fitted_state_hash']
                or joint.LinearHead.load(train/'state.npz').method!=row['method']):
            raise ValueError('Mismatched joint training evidence')
        shutil.copyfile(train/'state.npz',infer/'state.npz')
        predictions = run_role(root,infer,dict(request,fields=validation,
                               fitted_state_hash=result['fitted_state_hash']),
                               'infer',log,timeout-(time.monotonic()-started))
        caches = {**result['feature_cache_hashes'],**predictions['feature_cache_hashes']}
        if caches!=parent['feature_cache_hashes']:
            raise ValueError('Frozen-feature identities differ from joint parent')
        scores = infer/'scores.npz'
        result.update(method=row['method'],fold=fold,validation_fields=predictions['validation_fields'],
                      feature_cache_hashes=caches,revision=revision,
                      runtime_digest=digest_bytes(canonical(config['runtime']).encode()),
                      inference_seconds=predictions['wall_seconds'],
                      cpu_seconds=result['cpu_seconds']+predictions['cpu_seconds'])
        Path(str(scores)+'.json').write_text(canonical(result))
        receipt = _evaluate(ledger,row,scores,config)
        state = store(root,train/'state.npz')
        if state.stem!=receipt['fitted_state_hash']:
            raise ValueError('Training artifact changed')
        artifact = store(root,scores)
        receipt['seconds'] = time.monotonic()-started
        if not ledger.commit(row['key'],token,artifact,receipt):
            raise RuntimeError('Stale joint lease')
        print('committed',row['key'],file=log,flush=True)
        print('Committed',row['key'],flush=True)
    except Exception as exc:
        ledger.fail(row['key'],token,str(exc),config['max_attempts_per_job'])
        ledger.event('attempt_cost',dict(key=row['key'],seconds=time.monotonic()-started))
        print('Failed',row['key'],exc,file=log,flush=True)
    finally:
        if work.is_dir():
            shutil.rmtree(work)
