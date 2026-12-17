"""Finite, registered exploratory comparisons. No writes to an adaptive search."""
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import time
import uuid

from .data import ROOT
from .encoder import sha256
from .ledger import Ledger
from .supervision import lock_controller
from .valency import AREAS, digest, slug, write


PUBLIC = AREAS.parent/'experiments'
PRIVATE = ROOT/'.nomad'/'trials'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def source(path):
    return digest(Path(path).read_text(encoding='utf-8'))


def files(path):
    return {p.relative_to(path).as_posix():sha256(p) for p in sorted(path.rglob('*')) if p.is_file()}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def bind(name, plan):
    directory = PUBLIC/slug(name)
    design = read(directory/'design.json')
    if (design['proposal']!=name or len(design['arms'])!=len(set(design['arms']))
            or not design['arms'] or design['limits']['max_attempts']<1):
        raise ValueError('Invalid trial identity, arms or attempts')
    area = AREAS/slug(design['area'])
    sources = []
    for folder in [area,*sorted((area/'rounds').glob('*'))]:
        if not (folder/'findings.json').is_file():
            continue
        findings = read(folder/'findings.json')
        for proposal in findings['proposals']:
            if proposal['id']!=name:
                continue
            selected = {p['id'] for p in read(folder/'screening.json') if p['status']=='included'}
            papers = {r['id']:r for r in findings['papers'] if r['id'] in selected}
            if not proposal['sources'] or set(proposal['sources'])-papers.keys():
                raise ValueError('Trial has no supporting review')
            sources.append(dict(proposal=digest(proposal),papers={p:digest(papers[p]) for p in proposal['sources']}))
    if len(sources)!=1:
        raise ValueError('Trial requires a unique, screened research proposal')
    return dict(design=design,review=sources[0],protocol=source(directory/'protocol.md'),
                controller=source(__file__),**plan)


