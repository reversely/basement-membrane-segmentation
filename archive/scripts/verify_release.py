"""Test the exact proposed Git commit in isolated native checkouts before a push."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import tomllib


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path(__file__).resolve().relative_to(ROOT).as_posix()
PLATFORMS = ('Windows','Ubuntu')


def utc():
    return datetime.now(timezone.utc).isoformat()


def git(*args, cwd=ROOT):
    return subprocess.check_output(['git',*args],cwd=cwd,encoding='utf-8').strip()


def environment():
    env = os.environ.copy()
    for name in ('PYTHONHOME','VIRTUAL_ENV','UV_PROJECT','UV_PROJECT_ENVIRONMENT','PYTEST_ADDOPTS',
                 'GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_OBJECT_DIRECTORY','GIT_ALTERNATE_OBJECT_DIRECTORIES'):
        env.pop(name,None)
    env.update(PYTHONPATH='src',PYTHONNOUSERSITE='1',PYTHONUTF8='1',PYTHONUNBUFFERED='1')
    return env


def installer_version():
    project = tomllib.loads((ROOT/'pyproject.toml').read_text(encoding='utf-8'))
    constraint = project['tool']['uv']['required-version']
    lines = (ROOT/'scripts/verify-installer.txt').read_text(encoding='utf-8').splitlines()
    requirements = [l.split()[0] for l in lines if l.strip() and not l.startswith(('#',' '))]
    if not constraint.startswith('==') or requirements!=['uv'+constraint]:
        raise ValueError('The runtime and hosted installer must pin the same uv build')
    return constraint[2:]


def locked_tests():
    """This command is shared by GitHub runners and both local checkouts."""
    env = environment()
    uv = shutil.which('uv',path=env.get('PATH'))
    if not uv and (Path.home()/'.local/bin/uv').is_file():
        uv = str(Path.home()/'.local/bin/uv')
    if not uv:
        raise RuntimeError('Install uv on this platform before verification')
    installed = subprocess.check_output([uv,'--version'],env=env,cwd=ROOT,encoding='utf-8').strip()
    print(installed,flush=True)
    if installed.split()[:2]!=['uv',installer_version()]:
        raise RuntimeError('Install the version in scripts/verify-installer.txt before verification')
    subprocess.run([uv,'run','--project','scripts/verification','--locked','--python','3.13',
                    'python','scripts/verification/check_workflows.py'],check=True,env=env,cwd=ROOT)
    subprocess.run([uv,'run','--locked','--python','3.13','--extra','encoder',
                    'python','scripts/check_names.py'],check=True,env=env,cwd=ROOT)
    subprocess.run([uv,'run','--locked','--python','3.13','--extra','encoder',
                    'python','-m','pytest','-q'],check=True,env=env,cwd=ROOT)


def local_worker(system,commit):
    if system=='Ubuntu':
        if sys.platform!='linux' or platform.freedesktop_os_release()['ID']!='ubuntu':
            raise RuntimeError('The Ubuntu job requires a native Ubuntu environment')
    elif sys.platform!='win32':
        raise RuntimeError('The Windows job requires native Windows')
    print(platform.platform(),flush=True)
    # Each checkout has its own index, environment and untracked space. Git
    # shares read-only objects with the source checkout for the life of this run.
    parent = Path.home()/'.cache/interplane/verify'
    parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=parent) as folder:
        checkout = Path(folder)/'repo'
        git('clone','--shared','--quiet','--no-checkout',str(ROOT),str(checkout))
        git('-c','core.longpaths=true','-c','core.autocrlf='+('true' if system=='Windows' else 'false'),
            'checkout','--quiet','--detach',commit,cwd=checkout)
        if git('rev-parse','HEAD',cwd=checkout)!=commit or git('status','--porcelain',cwd=checkout):
            raise ValueError('Verification checkout does not match the requested commit')
        print('Checked out',commit,'with no local products',flush=True)
        env = environment()
        subprocess.run([sys.executable,'scripts/check_docs.py'],cwd=checkout,env=env,check=True)
        subprocess.run([sys.executable,SCRIPT,'--ci'],cwd=checkout,env=env,check=True)
        if git('rev-parse','HEAD',cwd=checkout)!=commit or git('diff','--name-only','HEAD',cwd=checkout):
            raise ValueError('Verification changed tracked inputs')


def native(system,commit,folder,distro):
    command = [sys.executable]
    if system=='Ubuntu':
        command = ['wsl.exe',*(['--distribution',distro] if distro else []),'--exec','python3']
    started = utc()
    start = time.monotonic()
    with (folder/(system+'.log')).open('x',encoding='utf-8') as log:
        try:
            with subprocess.Popen([*command,SCRIPT,'--worker',system,commit],cwd=ROOT,env=environment(),
                                  stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                  encoding='utf-8',errors='replace') as process:
                for line in process.stdout:
                    log.write(line)
                    log.flush()
                    print('['+system+'] '+line,end='',flush=True)
                code = process.wait()
        except OSError as exc:
            print('['+system+']',exc,flush=True)
            log.write(str(exc))
            code = 1
    return dict(system=system,started=started,completed=utc(),elapsed_seconds=time.monotonic()-start,
                exit_code=code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--ci',action='store_true',help='Run the locked test suite in this checkout')
    mode.add_argument('--worker',nargs=2,help=argparse.SUPPRESS)
    mode.add_argument('--push',action='store_true',help='Push the verified main commit to origin/main')
    parser.add_argument('--distribution',default=os.environ.get('INTERPLANE_WSL_DISTRO'))
    args = parser.parse_args()
    if args.ci:
        locked_tests()
        return
    if args.worker:
        local_worker(*args.worker)
        return
    if sys.platform!='win32':
        parser.error('Use the Windows desktop and an Ubuntu WSL distribution for two-platform verification')
    if args.push and git('branch','--show-current')!='main':
        parser.error('Only local main can publish to origin/main')
    commit = git('rev-parse','--verify','HEAD^{commit}')
    path = ROOT/'.nomad/verification'/commit/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%fZ')
    path.mkdir(parents=True)
    print('Checking',commit,'in two independent checkouts.',flush=True)
    print('Logs and receipt in',path,flush=True)
    with ThreadPoolExecutor(max_workers=len(PLATFORMS)) as pool:
        checks = [pool.submit(native,name,commit,path,args.distribution) for name in PLATFORMS]
        rows = [job.result() for job in checks]
    passed = all(row['exit_code']==0 for row in rows)
    receipt = dict(commit=commit,tree=git('rev-parse',commit+'^{tree}'),checks=rows,passed=passed)
    (path/'result.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    for row in rows:
        print(row['system'],'passed' if row['exit_code']==0 else 'failed',
              f"in {row['elapsed_seconds']:.1f} seconds",flush=True)
    if not passed:
        raise SystemExit('Verification failed. No push was attempted.')
    if args.push:
        if git('rev-parse','HEAD')!=commit or git('branch','--show-current')!='main':
            raise SystemExit('The branch changed during verification. Check the new commit before publishing.')
        print('Publishing verified commit',commit,flush=True)
        subprocess.run(['git','push','origin',commit+':refs/heads/main'],cwd=ROOT,check=True)
        if git('ls-remote','--refs','origin','refs/heads/main').split()[0]!=commit:
            raise SystemExit('Remote main has moved since publication')
        print('Verified origin/main at',commit,flush=True)


if __name__=='__main__':
    main()
