"""Check that the archived Phase 1-6 handoff and reference files are byte-for-byte intact."""

import hashlib
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
docs = root / "archive" / "docs"
expected = dict(reversed(line.split(maxsplit=1)) for line in (docs / "SHA256SUMS").read_text().splitlines())
for relative, digest in expected.items():
    path = docs / relative
    assert path.is_file(), f"Missing {path}"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, f"Modified original: {path}"
assert len([p for p in expected if p.startswith("NOMAD_Phase_")]) == 6
tracked = subprocess.check_output(["git", "ls-files"], cwd=root, text=True).splitlines()
assert not any(p.startswith("NOMAD_Phase_") or p.endswith(".zip") for p in tracked)
for link in ("README.md", "AGENTS.md", "HANDOFF.md"):
    assert (root / link).is_file(), f"Missing {link}"
print("Archived handoff digests: OK")