class Trial:
    """One writer, one artifact directory per attempt, and one complete barrier per stage."""
    def __init__(self,name,registration):
        self.directory = PUBLIC/slug(name)
        self.registration = registration
        self.design = registration['design']
        self.name = name
        self.limits = self.design['limits']
        self.root = PRIVATE/name
        self.root.mkdir(parents=True,exist_ok=True)
        self.ledger = None
        self.replay = False

    def check(self,stage,completed,total):
        cpu,wall = self.cost()
        if cpu/3600>=self.limits['max_cpu_hours'] or wall>=self.limits['max_seconds']:
            raise RuntimeError('Trial resource limit reached before '+stage)
        if self.bytes_used()>self.limits['max_gb']*10**9:
            raise RuntimeError('Trial storage limit reached before '+stage)
        print(f'{self.name}    {stage}    {completed}/{total}    {wall:.1f} s elapsed',flush=True)

    def bytes_used(self):
        return sum(p.stat().st_size for p in self.root.rglob('*') if p.is_file())

    def cost(self):
        events = [json.loads(r[0]) for r in self.ledger.db.execute("SELECT detail FROM events WHERE kind='cost'")]
        return sum(e['cpu'] for e in events),sum(e['elapsed'] for e in events)

    def location(self,row):
        return self.root/'work'/row['key']/str(row['attempt'])

    def validated(self,row):
        if row['state']!='committed':
            raise ValueError('Incomplete comparison at '+row['key'])
        directory = self.location(row)
        record = directory/'receipt.json'
        receipt = json.loads(row['receipt'])
        if (sha256(record)!=row['artifact_hash'] or read(record)!=receipt
                or files(directory/'artifacts')!=receipt['products']
                or receipt['key']!=row['key'] or receipt['registration']!=digest(self.registration)):
            raise ValueError('Changed trial receipt or artifact '+row['key'])
        return directory/'artifacts',receipt['result']

    def stage(self, phase, jobs, worker):
        """Execute all arms, then expose verified artifacts together. The job order is deterministic."""
        slug(phase)
        if not jobs or len(set(jobs))!=len(jobs):
            raise ValueError('Missing or duplicated trial jobs')
        if phase=='fit' and len(jobs)>self.limits['max_fits']:
            raise ValueError('All paired fits must be reserved before dispatch')
        if not self.replay:
            for fold,method in sorted(jobs):
                if any(not k or '/' in k or '\\' in k or k in ('.','..') for k in (fold,method)):
                    raise ValueError('Invalid trial job key')
                self.ledger.enqueue(phase,self.design['search'],fold,method,self.design['seed_offset'])
        rows = self.ledger.rows(phase)
        if set(jobs)!={(r['fold'],r['method']) for r in rows} or len(rows)!=len(jobs):
            raise ValueError('A trial cannot change its registered job set')
        if not self.replay:
            while (row:=self.ledger.next_job(phase)) is not None:
                done = sum(r['state']=='committed' for r in self.ledger.rows(phase))
                self.check(phase,done,len(rows))
                token = uuid.uuid4().hex
                if not self.ledger.lease(row['key'],token):
                    raise RuntimeError('Lost trial lease')
                start, cpu = time.monotonic(),time.process_time()
                key,attempt = row['key'],row['attempt']+1
                print(f"  {row['fold']}    {row['method']}    attempt {attempt}",flush=True)
                try:
                    job = self.root/'work'/key/str(attempt)
                    out = job/'artifacts'
                    out.mkdir(parents=True,exist_ok=False)
                    value = worker(row['fold'],row['method'],out)
                    receipt = dict(key=key,attempt=attempt,registration=digest(self.registration),
                                   products=files(out),result=value)
                    write(job/'receipt.json',receipt)
                    if not self.ledger.commit(key,token,job/'receipt.json',receipt):
                        raise RuntimeError('Unrecognized or expired trial lease')
                except BaseException as error:
                    self.ledger.fail(key,token,str(error),self.limits['max_attempts'])
                    raise
                finally:
                    self.ledger.event('cost',dict(job=key,attempt=attempt,elapsed=time.monotonic()-start,
                                                  cpu=time.process_time()-cpu))
        values = {(r['fold'],r['method']):self.validated(r) for r in self.ledger.rows(phase)}
        if not self.replay:
            self.check(phase,len(values),len(jobs))
        return values

    def perform(self, action, pipeline):
        with (self.root/'controller.lock').open('a+b') as handle:
            lock_controller(handle)
            path = self.directory/'registration.json'
            output = self.directory/'results.json'
            identity = digest(self.registration)
            if action=='register':
                if path.exists() and digest(read(path))!=identity:
                    raise ValueError('The registered trial is immutable')
                if not path.exists():
                    write(path,self.registration)
                print('Registered',self.name,identity,flush=True)
                return
            if action not in ('execute','replay') or digest(read(path))!=identity:
                raise ValueError('Register an unchanged protocol before execution')
            self.replay = action=='replay'
            if self.replay and not (output.is_file() and (self.root/'ledger.sqlite').is_file()):
                raise ValueError('Replay requires a completed trial')
            if not self.replay and not output.exists():
                required = self.limits['max_gb']*10**9-self.bytes_used()
                if shutil.disk_usage(self.root).free<required:
                    raise RuntimeError('Not enough free space for the full comparison')
            self.ledger = Ledger(self.root/'ledger.sqlite')
            try:
                self.ledger.init(self.name,self.registration)
                if not self.replay:
                    self.ledger.recover(0,self.limits['max_attempts'])
                    self.ledger.set_state('running')
                results = pipeline(self)
                fingerprint = digest(results)
                if output.is_file():
                    prior = read(output)
                    if (prior['registration']!=identity or prior['result_digest']!=fingerprint
                            or digest(prior['results'])!=fingerprint):
                        raise ValueError('Published result does not reproduce from sealed artifacts')
                elif not self.replay:
                    cpu,wall = self.cost()
                    cost = dict(cpu_seconds=cpu,elapsed_seconds=wall,storage=self.bytes_used(),
                                attempts=sum(r['attempt'] for r in self.ledger.rows()),jobs=self.ledger.counts())
                    write(output,dict(registration=identity,completed=stamp(),cost=cost,
                                      result_digest=fingerprint,results=results))
                if not self.replay:
                    self.ledger.set_state('complete')
                print('Verified' if self.replay else 'Complete',self.name,fingerprint,flush=True)
            except BaseException as error:
                if not self.replay:
                    self.ledger.set_state('blocked',str(error))
                raise
            finally:
                self.ledger.close()
