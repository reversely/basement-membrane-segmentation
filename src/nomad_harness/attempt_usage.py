"""Keep sampled lower bounds for attempts that never reach their final timing event."""
from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
import threading
import time

import psutil

from .ledger import canonical, digest_bytes


def location(root,key,attempt):
    return root/'usage'/(digest_bytes(canonical([key,attempt]).encode())+'.json')


def process_cpu(process):
    values = process.cpu_times()
    return values.user+values.system


class Observation:
    """Only current process deltas and its private descendants. Never charge downtime."""
    def __init__(self,root):
        self.root = root
        self.process = psutil.Process()
        self.current = None

    def sample(self):
        path = self.root/'ledger.sqlite'
        if not path.is_file():
            return
        db = sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=.3)
        try:
            row = db.execute("""SELECT manifest_hash,key,attempt,leased_at FROM study,jobs
                WHERE jobs.state='leased'""").fetchone()
        finally:
            db.close()
        if not row or row[3]<self.process.create_time():
            return
        identity,key,attempt,started = row
        cpu = process_cpu(self.process)
        if row!=self.current:
            self.current = row
            self.start_cpu = cpu
            self.children = {}
        for p in self.process.children(recursive=True):
            try:
                if p.create_time()>=started:
                    self.children[p.pid,p.create_time()] = process_cpu(p)
            except (psutil.NoSuchProcess,psutil.AccessDenied):
                continue
        observed = time.time()
        target = location(self.root,key,attempt)
        target.parent.mkdir(exist_ok=True)
        staged = target.with_suffix('.pending')
        data = dict(identity=identity,job=key,attempt=attempt,started=started,observed=observed,
                    elapsed=max(0.,observed-started),cpu=cpu-self.start_cpu,child_cpu=sum(self.children.values()))
        staged.write_text(canonical(data),encoding='utf-8')
        staged.replace(target)

    def watch(self,stop):
        warned = False
        while not stop.wait(2.):
            try:
                self.sample()
            except (OSError,sqlite3.Error,psutil.Error) as error:
                if not warned:
                    print('Attempt timing unavailable:',error,flush=True)
                    warned = True


@contextmanager
def observe(root):
    """Run beside the trial without changing the scientific ledger or sealed artifacts."""
    stop = threading.Event()
    thread = threading.Thread(target=Observation(Path(root)).watch,args=(stop,),name='attempt-usage')
    thread.start()
    try:
        yield
    finally:
        stop.set()
        thread.join()


def totals(db,root,identity):
    """Final events supersede samples, including child CPU already reported independently."""
    final = {}
    isolated = []
    for at,kind,detail in db.execute("SELECT at,kind,detail FROM events WHERE kind IN ('cost','isolated_cpu')"):
        row = json.loads(detail)
        if kind=='isolated_cpu':
            isolated.append((at,row['cpu']))
        else:
            k = row['job'],row['attempt']
            if k in final:
                raise ValueError('Duplicate final attempt cost')
            final[k] = row
    cpu = sum(v['cpu'] for v in final.values())+sum(c for _,c in isolated)
    elapsed = sum(v['elapsed'] for v in final.values())
    partial = missing = 0
    sampled_cpu = sampled_seconds = 0.
    for key,state,number in db.execute("SELECT key,state,attempt FROM jobs WHERE attempt>0"):
        for i in range(1,number+1):
            if (key,i) in final:
                continue
            active = i==number and state=='leased'
            file = location(root,key,i)
            if not file.exists():
                missing += int(not active)
                continue
            v = json.loads(file.read_text(encoding='utf-8'))
            if (v['identity']!=identity or v['job']!=key or v['attempt']!=i
                    or v['elapsed']<0 or v['cpu']<0 or v['child_cpu']<0):
                raise ValueError('Unbound usage sample')
            # If the child finished after our last observation, the parent's final event may still be absent.
            next_lease = db.execute("SELECT min(at) FROM events WHERE at>=? AND kind IN "
                "('job_failure','committed')",(v['started'],)).fetchone()[0]
            known = sum(z for at,z in isolated if at>=v['started'] and (not next_lease or at<=next_lease))
            sampled_cpu += v['cpu']+max(0.,v['child_cpu']-known)
            sampled_seconds += v['elapsed']
            partial += int(not active)
    return dict(cpu_seconds=cpu+sampled_cpu,elapsed_seconds=elapsed+sampled_seconds,
                cost_coverage=dict(final=len(final),partial=partial,missing=missing,
                                   sampled_cpu_seconds=sampled_cpu,sampled_elapsed_seconds=sampled_seconds))
