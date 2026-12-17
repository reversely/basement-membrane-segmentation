#!/usr/bin/env python3
"""Pre-stage official weights and audited, label-free native feature caches."""
import argparse
from nomad_harness.supervision import lock_controller
import json
import sys
import psutil
import shutil
import time
from nomad_harness.download import download
from pathlib import Path

from nomad_harness.data import MARKED, MANIFEST, _read_array
from nomad_harness.encoder import ROOT, sha256, identity, load_encoder, extract_cache
from interplane.paths import locations


def main():
    parser = argparse.ArgumentParser()
    storage = locations()
    parser.add_argument('--data-root', type=Path, default=storage['data'])
    parser.add_argument('--weights', type=Path, default=storage['weights']/'dinov2_vits14_pretrain.pth')
    parser.add_argument('--cache', type=Path, default=storage['features'])
    parser.add_argument('--fields', nargs='+', choices=sorted(MARKED), default=sorted(MARKED))
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    with (args.cache/'extraction.lock').open('a+b') as lock:
        lock_controller(lock)
        spec = json.loads((ROOT/'config/encoder.json').read_text())
        if not args.weights.exists():
            if shutil.disk_usage(args.cache).free < 256*1024**2:
                raise RuntimeError('Need 256 MiB free to stage encoder weights')
            args.weights.parent.mkdir(parents=True, exist_ok=True)
            temporary = args.weights.with_suffix('.download')
            download(spec['url'], temporary)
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
        if sys.platform == 'win32':
            peak = psutil.Process().memory_info().peak_wset
        else:
            import resource
            peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if sys.platform == 'linux':
                peak *= 1024
        record = {'state': 'complete', 'fields': records, 'wall_seconds': time.monotonic()-started,
                  'cpu_seconds': time.process_time(), 'max_rss_bytes': peak}
        (args.cache/'inventory.json').write_text(json.dumps(record, indent=2)+'\n')
        (args.cache/'progress.json').write_text(json.dumps({'state': 'complete', 'fields_complete': len(records)}))
        print(json.dumps({k:v for k,v in record.items() if k!='fields'}), flush=True)


if __name__ == '__main__':
    main()
