"""Entry point for the repository's named terminal views."""
import os
from pathlib import Path
import sys


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    sys.path.insert(0, str(root/'src'))
    os.environ['PYTHONPATH'] = str(root/'src')
    os.environ['INTERPLANE_DESK_MEMBER'] = '1'
    view, argument = sys.argv[1:]
    if view == 'Monitor':
        from nomad_harness.dashboard import main
        sys.argv[1:] = ['--port', argument]
        main()
    elif view == 'Command':
        from nomad_harness.desk import execute
        raise SystemExit(execute(argument))
    else:
        from nomad_harness.desk_view import show
        show(view, int(argument))
