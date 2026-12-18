"""Windows numeric worker in a capability-free AppContainer and a one-process job.

Only disposable copies of authorized inputs and the numeric runtime receive ACLs.
The caller keeps the original workspace and validation data outside the container.
"""
import ctypes as c
from ctypes import wintypes as w
from contextlib import contextmanager
import msvcrt
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import uuid

kernel = c.WinDLL('kernel32',use_last_error=True)
userenv = c.WinDLL('userenv',use_last_error=True)
security = c.WinDLL('advapi32',use_last_error=True)
P = c.c_void_p
SIZE = c.c_size_t


class Startup(c.Structure):
    _fields_ = [('cb',w.DWORD), ('reserved',P), ('desktop',P), ('title',P),
                ('x',w.DWORD),('y',w.DWORD),('cx',w.DWORD),('cy',w.DWORD),
                ('columns',w.DWORD),('rows',w.DWORD),('fill',w.DWORD),('flags',w.DWORD),
                ('show',w.WORD),('reserved2',w.WORD),('bytes',P),
                ('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE),('attributes',P)]


class Process(c.Structure):
    _fields_ = [('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]


class Capabilities(c.Structure):
    _fields_ = [('sid',P),('capabilities',P),('count',w.DWORD),('reserved',w.DWORD)]


class Limits(c.Structure):
    _fields_ = [('process_time',c.c_int64),('job_time',c.c_int64),('flags',w.DWORD),
                ('min_set',SIZE),('max_set',SIZE),('process_count',w.DWORD),
                ('affinity',SIZE),('priority',w.DWORD),('scheduling',w.DWORD)]


class ExtendedLimits(c.Structure):
    _fields_ = [('basic',Limits),('io',c.c_uint64*6),('process_memory',SIZE),
                ('job_memory',SIZE),('peak_process',SIZE),('peak_job',SIZE)]


def api(lib,name,result,*args):
    fn = getattr(lib,name)
    fn.argtypes,fn.restype = args,result
    return fn


make_profile = api(userenv,'CreateAppContainerProfile',w.LONG,w.LPCWSTR,w.LPCWSTR,w.LPCWSTR,
                   P,w.DWORD,c.POINTER(P))
drop_profile = api(userenv,'DeleteAppContainerProfile',w.LONG,w.LPCWSTR)
sid_string = api(security,'ConvertSidToStringSidW',w.BOOL,P,c.POINTER(w.LPWSTR))
free_sid = api(security,'FreeSid',P,P)
free = api(kernel,'LocalFree',P,P)
init = api(kernel,'InitializeProcThreadAttributeList',w.BOOL,P,w.DWORD,w.DWORD,c.POINTER(SIZE))
set_attr = api(kernel,'UpdateProcThreadAttribute',w.BOOL,P,w.DWORD,SIZE,P,SIZE,P,P)
clear = api(kernel,'DeleteProcThreadAttributeList',None,P)
create_job = api(kernel,'CreateJobObjectW',w.HANDLE,P,w.LPCWSTR)
limit_job = api(kernel,'SetInformationJobObject',w.BOOL,w.HANDLE,c.c_int,P,w.DWORD)
close = api(kernel,'CloseHandle',w.BOOL,w.HANDLE)
create = api(kernel,'CreateProcessW',w.BOOL,w.LPCWSTR,w.LPWSTR,P,P,w.BOOL,w.DWORD,P,w.LPCWSTR,
             c.POINTER(Startup),c.POINTER(Process))
wait = api(kernel,'WaitForSingleObject',w.DWORD,w.HANDLE,w.DWORD)
exit_code = api(kernel,'GetExitCodeProcess',w.BOOL,w.HANDLE,c.POINTER(w.DWORD))
process_times = api(kernel,'GetProcessTimes',w.BOOL,w.HANDLE,P,P,P,P)
kill_job = api(kernel,'TerminateJobObject',w.BOOL,w.HANDLE,w.UINT)
open_token = api(security,'OpenProcessToken',w.BOOL,w.HANDLE,w.DWORD,c.POINTER(w.HANDLE))
token_info = api(security,'GetTokenInformation',w.BOOL,w.HANDLE,c.c_int,P,w.DWORD,c.POINTER(w.DWORD))
equal_sid = api(security,'EqualSid',w.BOOL,P,P)
resume = api(kernel,'ResumeThread',w.DWORD,w.HANDLE)


def check(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


def verify_token(process,sid):
    """Refuse to execute a single worker instruction without a verified restricted token."""
    token = w.HANDLE()
    check(open_token(process,8,c.byref(token)))
    try:
        def query(kind):
            size = w.DWORD()
            token_info(token,kind,None,0,c.byref(size))
            value = c.create_string_buffer(size.value)
            check(token_info(token,kind,value,size,c.byref(size)))
            return value
        identity = query(31)
        if (w.DWORD.from_buffer(query(29)).value!=1 or w.DWORD.from_buffer(query(30)).value!=0
                or not equal_sid(P.from_buffer(identity),sid)):
            raise RuntimeError('Unexpected worker token or capabilities')
    finally:
        close(token)


@contextmanager
def identity():
    sid = P()
    name = 'nomad.numeric.'+uuid.uuid4().hex
    status = make_profile(name,name,'NOMAD numeric worker',None,0,c.byref(sid))
    if status<0:
        raise OSError(f'Unable to create AppContainer profile ({status})')
    text = w.LPWSTR()
    try:
        check(sid_string(sid,c.byref(text)))
        yield sid,text.value
    finally:
        if text:
            free(text)
        free_sid(sid)
        status = drop_profile(name)
        if status<0:
            raise OSError(f'Failed to remove numeric profile {name} ({status})')


def grant(directory,sid,access):
    tool = Path(os.environ['SystemRoot'])/'System32'/'icacls.exe'
    subprocess.run([str(tool),str(directory),'/grant',f'*{sid}:(OI)(CI)({access})'],
                   check=True,capture_output=True,timeout=60)


@contextmanager
def job_container():
    job = create_job(None,None)
    check(job)
    try:
        limits = ExtendedLimits()
        # Kill the worker on controller exit and forbid child processes.
        limits.basic.flags = 0x2000 | 0x8 | 0x100
        limits.basic.process_count = 1
        limits.process_memory = 8*1024**3
        check(limit_job(job,9,c.byref(limits),c.sizeof(limits)))
        yield job
    finally:
        close(job)


def execute(command,work,sid,env,timeout,log,limit):
    with job_container() as job, open(os.devnull,'rb') as stdin, log.open('wb') as out:
        handles = (w.HANDLE*2)(msvcrt.get_osfhandle(stdin.fileno()),msvcrt.get_osfhandle(out.fileno()))
        size = SIZE()
        init(None,3,0,c.byref(size))
        attrs = c.create_string_buffer(size.value)
        check(init(attrs,3,0,c.byref(size)))
        process = Process()
        try:
            caps = Capabilities(sid,None,0,0)
            jobs = (w.HANDLE*1)(job)
            for number, data in ((0x20009,caps),(0x20002,handles),(0x2000D,jobs)):
                check(set_attr(attrs,0,number,c.byref(data),c.sizeof(data),None,None))
            info = Startup(cb=c.sizeof(Startup),flags=0x100,stdin=handles[0],stdout=handles[1],
                           stderr=handles[1],attributes=c.addressof(attrs))
            cmd = c.create_unicode_buffer(subprocess.list2cmdline(command))
            block = c.create_unicode_buffer('\0'.join(f'{k}={v}' for k,v in sorted(env.items()))+'\0')
            for handle in handles:
                os.set_handle_inheritable(handle,True)
            check(create(command[0],cmd,None,None,True,0x80000|0x400|0x4,block,str(work),
                         c.byref(info),c.byref(process)))
        finally:
            for handle in handles:
                os.set_handle_inheritable(handle,False)
            clear(attrs)
        try:
            verify_token(process.process,sid)
            check(resume(process.thread)!=0xffffffff)
            until = time.monotonic()+timeout
            while True:
                state = wait(process.process,100)
                if state==0:
                    break
                if state!=258:
                    raise c.WinError(c.get_last_error())
                if time.monotonic()>=until or log.stat().st_size>limit:
                    check(kill_job(job,1))
                    wait(process.process,5000)
                    raise TimeoutError('Numeric worker exceeded time or log allowance')
            code = w.DWORD()
            check(exit_code(process.process,c.byref(code)))
            times = [c.c_uint64() for _ in range(4)]
            check(process_times(process.process,*(c.byref(v) for v in times)))
            return dict(returncode=code.value,cpu_seconds=(times[2].value+times[3].value)/10**7,
                        worker_seconds=(times[1].value-times[0].value)/10**7)
        finally:
            close(process.thread)
            close(process.process)


def runtime(directory):
    base = Path(sys.base_prefix)
    for path in [base/'python.exe',*base.glob('*.dll')]:
        shutil.copyfile(path,directory/path.name)
    ignore = shutil.ignore_patterns('__pycache__','*.pyc','test','tests','site-packages','idlelib')
    for folder in ('DLLs','Lib'):
        shutil.copytree(base/folder,directory/folder,ignore=ignore)
    packages = Path(sys.prefix)/'Lib'/'site-packages'
    target = directory/'Lib'/'site-packages'
    target.mkdir()
    for name in ('numpy','numpy.libs','scipy','scipy.libs','sklearn','joblib','threadpoolctl.py','cloudpickle',
                 '_pytest','pytest','iniconfig','packaging','pluggy','pygments','colorama','py.py'):
        source = packages/name
        if source.is_dir():
            shutil.copytree(source,target/name,ignore=ignore)
        else:
            shutil.copyfile(source,target/name)
    return directory/'python.exe'


def run(command,readonly,output,timeout,max_log_bytes):
    started = time.monotonic()
    if Path(command[0]).resolve()!=Path(sys.executable).resolve():
        raise ValueError('Only the locked Python runtime is supported')
    output = Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='nomad-numeric-') as temp, identity() as (sid,text):
        root = Path(temp)
        grant(root,text,'RX')
        work = root/'out'
        work.mkdir()
        grant(work,text,'M')
        executable = runtime(root)
        mounts = {}
        for i,source in enumerate(readonly):
            source = Path(source).resolve(strict=True)
            if any(p.is_symlink() or p.is_junction() for p in source.rglob('*')):
                raise ValueError('Input trees cannot contain links')
            destination = root/f'input{i}'
            if source.is_dir():
                shutil.copytree(source,destination)
            else:
                shutil.copyfile(source,destination)
            mounts[source] = destination

        def argument(value):
            value = str(value)
            if Path(value).is_absolute():
                path = Path(value).resolve()
                for original,copy in mounts.items():
                    if path.is_relative_to(original):
                        return str(copy/path.relative_to(original))
            return value

        args = [str(executable),'-I','-B',*map(argument,command[1:])]
        env = {k:os.environ[k] for k in ('SystemRoot','windir','ProgramData','ProgramFiles','SystemDrive')}
        env.update(PATH=str(root)+';'+os.environ['SystemRoot']+'\\System32',TEMP=str(work),TMP=str(work),
                   USERPROFILE=str(work),LOCALAPPDATA=str(work),APPDATA=str(work),
                   OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
        log = output/'worker.log'
        usage = execute(args,work,sid,env,timeout,log,max_log_bytes)
        if log.stat().st_size>max_log_bytes:
            raise ValueError('Excessive child output')
        for path in work.iterdir():
            if path.is_symlink() or path.is_junction() or path.stat().st_nlink!=1:
                raise ValueError('Worker returned a link')
            if path.is_file():
                if path.stat().st_size>64*1024**2 or (output/path.name).exists():
                    raise ValueError('Invalid output file')
                shutil.copyfile(path,output/path.name)
        usage['log'] = log.read_text(encoding='utf-8',errors='replace')
    return dict(**usage,wall_seconds=time.monotonic()-started)
