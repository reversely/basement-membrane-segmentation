"""Restore the checked-in synthetic run without overwriting local studies."""

import hashlib
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
archive = root / 'artifacts/checkpoints/monitored02.tar.gz'
expected = archive.with_suffix('.gz.sha256').read_text().split()[0]
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
    raise SystemExit('Checkpoint checksum mismatch')
destination = root / '.nomad'
if (destination / 'monitored02').exists():
    raise SystemExit('monitored02 already exists; no files changed')
destination.mkdir(exist_ok=True)
with tarfile.open(archive, 'r:gz') as tar:
    tar.extractall(destination, filter='data')
print(f'Restored {destination / "monitored02"}')
