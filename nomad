#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec uv run --locked --no-dev --python 3.13 python -m nomad_harness.cli "$@"
