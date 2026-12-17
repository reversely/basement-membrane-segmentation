"""Finite scored research queue. One writer admits jobs. Paper and model turns never edit studies."""
from datetime import datetime
import json
from pathlib import Path
import time

from . import investigator, score_review
from .data import ROOT
from .supervision import lock_controller
from .trial_control import PUBLIC, digest, read, slug, stamp, write


PLANS = PUBLIC.parent/'cycles'
WORK = ROOT/'.nomad'/'cycles'
ALLOCATIONS = ('continuations','references','implementation','prompting','refinements',
               'spatial','specificity','objective-matrix','fusion-controls')
SCOPES = ('five','matrix','transfer',*ALLOCATIONS)


def pin(path,value):
    if path.exists():
        if digest(read(path))!=digest(value):
            raise ValueError('An immutable research record changed at '+str(path))
    else:
        write(path,value)


def eligible(plan,design,result,used):
    options = {}
    policy = plan['policy']
    if (not design['seed_offset'] and result['prediction_met'] and design['operator'] in policy['replicate']
            and used['fits']+design['limits']['max_fits']<=plan['limits']['additional_fits']):
        options['replicate'] = ('Repeat all arms, original controls and the same decision rule with an independent '
                                'training pixel draw. Decide if the result warrants the cost before combining.')
    if used['searches']<plan['limits']['searches']:
        options['research'] = ('Commission a focused Valency review addressing a distinct residual or failed '
                               'mechanism, then design a controlled intervention. Supply the public query.')
    options['close'] = ('Close this direction with the reason, including a condition to reopen it. '
                        'Separate insufficient evidence, falsification and diminishing returns.')
    return options


def validate_plan(name,plan):
    """Zero training allowance is explicit for comparisons of frozen models."""
    limits = plan['limits']
    seeds = plan['seeds']
    if (plan['id']!=name or not seeds or len(set(seeds))!=len(seeds)
            or any(type(value) is not int or value<(0 if key=='additional_fits' else 1)
                   for key,value in limits.items()) or limits['active_investigators']!=1):
        raise ValueError('Invalid finite research plan '+name)


