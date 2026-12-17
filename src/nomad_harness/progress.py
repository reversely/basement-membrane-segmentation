"""Durable progress for foreground analyses outside the fit ledger."""
from contextlib import contextmanager
import json
import os
import time

from .supervision import lock_controller


def latest_event(path):
    """Only publish newline-terminated records, including during concurrent appends."""
    with path.open('rb') as stream:
        stream.seek(0,os.SEEK_END)
        end = stream.tell()
        window = 4096
        while True:
            stream.seek(max(0,end-window))
            rows = stream.read(end-stream.tell()).split(b'\n')
            if len(rows)>=3 or window>=end:
                return json.loads(rows[-2]) if len(rows)>1 else None
            window *= 2


@contextmanager
def progress(root, name, title, total):
    directory = root/'operations'
    directory.mkdir(exist_ok=True)
    with (directory/(name+'.lock')).open('a+b') as handle:
        lock_controller(handle)
        history = directory/(name+'.jsonl')
        if history.exists():
            with history.open('r+b') as stream:
                tail = stream.read()
                if not tail.endswith(b'\n'):
                    stream.truncate(tail.rfind(b'\n')+1)
        start = time.monotonic()
        cpu = time.process_time()
        state = dict(name=name,title=title,total=total,done=0,status='running',started=time.time(),
                     pid=os.getpid())

        def update(done, detail, **changes):
            state.update(done=done,detail=detail,updated=time.time(),seconds=time.monotonic()-start,
                         cpu_seconds=time.process_time()-cpu,**changes)
            with history.open('a',encoding='utf-8') as log:
                log.write(json.dumps(state,allow_nan=False)+'\n')
            print(f"{title} [{done}/{total}] {detail}",flush=True)

        update(0,'Starting')
        try:
            yield update
        except BaseException as exc:
            update(state['done'],str(exc) or type(exc).__name__,status='blocked')
            raise
        else:
            update(total,'Finished',status='complete')
