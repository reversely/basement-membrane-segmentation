"""Dispatch the encoder preparation script or the study CLI."""
import runpy
import sys
from pathlib import Path


if __name__ == '__main__':
    if sys.argv[1:2] == ['monitor']:
        from .dashboard import main
        del sys.argv[1]
        main()
    elif sys.argv[1:2] == ['prepare-encoder']:
        del sys.argv[1]
        runpy.run_path(str(Path(__file__).resolve().parents[2]/'scripts/prepare_encoder.py'),
                       run_name='__main__')
    else:
        from .cli import main
        raise SystemExit(main())
