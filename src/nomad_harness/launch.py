"""Dispatch the encoder preparation script or the study CLI."""
import os
import runpy
import subprocess
import sys
from pathlib import Path


MICROSCOPY_TOOLS = {
    "test-microscopy": "pytest",
    "check-ui": "scripts.check_research_ui",
    "check-figures": "scripts.check_figures",
    "check-presentation": "scripts.check_presentation",
    "check-microscopy": "microscopy.check_browser",
    "check-prediction": "microscopy.check_prediction_browser",
}


def headed(arguments):
    if os.name != 'nt' or os.getenv('INTERPLANE_DESK_MEMBER') or {'-h','--help'}.intersection(arguments):
        return False
    return bool(arguments and arguments[0] not in {
        'desk','monitor','paths','plan','preflight','status','logs','pause','stop','_supervise'})


if __name__ == '__main__':
    if sys.argv[1:2] == ['desk'] or (os.name == 'nt' and (len(sys.argv) == 1 or sys.argv[1] == 'monitor')):
        from .desk import main
        del sys.argv[1:2]
        main()
    elif sys.argv[1:2] == ['submit']:
        from .desk import dispatch
        raise SystemExit(dispatch(sys.argv[2:],wait=False))
    elif headed(sys.argv[1:]):
        from .desk import dispatch
        raise SystemExit(dispatch(sys.argv[1:]))
    elif len(sys.argv)>1 and sys.argv[1] in MICROSCOPY_TOOLS:
        project = Path(__file__).resolve().parents[2]
        # uv selects the microscopy environment from its lock. The current
        # interpreter belongs to the separate numeric study project.
        env = os.environ.copy()
        env.pop('VIRTUAL_ENV',None)
        raise SystemExit(subprocess.call(['uv','run','--project',str(project/'microscopy'),'--locked',
            'python','-X','utf8','-m',MICROSCOPY_TOOLS[sys.argv[1]],*sys.argv[2:]],cwd=project,env=env))
    elif sys.argv[1:2] == ['verify-release']:
        del sys.argv[1]
        runpy.run_path(str(Path(__file__).resolve().parents[2]/'scripts/verify_release.py'),
                       run_name='__main__')
    elif sys.argv[1:] == ['profile-journal']:
        from cProfile import Profile
        from pstats import Stats
        from .research_map import research
        with Profile() as profile:
            publication = research()
        print(f"Verified {len(publication['entries'])} journal entries")
        Stats(profile).strip_dirs().sort_stats('cumulative').print_stats(28)
    elif sys.argv[1:2] == ['test']:
        raise SystemExit(subprocess.call([sys.executable,'-X','utf8','-m','pytest',*sys.argv[2:]]))
    elif sys.argv[1:2] == ['cofi']:
        study = Path(__file__).resolve().parents[2]/'studies'/'cofi'
        if sys.argv[2:]==['lock']:
            raise SystemExit(subprocess.call(['uv','lock','--directory',str(study)]))
        raise SystemExit(subprocess.call(['uv','run','--directory',str(study),'--locked',
                                         'python','-X','utf8','study.py',*sys.argv[2:]]))
    elif sys.argv[1:2] == ['monitor']:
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
