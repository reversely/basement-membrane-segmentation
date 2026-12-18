"""Trusted built-in development worker with explicit group exclusions."""
import argparse
import json
from pathlib import Path

from .data import GROUPS
from .native_benchmark import fit_fold


def run(payload: dict, output: Path):
    training = payload["train_groups"]
    validation = payload["validation_group"]
    sealed = payload.get("sealed_group")
    if (len(training) != len(set(training)) or not set(training) <= set(GROUPS)
            or validation not in GROUPS or validation in training
            or sealed in training or (sealed is not None and sealed == validation)
            or len(training) != (3 if sealed else 4)):
        raise ValueError("Invalid or leaking training partition")
    if sealed not in GROUPS or payload['profile'] != 'study':
        raise ValueError('Development requires a sealed outer group')
    fit_fold(payload, validation, payload['method'], output, sealed=sealed,
             seed_offset=payload['seed_offset'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("payload")
    parser.add_argument("output")
    args = parser.parse_args()
    run(json.loads(Path(args.payload).read_text()), Path(args.output))


if __name__ == "__main__":
    main()
