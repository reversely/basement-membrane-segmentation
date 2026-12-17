const $ = id => document.getElementById(id);
const journal = location.pathname === '/journal';
const create = (tag,text,cls) => {
  const n = document.createElement(tag);
  if (text !== undefined) n.textContent = text;
  if (cls) n.className = cls;
  return n;
};
function link(label,url) {
  const a = create('a',label);
  a.href = url;
  return a;
}
const inspect = id => '/monitor?run='+encodeURIComponent(id);
const mean = values => values.reduce((a,b)=>a+b,0)/values.length;
const percent = x => x == null ? 'Unavailable' : (100*x).toFixed(2)+'%';
const clock = timestamp => new Date(timestamp*1000).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
let previousJournal='', previousActivity='', previousAgents='', entries=[], archive, topics={};
$('overview').hidden=journal;
$('journal').hidden=!journal;
document.querySelector('nav a[href="'+location.pathname+'"]').setAttribute('aria-current','page');
if(journal) document.title='Research worklog · Basement Membrane Research';

function changes(value,suffix=' pp'){
  return value==null?'Unavailable':(value>0?'+':'')+(100*value).toFixed(2)+suffix;
}
function topicURL(t){
  return '/research?'+new URLSearchParams({area:t.area,thread:t.id});
}
function tags(item){
  const box=create('div',undefined,'entry-tags');
  if(!journal)box.append(create('span',item.stage,'stage'));
  for(const id of item.threads){
    const t=topics[id];
    const tag=link(t.title,journal?'/journal?'+new URLSearchParams({thread:id}):topicURL(t));
    if(journal)tag.onclick=event=>{
      if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey)return;
      event.preventDefault();
      chooseThread(id);
    };
    box.append(tag);
  }
  return box;
}
function option(id,label){
  const o=create('option',label);
  o.value=id;
  return o;
}
function readJournal(data){
  const {areas,comparison}=data;
  const ids=data.runs.map(r=>r.id);
  const signature=JSON.stringify([data.entries,ids,areas,comparison]);
  if(signature===previousJournal)return;
  previousJournal=signature;
  entries=data.entries;
  topics=Object.fromEntries(areas.flatMap(a=>a.threads.map(t=>[t.id,{...t,area:a.id}])));
  if(!journal){
    const headline=create('div');
    headline.append(create('h3','Fixed W+E overlap comparison'),
      create('div',percent(comparison.parent.dice)+' → '+percent(comparison.candidate.dice),'big'),
      create('strong',changes(comparison.delta.dice)+' Dice · '+changes(comparison.relative,'%')+' relative'));
    const description=create('div');
    const changesByMetric=create('dl',undefined,'metric-diffs');
    for(const metric of ['precision','recall']){
      changesByMetric.append(create('dt',metric==='precision'?'Precision':'Recall'),create('dd',changes(comparison.delta[metric])));
    }
    const losses=Object.entries(comparison.regions).filter(([,row])=>row.delta?.dice<0);
    description.append(changesByMetric,
      create('p',comparison.wins+' of '+Object.keys(comparison.regions).length+' regions improved'+
        (losses.length?' · '+losses.map(([id,row])=>id+' '+changes(row.delta.dice)+' Dice').join(' · '):'')),
      link('Field differences and masks',topicURL(topics.overlap)+'#fields'));
    $('effectOverview').replaceChildren(headline,description);
    $('areaCards').replaceChildren(...areas.map(a=>{
      const section=create('section',undefined,'thread-group');
      const heading=create('h3'), list=create('ul');
      heading.append(link(a.title,topicURL(topics[a.lead])));
      for(const thread of a.threads){
        const row=create('li');
        row.append(link(thread.title,topicURL(topics[thread.id])),stateLabel(thread.status));
        list.append(row);
      }
      section.append(heading,list);
      return section;
    }));
    $('updates').replaceChildren(...entries.slice(-3).map(item=>{
      const card=create('article',undefined,'card');
      const heading=create('h3');
      heading.append(link(item.title,'/journal#'+item.slug));
      card.append(heading,create('small',item.date),tags(item));
      return card;
    }));
  }else{
    const opened=new Set([...document.querySelectorAll('details[open]')].map(d=>d.id));
    const chosen=$('topic').value||new URLSearchParams(location.search).get('thread');
    const stage=$('stage').value;
    $('topic').replaceChildren(option('','All hypotheses'));
    $('worklogIndex').replaceChildren(...areas.map(a=>{
      const section=create('section');
      const group=create('optgroup');
      group.label=a.title;
      const heading=create('h2');
      heading.append(link(a.title,'/research?area='+a.id));
      section.append(heading);
      for(const thread of a.threads){
        const b=create('button');
        b.dataset.thread=thread.id;
        b.append(create('span',thread.title),create('small',thread.entries.length+' · '+thread.status));
        b.onclick=()=>chooseThread(thread.id);
        group.append(option(thread.id,thread.title));
        section.append(b);
      }
      $('topic').append(group);
      return section;
    }));
    $('stage').replaceChildren(option('','All stages'),...[...new Set(entries.map(e=>e.stage))].sort().map(s=>option(s,s)));
    if(chosen in topics)$('topic').value=chosen;
    $('stage').value=stage;
    $('entries').replaceChildren(...entries.map(item=>{
      const panel=create('details'),summary=create('summary');
      panel.id=item.slug;
      const meta=create('span',undefined,'entry-meta');
      meta.append(create('span',item.date),create('span',item.stage,'stage'));
      summary.append(create('span',item.title,'entry-title'),meta);
      const body=create('div',undefined,'entry-body');
      body.append(tags(item));
      for(const block of item.blocks){
        const title=block.startsWith('### ');
        body.append(create(title?'h3':'p',title?block.slice(4):block));
      }
      const actions=create('div',undefined,'entry-actions');
      const permalink=link('Entry link','/journal#'+item.slug);
      permalink.setAttribute('aria-label','Entry link for '+item.title);
      actions.append(permalink);
      for(const id of item.runs)if(ids.includes(id))actions.append(link('Inspect '+id+' →',inspect(id)));
      body.append(actions);
      panel.append(summary,body);
      panel.open=opened.has(panel.id)||location.hash==='#'+panel.id;
      return panel;
    }));
    filter();
    if(location.hash)showEntry();
    else if(chosen&&!opened.size)openFirstEntry();
  }
}
function openFirstEntry(){
  const first=$('entries').querySelector('details:not([hidden])');
  if(first)first.open=true;
}
function chooseThread(id){
  $('topic').value=id;
  $('stage').value='';
  $('filter').value='';
  choose();
}
function showEntry(){
  $('entries').querySelector('.linked-entry')?.classList.remove('linked-entry');
  const entry=document.getElementById(location.hash.slice(1));
  if(entry?.parentElement!==$('entries'))return;
  if(entry.hidden){
    $('topic').value='';
    $('stage').value='';
    $('filter').value='';
    filter();
  }
  entry.classList.add('linked-entry');
  entry.open=true;
  entry.scrollIntoView();
}
function choose(){
  const url=new URL(location.href);
  url.hash='';
  if($('topic').value)url.searchParams.set('thread',$('topic').value);
  else url.searchParams.delete('thread');
  history.replaceState({},'',url);
  showEntry();
  filter();
  if($('topic').value)openFirstEntry();
  $('entryTools').scrollIntoView({behavior:'smooth'});
}
function filter(){
  const query=$('filter').value.toLowerCase().trim();
  const topic=topics[$('topic').value], stage=$('stage').value;
  $('selectedTopic').replaceChildren(topic?link(topic.title+' · Controls and findings →',topicURL(topic)):
    create('strong','All threads · Chronological order'));
  for(const button of $('worklogIndex').querySelectorAll('button')){
    button.setAttribute('aria-pressed',button.dataset.thread===topic?.id);
  }
  let count=0;
  for(const [i,entry] of [...$('entries').children].entries()){
    entry.hidden=(topic&&!entries[i].threads.includes(topic.id))||(stage&&entries[i].stage!==stage)||
      !entry.textContent.toLowerCase().includes(query);
    if(!entry.hidden)count++;
  }
  $('total').textContent=count+' of '+entries.length+' entries';
  updateExpand();
}
if(journal)window.addEventListener('hashchange',showEntry);
$('filter').oninput=filter;
$('topic').onchange=choose;
$('stage').onchange=filter;
$('clear').onclick=()=>{$('topic').value='';$('stage').value='';$('filter').value='';choose();};
function updateExpand(){
  const visible=$('entries').querySelectorAll('details:not([hidden])');
  $('expand').disabled=!visible.length;
  $('expand').textContent=visible.length&&[...visible].every(entry=>entry.open)?'Collapse all':'Expand all';
  return visible;
}
$('entries').addEventListener('toggle',updateExpand,true);
$('expand').onclick=()=>{
  const visible=updateExpand(), opening=$('expand').textContent==='Expand all';
  for(const entry of visible)entry.open=opening;
  updateExpand();
};
function values(metric){
  const rows={};
  for(const [key,fields] of Object.entries(archive.fields)){
    const method=key.split('/')[3];
    const points=Object.values(fields).map(f=>f[metric]);
    (rows[method]??=[]).push(points.every(Number.isFinite)?mean(points):null);
  }
  return Object.entries(rows).map(([method,scores])=>[method,
    scores.length===Object.keys(archive.regions).length&&scores.every(Number.isFinite)?mean(scores):null]);
}
function chart(){
  if(!archive)return;
  const [winner,score]=values('dice').filter(([,x])=>x!=null).sort((a,b)=>b[1]-a[1])[0];
  $('best').textContent=percent(score);
  $('baseline').textContent=winner+' led '+archive.id+' across '+Object.keys(archive.regions).length+' held-out regions.';
  $('chart').replaceChildren(...values($('metric').value).sort((a,b)=>a[0].localeCompare(b[0])).map(([method,x])=>{
    const row=create('div',undefined,'bar'),track=create('div'),bar=create('i');
    bar.style.width=(x==null?0:x*100)+'%';
    track.append(bar);
    row.append(create('strong',method),track,create('span',percent(x)));
    return row;
  }));
}
$('metric').onchange=chart;
function stateLabel(state){
  const key=state.toLowerCase().replaceAll(' ','-');
  return create('span',state.replace(/^./,c=>c.toUpperCase()),'task-state '+key);
}
async function refreshAgentActivity(){
  let activity;
  try{
    const response=await fetch('/api/agent-activity',{cache:'no-store'});
    if(response.ok)activity=await response.json();
  }catch{}
  const {available=false,agents=[]}=activity||{};
  const signature=JSON.stringify([available,agents.map(({seen,...agent})=>agent)]);
  if(signature===previousAgents)return;
  previousAgents=signature;
  const active=agents.filter(agent=>agent.state==='active');
  const recent=agents.filter(agent=>agent.state!=='active');
  const count=active.length;
  const summary=available?(count?count+' active Codex '+(count===1?'turn':'turns'):'No active Codex turns'):
    'Agent activity is unavailable on this host.';
  if($('agentSummary').textContent!==summary)$('agentSummary').textContent=summary;
  const rowFor=agent=>{
    const row=create('article',undefined,'agent-row'), identity=create('div'), state=create('div');
    identity.append(create('strong',agent.name+(agent.role?' · '+agent.role:'')),
      create('small',agent.parent?'Worker for '+agent.parent:agent.kind==='worker'?'Research worker':'Workspace session'));
    state.append(stateLabel(agent.state),create('small',agent.state==='active'?'Started '+clock(agent.changed):
      agent.state==='unconfirmed'?'Last activity '+clock(agent.seen):clock(agent.changed)));
    row.append(identity,state);
    return row;
  };
  $('agentActivity').hidden=!count;
  $('agentActivity').replaceChildren(...active.map(rowFor));
  $('agentHistory').hidden=!recent.length;
  $('agentHistory').querySelector('summary').textContent='Recent agent turns · '+recent.length;
  $('agentHistoryRows').replaceChildren(...recent.map(rowFor));
}
function meter(label,done,total){
  const row=create('div',undefined,'phase-meter');
  row.append(create('span',label),create('strong',total?done+' / '+total:'Pending'));
  if(total){
    const bar=create('progress');
    bar.max=total;bar.value=done;bar.setAttribute('aria-label',label);
    row.append(bar);
  }
  return row;
}
function renderActivity({runs,trials=[],commands=[]}){
  const trialStates=trials.map(({id,status,current,stages,reason,updated})=>[id,status,current,stages,reason,updated]);
  const commandStates=commands.map(({id,status,label})=>[id,status,label]);
  const signature=JSON.stringify([runs,trialStates,commandStates]);
  if(signature===previousActivity)return;
  previousActivity=signature;
  const active=state=>state==='running'||state==='starting';
  const liveRuns=runs.filter(r=>r.state==='running'||r.active.length||r.operations?.some(item=>active(item.status)));
  const liveTrials=trials.filter(t=>active(t.status));
  const trialIds=new Set(trials.map(t=>t.id));
  const liveCommands=commands.filter(c=>active(c.status)&&!trialIds.has(c.trial_id));
  const inspected=liveRuns.at(-1)||runs.at(-1);
  $('currentLink').href=inspected?inspect(inspected.id):'/monitor';
  const leased=runs.reduce((sum,run)=>sum+run.active.length,0);
  const state=liveRuns.length||liveTrials.length||liveCommands.length?'Work in progress':'No active jobs reported';
  const count=(total,label)=>total+' '+label+(total===1?'':'s');
  const summary=[state,count(liveTrials.length,'running trial'),count(leased,'leased run job'),
    count(liveCommands.length,'other workspace command')].join(' · ');
  if($('activitySummary').textContent!==summary)$('activitySummary').textContent=summary;
  const rows=[];
  const priority={running:0,starting:0,blocked:1,failed:1};
  const ordered=trials.filter(t=>t.status!=='complete')
    .sort((a,b)=>(priority[a.status]??2)-(priority[b.status]??2)||b.updated-a.updated);
  for(const trial of ordered){
    const topic=topics[trial.id], heading=create('h3');
    const name=topic?.title||trial.id.replaceAll('-',' ');
    heading.append(topic?link(name,topicURL(topic)):name);
    const summary=create('div'), progress=create('div',undefined,'task-meters');
    summary.append(heading,stateLabel(trial.status));
    if(trial.current){
      const {phase,fold,method}=trial.current;
      summary.append(create('p',[phase,fold,method].filter(Boolean).join(' · ')));
    }
    if(trial.reason)summary.append(create('p',trial.reason));
    const stages=trial.stages||[];
    const current=stages.find(step=>step.phase===trial.current?.phase)||stages.at(-1);
    if(current){
      progress.append(meter(current.phase,current.done,current.total));
      if(current.blocked)progress.append(create('small',current.blocked+' blocked in '+current.phase));
    }
    const otherStages=stages.filter(step=>step!==current);
    if(otherStages.length)progress.append(create('small',otherStages.map(step=>step.phase+' '+step.done+'/'+step.total+
      (step.blocked?' ('+step.blocked+' blocked)':'')).join(' · ')));
    const row=create('article',undefined,'activity-row');
    row.append(summary,progress);
    rows.push(row);
  }
  for(const run of liveRuns){
    const row=create('article',undefined,'activity-row'), summary=create('div'), progress=create('div',undefined,'task-meters');
    const heading=create('h3');
    heading.append(link(run.id,inspect(run.id)));
    summary.append(heading,stateLabel(run.state==='complete'?'Analyzing':run.state));
    if(run.active.length)summary.append(create('p',run.active.length+' leased jobs'));
    const total=Object.values(run.counts).reduce((sum,count)=>sum+count,0);
    progress.append(meter('Committed jobs',run.counts.committed||0,total));
    for(const task of (run.operations||[]).filter(item=>active(item.status))){
      progress.append(meter(task.title,task.done,task.total));
    }
    row.append(summary,progress);
    rows.push(row);
  }
  for(const command of liveCommands){
    const row=create('article',undefined,'activity-row');
    row.append(create('h3',command.label),stateLabel(command.status));
    rows.push(row);
  }
  $('live').replaceChildren(...rows);
  $('live').hidden=!rows.length;
  const outcomes=trials.filter(t=>t.status==='complete'&&topics[t.id]).sort((a,b)=>b.updated-a.updated);
  $('trialOutcomes').hidden=!outcomes.length;
  $('trialOutcomes').replaceChildren(...outcomes.map(trial=>{
    const topic=topics[trial.id], row=create('div',undefined,'run');
    row.append(link(topic.title+' · Measured outcomes',topicURL(topic)),stateLabel(topic.status));
    return row;
  }));
  $('runs').replaceChildren(...runs.map(run=>{
    const row=create('div',undefined,'run');
    row.append(link(run.id,inspect(run.id)),create('span',run.scope.replaceAll('-',' ')),
      create('small',(run.counts.committed||0)+' committed jobs'),stateLabel(
        run.state==='complete'&&run.scope==='development'?'Development fits complete':run.state));
    return row;
  }));
  if(!runs.length)$('runs').textContent='No local run ledgers available.';
  const finishedAnalyses=[
    ...trials.filter(t=>t.status==='complete').map(t=>({...t,title:topics[t.id]?.title||t.id.replaceAll('-',' '),topic:topics[t.id]})),
    ...runs.flatMap(run=>(run.operations||[]).filter(item=>!active(item.status)).map(item=>({...item,run:run.id})))
  ].sort((a,b)=>b.updated-a.updated);
  $('analysisHistory').hidden=!finishedAnalyses.length;
  $('analyses').replaceChildren(...finishedAnalyses.map(item=>{
    const row=create('div',undefined,'run');
    row.append(item.topic?link(item.title,topicURL(item.topic)):create('span',item.title));
    if(item.run)row.append(link(item.run,inspect(item.run)));
    row.append(stateLabel(item.status));
    if(item.status==='blocked'||item.status==='failed')row.append(create('small',item.detail));
    return row;
  }));
  $('historyBox').hidden=!commands.length;
  $('historyBox').querySelector('summary').textContent='Workspace commands · '+commands.length+' recorded';
  $('deskHistory').replaceChildren(...[...commands].reverse().map(command=>{
    const row=create('div',undefined,'run');
    row.append(create('strong',command.label),create('small',new Date(command.started*1000).toLocaleString()),stateLabel(command.status));
    return row;
  }));
}
async function refresh(){
  try{
    const response=await fetch('/api/overview',{cache:'no-store'});
    if(!response.ok)throw Error('The monitor could not load the research record.');
    const data=await response.json();
    if(data.entries)readJournal(data);
    if(!journal){
      renderActivity(data);
      refreshAgentActivity();
      archive=data.archives.at(-1);
      chart();
    }
    $('connection').textContent='Updated '+clock(Date.now()/1000);
    $('alert').hidden=true;
  }catch(error){
    $('alert').textContent=error.message;
    $('alert').hidden=false;
    $('connection').textContent='Disconnected';
  }
  setTimeout(refresh,5000);
}
refresh();