class Cycle:
    def __init__(self,name):
        self.name = slug(name)
        self.public,self.local = PLANS/self.name,WORK/self.name
        self.local.mkdir(parents=True,exist_ok=True)
        self.plan = read(self.public/'plan.json')
        self.limits = self.plan['limits']
        seeds = self.plan['seeds']
        validate_plan(name,self.plan)
        self.file = self.local/'state.json'
        original = {t:digest(read(PUBLIC/slug(t)/'registration.json')) for t in seeds}
        self.identity = digest(dict(plan=self.plan,registrations=original))
        if self.file.exists():
            self.state = read(self.file)
            if self.state['identity']!=self.identity:
                raise ValueError('A running cycle cannot change plans')
        else:
            self.state = dict(id=name,identity=self.identity,started=stamp(),status='created',
                              trials=original,decisions={},attempts={},dispatches={},errors={},events=[],
                              used=dict(fits=0,searches=0,turns=0,output_tokens=0,input_tokens=0))
            self.log('opened',seeds=seeds)
        self.used = self.state['used']

    def save(self):
        write(self.file,self.state)

    def log(self,kind,**values):
        event = dict(at=stamp(),event=kind,**values)
        self.state['events'].append(event)
        self.save()
        print(event['at'][:19],kind,json.dumps(values,ensure_ascii=False)[:510],flush=True)

    def status(self,status,**values):
        self.state.update(status=status)
        self.log(status,**values)

    def recheck(self):
        """Replay the original signed packets without replenishing any allowance."""
        self.state.pop('publication_error',None)
        for scope in [self.state,*(self.state.get(name,{}) for name in SCOPES)]:
            for task in list(scope.get('errors',{})):
                if self.state['dispatches'].get(task,0)>=self.limits['dispatch_attempts']:
                    continue
                reason = scope['errors'].pop(task)
                self.log('recheck blocked transition',trial=task,previous=reason)

    def limits_ok(self):
        elapsed = (datetime.fromisoformat(stamp())-datetime.fromisoformat(self.state['started'])).total_seconds()
        return elapsed<self.limits['max_seconds']

    def turn(self,task,prompt,schema,validate,*,clarification=''):
        """Keep every leased packet immutable, including a correction after a rejected answer."""
        original = prompt
        if len(prompt)>self.limits['max_input_tokens']*3:
            raise ValueError('Packet exceeds the input allowance')
        attempts = self.state['attempts'].setdefault(task,[])
        # Recover any completed call before charging for or launching another.
        for lease in attempts:
            directory = self.local/'turns'/task/str(lease['attempt'])
            if lease['request']!=digest(dict(schema=schema,instructions=prompt)):
                raise ValueError('A leased request cannot change')
            if lease['status']=='rejected' and clarification:
                prompt = original+'\n'+clarification
            if lease['status'] in ('rejected','interrupted'):
                continue
            if not (directory/'response.json').is_file():
                lease.update(status='interrupted')
                self.log('lost turn',task=task,attempt=lease['attempt'])
                continue
            answer = read(directory/'response.json')
            if answer['status']=='returned' and answer['request']==lease['request']:
                try:
                    return self.accept(task,lease,answer,validate)
                except ValueError as error:
                    if clarification and (lease['status']=='accepted' or 'usage' not in lease or
                            digest(answer['response'])!=answer['response_digest'] or answer['usage']!=lease['usage']):
                        raise
                    lease.update(status='rejected',reason=str(error))
                    self.log('rejected',task=task,error=str(error))
                    if clarification:
                        prompt = original+'\n'+clarification
            else:
                lease.update(status='failed')
                self.log('failed lease',task=task)
        if len(prompt)>self.limits['max_input_tokens']*3:
            raise ValueError('Clarified packet exceeds the input allowance')
        if (len(attempts)>=self.limits['attempts_per_review'] or self.used['turns']>=self.limits['turns']
                or not self.limits_ok() or any(self.used[k]+self.limits['max_'+k]>self.limits[k]
                                             for k in ('input_tokens','output_tokens'))):
            raise RuntimeError('No remaining investigator allowance for '+task)
        required = digest(dict(schema=schema,instructions=prompt))
        lease = dict(attempt=len(attempts)+1,status='leased',request=required,started=stamp())
        attempts.append(lease)
        self.used['turns'] += 1
        for key in ('input_tokens','output_tokens'):
            self.used[key] += self.limits['max_'+key]
        self.state['agent'] = dict(task=task,started=lease['started'],attempt=lease['attempt'])
        self.log('leased',task=task,attempt=lease['attempt'])
        def observe(kind,properties):
            if kind in ('started','thread'):
                self.state['agent'].update(properties)
            self.log('agent '+kind,task=task,**properties)
        try:
            directory = self.local/'turns'/task/str(lease['attempt'])
            answer = investigator.review(directory,prompt,schema,self.limits,observe)
            return self.accept(task,lease,answer,validate)
        except Exception as error:
            lease.update(status='failed',reason=str(error)[:680])
            self.log('failed turn',task=task,reason=lease['reason'])
            raise
        finally:
            self.state.pop('agent',None)
            self.save()

    def accept(self,task,lease,answer,validate):
        if (answer['request']!=lease['request'] or digest(answer['response'])!=answer['response_digest']):
            raise ValueError('Unbound investigator answer')
        if 'usage' not in lease:
            lease['usage'] = answer['usage']
            for k in ('input_tokens','output_tokens'):
                self.used[k] += answer['usage'][k]-self.limits['max_'+k]
        validated = validate(answer['response'])
        lease.update(status='accepted',ended=answer['ended'],response_digest=answer['response_digest'])
        self.log('accepted',task=task,usage=lease['usage'])
        return answer,validated

    def review(self,name):
        plan,record = score_review.outcome(name)
        if record['registration']!=self.state['trials'][name]:
            raise ValueError('Unexpected release '+name)
        folder = self.public/'decisions'
        task = 'evaluate-'+name
        frozen = self.local/'packets'/(task+'.json')
        if frozen.exists():
            request = read(frozen)
        else:
            history = []
            for other,key in self.state['decisions'].items():
                d = read(folder/(other+'.json'))
                if digest(d)!=key:
                    raise ValueError('Prior decision changed')
                previous = read(PUBLIC/other/'design.json')
                if previous['search']==plan['design']['search']:
                    history.append(dict(thread=other,action=d['decision']['action'],
                                        rationale=d['decision']['rationale']))
            request = dict(history=history,options=eligible(self.plan,plan['design'],record['results'],self.used),
                           registration=record['registration'],outcome=record['result_digest'])
            pin(frozen,request)
        if request['outcome']!=record['result_digest'] or request['registration']!=record['registration']:
            raise ValueError('Score release changed after investigator assignment')
        packet,pointers = score_review.packet(name,request['history'],request['options'])
        answer,evidence = self.turn(task,score_review.request(packet),score_review.decision_schema(packet),
                                  lambda x:score_review.validate(packet,pointers,x))
        d = dict(trial=name,cycle=self.name,controller=self.identity,**request,
                 decision=answer['response'],evidence=evidence,
                 turn={k:answer[k] for k in ('started','ended','elapsed_seconds','usage','request','response_digest')})
        pin(folder/(name+'.json'),d)
        self.state['decisions'][name] = digest(d)
        self.log('decided',trial=name,action=d['decision']['action'],reason=d['decision']['rationale'])
        return d

    def ready(self):
        done = [(read(PUBLIC/n/'results.json')['completed'],n) for n in self.state['trials']
                if n not in self.state['decisions'] and (PUBLIC/n/'results.json').is_file()
                and n not in self.state['errors']]
        return [n for _,n in sorted(done)]


