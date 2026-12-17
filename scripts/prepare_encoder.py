#!/usr/bin/env python3
"""Pre-stage official weights and audited, label-free native feature caches."""
import argparse
import fcntl
import json
import resource
import shutil
import time
import urllib.request
from pathlib import Path

from nomad_harness.data import MARKED, MANIFEST, _read_array
from nomad_harness.encoder import ROOT, sha256, identity, load_encoder, extract_cache


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-root', type=Path, default=ROOT/'.nomad/inputs/nomad')
    parser.add_argument('--weights', type=Path, default=ROOT/'.nomad/weights/dinov2_vits14_pretrain.pth')
    parser.add_argument('--cache', type=Path, default=ROOT/'.nomad/features')
    parser.add_argument('--fields', nargs='+', choices=sorted(MARKED), default=sorted(MARKED))
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    with (args.cache/'extraction.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        spec = json.loads((ROOT/'config/encoder.json').read_text())
        if not args.weights.exists():
            if shutil.disk_usage(args.cache).free < 256*1024**2:
                raise RuntimeError('Need 256 MiB free to stage encoder weights')
            args.weights.parent.mkdir(parents=True, exist_ok=True)
            temporary = args.weights.with_suffix('.download')
            with urllib.request.urlopen(spec['url'], timeout=60) as source, temporary.open('wb') as dest:
                shutil.copyfileobj(source, dest)
            if sha256(temporary) != spec['sha256']:
                temporary.unlink()
                raise ValueError('Downloaded checkpoint digest mismatch')
            temporary.replace(args.weights)
        encoder_identity = identity(args.weights, spec['sha256'])
        model = load_encoder(args.weights, spec['sha256'])
        started = time.monotonic()
        records = []
        for field in args.fields:
            if shutil.disk_usage(args.cache).free < 192*1024**2:
                raise RuntimeError('Need 192 MiB free for next field and safe cache commit')
            image = _read_array(args.data_root, MARKED[field]['image'], tuple(MANIFEST['shape_yx']))
            def progress(done, total, seconds):
                if done % 10 == 0 or done == total:
                    record = {'field': field, 'tiles_done': done, 'tiles_total': total,
                              'field_seconds': round(seconds, 3), 'fields_complete': len(records),
                              'fields_total': len(args.fields), 'state': 'extracting'}
                    print(json.dumps(record), flush=True)
                    pending = args.cache/'progress.tmp'
                    pending.write_text(json.dumps(record))
                    pending.replace(args.cache/'progress.json')
            metadata = extract_cache(args.cache, image, encoder_identity, model, progress)
            records.append({'field': field, **metadata})
        usage = resource.getrusage(resource.RUSAGE_SELF)
        record = {'state': 'complete', 'fields': records, 'wall_seconds': time.monotonic()-started,
                  'cpu_seconds': usage.ru_utime+usage.ru_stime, 'max_rss_bytes': usage.ru_maxrss}
        (args.cache/'inventory.json').write_text(json.dumps(record, indent=2)+'\n')
        (args.cache/'progress.json').write_text(json.dumps({'state': 'complete', 'fields_complete': len(records)}))
        print(json.dumps({k:v for k,v in record.items() if k!='fields'}), flush=True)


if __name__ == '__main__':
    main()
