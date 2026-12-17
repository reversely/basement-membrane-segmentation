#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
if [ "${1:-}" = "microscopy" ]; then
    shift
    exec uv run --project microscopy --locked --no-dev python -m microscopy "$@"
fi
if [ "${1:-}" = "desk" ] || [ "${1:-}" = "monitor" ]; then
    exec uv run --locked --no-dev --python 3.13 python -m nomad_harness.launch "$@"
fi
if [ "${1:-}" = "prepare-encoder" ]; then
    shift
    exec uv run --locked --no-dev --extra encoder --python 3.13 python scripts/prepare_encoder.py "$@"
fi
if [ "${NOMAD_ENCODER:-0}" = "1" ]; then
    exec uv run --locked --no-dev --extra encoder --python 3.13 python -m nomad_harness.cli "$@"
fi
exec uv run --locked --no-dev --python 3.13 python -m nomad_harness.cli "$@"