class Allocation(Cycle):
    """Named finite budget under the one controller lock, writer and investigator slot."""
    def __init__(self,cycle,scope,identity,limits):
        self.parent,self.name,self.scope = cycle,cycle.name,slug(scope)
        self.public,self.local = cycle.public,cycle.local/self.scope
        self.identity,self.limits = identity,limits
        if any(type(v) is not int or v<1 for v in limits.values()):
            raise ValueError('Invalid extension limits')
        self.state = cycle.state.setdefault(self.scope,dict(identity=identity,limits=limits,started=stamp(),
              entries={},errors={},attempts={},used=dict(searches=0,turns=0,input_tokens=0,output_tokens=0)))
        if self.state['identity']!=identity or self.state['limits']!=limits:
            raise ValueError('Cannot change a bound allocation')
        self.used = self.state['used']
        self.state.pop('agent',None)

    def limits_ok(self):
        return self.parent.limits_ok() and super().limits_ok()

    def synchronize(self):
        if 'agent' in self.state:
            self.parent.state['agent'] = dict(self.state['agent'],allocation=self.scope)
        elif self.parent.state.get('agent',{}).get('allocation')==self.scope:
            self.parent.state.pop('agent',None)

    def save(self):
        self.synchronize()
        self.parent.save()

    def log(self,kind,**values):
        self.synchronize()
        self.parent.log(kind,allocation=self.scope,**values)


def run(name,action):
    WORK.mkdir(parents=True,exist_ok=True)
    if action=='pause':
        directory = WORK/slug(name)
        if not (directory/'state.json').is_file():
            raise ValueError('Unknown cycle')
        (directory/'pause').touch()
        print('Admission paused at the next controller boundary. Active comparisons can finish.')
        return
    if action=='status':
        state = read(WORK/slug(name)/'state.json')
        print(json.dumps({k:v for k,v in state.items() if k!='events'},indent=2))
        return
    with (WORK/'controller.lock').open('a+b') as lock:
        lock_controller(lock)
        cycle = Cycle(name)
        try:
            resume = action=='resume'
            if resume:
                (cycle.local/'pause').unlink(missing_ok=True)
                cycle.recheck()
                action = 'run'
            cycle.status('running')
            if action=='review':
                ready = cycle.ready()
                if not ready:
                    raise ValueError('No completed and unreviewed comparisons')
                cycle.review(ready[0])
                cycle.status('reviewed')
            elif action=='run':
                from .cycle_runner import advance
                advance(cycle,resume=resume)
            else:
                raise ValueError('Unknown cycle operation')
        except BaseException as exc:
            cycle.status('blocked',reason=str(exc)[:650])
            raise
