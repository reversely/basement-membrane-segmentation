"""Read-only, distribution-verified PyTorch dependencies for the existing isolated numeric runner."""
import base64
from contextlib import contextmanager, ExitStack
from functools import lru_cache
import hashlib
import importlib.metadata
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time

from .isolation import run_numeric
from .trial_control import digest


PACKAGES = ('torch','networkx','typing-extensions','sympy','mpmath','filelock','fsspec','jinja2','markupsafe')


@lru_cache(maxsize=1)
def manifests():
    records = {}
    for name in PACKAGES:
        distribution = importlib.metadata.distribution(name)
        selected = {}
        for f in distribution.files:
            # The admission contract has no compiler, custom C++ extension or package test runner.
            if ('..' in f.parts or f.suffix=='.pyc' or f.name=='RECORD' or 'tests' in f.parts
                    or f.parts[:2]==('torch','include')):
                continue
            if f.is_absolute() or not f.hash or f.hash.mode!='sha256':
                raise ValueError('Unverified runtime file '+str(f))
            selected[f.as_posix()] = f.hash.value
        if not selected:
            raise ValueError('Missing installed files for '+name)
        records[name] = dict(version=distribution.version,files=selected)
    return records


def identity():
    return {k:dict(version=v['version'],manifest=digest(v['files'])) for k,v in manifests().items()}


def materialize(folder):
    """Copy just the declared runtime, validating every byte against the pinned installation."""
    for name,record in manifests().items():
        distribution = importlib.metadata.distribution(name)
        for filename,h in record['files'].items():
            src = Path(distribution.locate_file(filename))
            target = folder/filename
            if src.is_symlink() or not src.is_file():
                raise ValueError('Unexpected runtime module '+filename)
            target.parent.mkdir(parents=True,exist_ok=True)
            check = hashlib.sha256()
            with src.open('rb') as f,target.open('xb') as out:
                while chunk:=f.read(1024**2):
                    check.update(chunk)
                    out.write(chunk)
            if base64.urlsafe_b64encode(check.digest()).decode().rstrip('=')!=h:
                raise ValueError('Runtime digest mismatch for '+filename)


@contextmanager
def provision(count):
    """One immutable runtime, one capability-free profile and fresh data directory per process."""
    if type(count)!=int or count<1:
        raise ValueError('Require a finite, positive number of isolated calls')
    with ExitStack() as stack:
        root = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='nomad-tensor-')))
        packages = root/'dependencies'
        if os.name=='nt':
            from . import windows_numeric as windows
            profiles = [stack.enter_context(windows.identity()) for _ in range(count)]
            # Only these identities can read the private runtime. They cannot modify it or see other jobs.
            for _,sid in profiles:
                windows.grant(root,sid,'RX')
            executable = windows.runtime(root)
        materialize(packages)
        remaining = count
        def invoke(bundle,inputs,output,action,timeout):
            nonlocal remaining
            if remaining<=0:
                raise RuntimeError('No remaining isolated calls')
            remaining -= 1
            if os.name=='nt':
                receipt = run_windows(executable,packages,profiles[remaining],bundle,inputs,output,action,timeout)
            else:
                args = [sys.executable,bundle/'worker.py',action,packages,inputs]
                receipt = run_numeric(args,[bundle,packages,inputs],output,timeout=timeout)
            if receipt['returncode']:
                raise RuntimeError(f"Isolated {action} failed ({receipt['returncode']}) "+receipt['log'][-1800:])
            return {k:v for k,v in receipt.items() if k.endswith('_seconds')}
        yield invoke


def run_windows(executable,packages,profile,bundle,inputs,output,action,timeout):
    from . import windows_numeric as windows
    start = time.monotonic()
    sid,text = profile
    output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix='nomad-local-') as temp:
        root = Path(temp)
        windows.grant(root,text,'RX')
        for folder,name in ((bundle,'source'),(inputs,'inputs')):
            if (not folder.is_dir() or any(p.is_symlink() or p.is_junction() for p in (folder,*folder.rglob('*')))):
                raise ValueError('Invalid numeric grant')
            shutil.copytree(folder,root/name)
        work = root/'out'
        work.mkdir()
        windows.grant(work,text,'M')
        env = {k:os.environ[k] for k in ('SystemRoot','windir','ProgramData','ProgramFiles','SystemDrive')}
        env.update(PATH=str(executable.parent)+';'+os.environ['SystemRoot']+'\\System32',
                   TEMP=str(work),TMP=str(work),USERPROFILE=str(work),LOCALAPPDATA=str(work),APPDATA=str(work),
                   OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
        cmd = [str(executable),'-I','-B',str(root/'source/worker.py'),action,str(packages),str(root/'inputs')]
        log = output/'worker.log'
        usage = windows.execute(cmd,work,sid,env,timeout,log,1024**2)
        if log.stat().st_size>1024**2:
            raise ValueError('Excessive worker log')
        for path in work.iterdir():
            if path.is_symlink() or path.is_junction() or path.stat().st_nlink!=1:
                raise ValueError('Unexpected link in isolated output')
            if path.is_file():
                if path.stat().st_size>8*1024**2 or (output/path.name).exists():
                    raise ValueError('Excessive or overlapping numeric output')
                shutil.copyfile(path,output/path.name)
        usage['log'] = log.read_text(encoding='utf-8',errors='replace')
    return dict(**usage,wall_seconds=time.monotonic()-start)
