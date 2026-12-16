"""Fixed, trusted L/W benchmark on audited real TEM data; no adaptive selection."""

import argparse
import fcntl
import gc
import json
import os
import resource
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

import numpy as np

from .data import GROUPS, MANIFEST, MARKED, _read_array, study_field
from .engine import root_for, terminate_worker, verify_committed_artifacts
from .ledger import Ledger, canonical, digest_bytes
from .methods import fit, predict, sample_rows
from .metrics import binary_metrics, calibrate
from .model_state import save_fitted, load_fitted
from .provenance import runtime_identity, verify_runtime


def fit_fold(config, fold, method, output):
    verify_runtime(config['runtime'])
    root = Path(config['data_root'])
    training = [f for f, entry in MARKED.items() if entry['group'] != fold]
    validation = [f for f, entry in MARKED.items() if entry['group'] == fold]
    sampled, coordinates = [], {}
    started = time.monotonic()
    for field in training:
        image, mask, pitch = study_field(field, root)
        x, y, indices = sample_rows(image, mask, pitch, method, 'study', int(field[1:]))
        if len(indices) != 8192:
            raise ValueError('Study sample count differs from fixed 4096 per class')
        sampled.append((x, y))
        coordinates[field] = indices.tolist()
    fitted = fit(sampled, method)
    if int(fitted.head.n_iter_[0]) >= 1000:
        raise ValueError('Logistic head reached iteration limit; no valid fit receipt')
    state_path = Path(str(output) + '.state.npz')
    save_fitted(state_path, fitted)
    del sampled
    train_scores, train_masks = {}, {}
    for field in training:
        image, mask, pitch = study_field(field, root)
        train_scores[field] = predict(image, pitch, fitted, 'study')
        train_masks[field] = mask
    threshold = calibrate(train_scores, train_masks, {f: MARKED[f]['group'] for f in training})
    del train_scores, train_masks
    gc.collect()
    restored = load_fitted(state_path, 'study')
    scores = {}
    for field in validation:
        spec = MARKED[field]['image']
        image = _read_array(root, spec, tuple(MANIFEST['shape_yx']))
        pitch = spec['axis_i_step_nm']
        scores[field] = predict(image, pitch, restored, 'study')
    # Held-out drawings are first opened by the controller after this process exits.
    np.savez_compressed(output, **scores)
    usage = resource.getrusage(resource.RUSAGE_SELF)
    Path(str(output) + '.json').write_text(canonical({
        'threshold': threshold, 'train_fields': training, 'validation_fields': validation,
        'training_coordinates': coordinates, 'method': method, 'fold': fold,
        'iterations': int(fitted.head.n_iter_[0]), 'wall_seconds': time.monotonic()-started,
        'cpu_seconds': usage.ru_utime + usage.ru_stime,
        'runtime_digest': digest_bytes(canonical(config['runtime']).encode())}))


def report(ledger, root):
    fields, by_group = {}, {}
    for row in ledger.rows():
        if row['state'] != 'committed':
            continue
        receipt = json.loads(row['receipt'])
        fields[row['key']] = receipt['fields']
        by_group.setdefault(row['search'], {})[row['method']] = float(np.mean(
            [m['dice'] for m in receipt['fields'].values()]))
    paired = {g: methods['W']-methods['L'] for g, methods in by_group.items() if {'W','L'} <= methods.keys()}
    result = {'profile': 'native-benchmark', 'synthetic': False, 'state': ledger.state(),
              'scope': 'Fixed L/W group-held-out benchmark; no encoder or adaptive selection',
              'per_field': fields, 'region_dice': by_group, 'paired_W_minus_L': paired,
              'equal_region_mean_change': float(np.mean(list(paired.values()))) if paired else None,
              'complete_paired_regions': len(paired)}
    temporary = root / 'results.json.tmp'
    temporary.write_text(json.dumps(result, indent=2))
    temporary.replace(root / 'results.json')
    lines = ['# Real TEM native benchmark', '', result['scope'], '',
             '| Held-out region | L Dice | W Dice | W − L |', '|---|---:|---:|---:|']
    for group in GROUPS:
        methods = by_group.get(group, {})
        fmt = lambda x: 'pending' if x is None else f'{x:.4f}'
        lines.append(f"| {group} | {fmt(methods.get('L'))} | {fmt(methods.get('W'))} | {fmt(paired.get(group))} |")
    lines += ['', 'Scores measure agreement with supplied drawings. Patient-level validation and anatomical adjudication are unavailable.']
    (root / 'report.md').write_text('\n'.join(lines)+'\n')


def supervise(study_id, config):
    root = root_for(study_id)
    with (root / 'controller.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        verify_runtime(config['runtime'])
        ledger = Ledger(root / 'ledger.sqlite')
        ledger.init(study_id, config)
        verify_committed_artifacts(ledger)
        for row in ledger.rows():
            if row['state'] == 'leased':
                raise RuntimeError('Interrupted native worker requires process reconciliation before restart')
        ledger.set_state('running')
        (root/'controller.pid').write_text(str(os.getpid()))
        process = None
        try:
            for group in GROUPS:
                for method in ('L','W'):
                    ledger.enqueue('native', group, group, method)
            while (row := ledger.next_job('native')) is not None:
                if ledger.state()['state'] in ('pausing','stopping'):
                    ledger.set_state('paused' if ledger.state()['state']=='pausing' else 'stopped', 'operator request')
                    return
                verify_runtime(config['runtime'])
                if shutil.disk_usage(root).free < 256*1024**2:
                    raise RuntimeError('Need 256 MiB free for next full-resolution native fit')
                token = uuid.uuid4().hex
                ledger.lease(row['key'],token)
                staged = root/'staging'/(token+'.npz')
                staged.parent.mkdir(exist_ok=True)
                try:
                    with (root/'supervisor.log').open('a',buffering=1) as log:
                        print(f"Starting {row['key']}",file=log,flush=True)
                        process = subprocess.Popen([sys.executable,'-m','nomad_harness.native_benchmark',
                            '--id',study_id,'--fold',row['fold'],'--method',row['method'],'--output',str(staged)],
                            stdout=log,stderr=log,start_new_session=True)
                        (root/'worker.pid').write_text(str(process.pid))
                        code = process.wait(timeout=1800)
                        if code:
                            raise RuntimeError(f'Native worker exited {code}')
                    receipt = json.loads(Path(str(staged)+'.json').read_text())
                    expected = {f for f,x in MARKED.items() if x['group']==row['fold']}
                    receipt['fields'] = {}
                    with np.load(staged,allow_pickle=False) as maps:
                        if set(maps.files)!=expected:
                            raise ValueError('Native output field set mismatch')
                        for field in sorted(expected):
                            score = maps[field]
                            if score.shape!=(2048,2048) or score.dtype!=np.float32 or not np.isfinite(score).all():
                                raise ValueError('Invalid native map')
                            _,truth,_ = study_field(field,Path(config['data_root']))
                            receipt['fields'][field] = binary_metrics(score>=receipt['threshold'],truth)
                    objects=root/'objects';objects.mkdir(exist_ok=True)
                    for suffix, name in [('', 'score_hash'),('.state.npz','fitted_state_hash')]:
                        source=Path(str(staged)+suffix)
                        digest=digest_bytes(source.read_bytes());target=objects/(digest+'.npz')
                        if target.exists() and digest_bytes(target.read_bytes())!=digest:
                            raise ValueError('Corrupt existing artifact')
                        if not target.exists(): source.replace(target)
                        receipt[name]=digest
                    ledger.commit(row['key'],token,objects/(receipt['score_hash']+'.npz'),receipt)
                    report(ledger,root)
                    print('Committed',row['key'],receipt['fields'],flush=True)
                except Exception as exc:
                    ledger.fail(row['key'],token,str(exc),2)
                finally:
                    if process and process.poll() is None: terminate_worker(process)
                    (root/'worker.pid').unlink(missing_ok=True)
                    for suffix in ('','.state.npz','.json'): Path(str(staged)+suffix).unlink(missing_ok=True)
            if any(r['state']!='committed' for r in ledger.rows()):
                ledger.set_state('blocked','Incomplete native benchmark; inspect failure events')
            else:
                verify_committed_artifacts(ledger)
                ledger.set_state('complete','Fixed native L/W benchmark finished')
        except Exception as exc:
            ledger.set_state('blocked',str(exc))
            raise
        finally:
            report(ledger,root)
            (root/'controller.pid').unlink(missing_ok=True)
            ledger.close()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--id',required=True)
    parser.add_argument('--data-root',type=Path)
    parser.add_argument('--foreground',action='store_true')
    parser.add_argument('--fold',choices=GROUPS)
    parser.add_argument('--method',choices=('L','W'))
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if not args.id.replace('-','').replace('_','').isalnum(): parser.error('Invalid ID')
    root=root_for(args.id)
    if args.fold:
        fit_fold(json.loads((root/'config.json').read_text()),args.fold,args.method,args.output)
        return
    if args.data_root:
        data_root=args.data_root.resolve()
        for field in MANIFEST['fields']: study_field(field,data_root)
        config={'profile':'native-benchmark','data_root':str(data_root),'runtime':runtime_identity(),
                'groups':list(GROUPS),'methods':['L','W'],'seed_schedule':'numeric field ID',
                'sample_per_class':4096,'max_fits':10,'worker_timeout_seconds':1800}
        root.mkdir(parents=True,exist_ok=True)
        ledger=Ledger(root/'ledger.sqlite');ledger.init(args.id,config);ledger.close()
        (root/'config.json').write_text(canonical(config))
    else:
        config=json.loads((root/'config.json').read_text())
    if args.foreground:
        supervise(args.id,config)
    else:
        with (root/'launcher.log').open('a') as log:
            process=subprocess.Popen([sys.executable,'-m','nomad_harness.native_benchmark','--id',args.id,'--foreground'],
                stdin=subprocess.DEVNULL,stdout=log,stderr=log,start_new_session=True)
        for _ in range(100):
            if process.poll() is not None: raise SystemExit(f'Supervisor exited; inspect {root / "launcher.log"}')
            if (root/'controller.pid').exists():
                print(f'Real native benchmark started: {args.id}\nStatus: ./nomad status --id {args.id} --json\nDashboard: http://127.0.0.1:8765/?run={args.id}')
                return
            time.sleep(.1)
        raise SystemExit('Native supervisor readiness timeout')


if __name__=='__main__': main()
