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
const percent = x => x == null ? 'Unavailable' : (100*x).toFixed(2)+'%';
const clock = timestamp => new Date(timestamp*1000).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});
let previousJournal='', entries=[], topics={};
$('overview').hidden=journal;
$('journal').hidden=!journal;
document.querySelector('nav a[href="'+location.pathname+'"]').setAttribute('aria-current','page');
if(journal) document.title='Research worklog · INTERPLANE';

function changes(value,suffix=' pp'){
  if(value==null)return 'Unavailable';
  const points=100*value;
  if(points!==0&&Math.abs(points)<0.00005)return (points<0?'−':'+')+'<0.00005'+suffix;
  return (points>0?'+':'')+points.toFixed(points!==0&&Math.abs(points)<0.01?4:2)+suffix;
}
function topicURL(t){
  return '/research?'+new URLSearchParams({area:t.area,thread:t.id});
}
function tags(item){
  const box=create('div',undefined,'entry-tags');
  for(const id of item.threads){
    const tag=link(topics[id].title,'/journal?'+new URLSearchParams({thread:id}));
    tag.onclick=event=>{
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
  const {areas}=data;
  const ids=data.runs.map(r=>r.id);
  const signature=JSON.stringify([data.entries,ids,areas]);
  if(signature===previousJournal)return;
  previousJournal=signature;
  entries=data.entries;
  topics=Object.fromEntries(areas.flatMap(a=>a.threads.map(t=>[t.id,{...t,area:a.id}])));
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
function stateLabel(state){
  const text=state==='unconfirmed'?'No recent signal':state.replace(/^./,c=>c.toUpperCase());
  return create('span',text,'task-state '+state.toLowerCase());
}

const activeStates=new Set(['active','running','starting','analyzing']);
const attentionStates=new Set(['blocked','failed','interrupted','paused']);
let work=[], previousWork='', view='recent', selectedOutput;
let imageData, imageSignature='', lastImageCheck=0, imageRequest;
let profileTopic;
let workspace, activity, verified, verifying=false;

function profileLink(){
  const anchor=$('openProfiles');
  anchor.hidden=!profileTopic||!imageData;
  if(anchor.hidden)return;
  const {area,thread,profiles}=profileTopic;
  const field=$('imageField').value;
  const known=profiles.includes(field);
  anchor.textContent=known?'Compare '+field+' profiles':'Compare profile placement';
  anchor.href='/research?'+new URLSearchParams({area,thread,...(known?{field}:{})})+'#profiles';
}

function showImagePreviews(){
  const field=$('imageField').value;
  profileLink();
  const fixed=imageData.fixed[field], development=imageData.development[field], trial=imageData.trials[field];
  const overlap='/research?'+new URLSearchParams({area:'context',thread:'overlap',field})+'#fields';
  const best=imageData.best_fixed, bestField=imageData.best_fixed_images[field];
  const canCompareBest=best&&Object.keys(imageData.best_fixed_images).length>0;
  const bestLink='/research?'+new URLSearchParams({area:'context',thread:'overlap',field,compare:'best'})+'#fields';
  const bestImage=bestField?'/api/trial-image?'+new URLSearchParams({trial:best.trial,arm:best.arm,field,preview:'1'}):null;
  const fixedImage=layer=>imageData.fixed_available?'/api/overlap?'+new URLSearchParams({field,layer,preview:'1'}):null;
  const developmentImage=development?'/api/image?'+new URLSearchParams({
    run:development.run,job:development.job,field,layer:'errors'
  }):null;
  const developmentLink=development?inspect(development.run)+'&'+new URLSearchParams({job:development.job,field})+'#inspection':null;
  const trialImage=trial?'/api/trial-image?'+new URLSearchParams({trial:trial.trial,field,...(trial.arm?{arm:trial.arm}:{})}):null;
  const panels=[
    ['Original image','Field '+field,fixedImage('image'),overlap],
    ['W+E · fixed','Dice '+percent(fixed.parent),fixedImage('original'),overlap],
    ['Overlap · fixed','Dice '+percent(fixed.changed)+' · '+changes(fixed.delta),fixedImage('overlap'),overlap],
    ['Overlap · development',development?'Dice '+percent(development.dice)+' · '+development.search+' sealed':'No image for this field',developmentImage,developmentLink],
    best?['Best fixed candidate',bestField?'Dice '+percent(bestField.dice)+' · '+changes(bestField.dice-fixed.changed):
      'Image unavailable',bestImage,bestLink]:
      ['Latest trial image',trial?[trial.trial.replaceAll('-',' '),trial.candidate,trial.grid,'Dice '+percent(trial.dice)]
        .filter(Boolean).join(' · '):'No published image for this field',
        trialImage?trialImage+'&preview=1':null,trialImage]
  ];
  $('openOverlap').href=canCompareBest?bestLink:overlap;
  $('openOverlap').textContent=canCompareBest?'Compare best with archive':'Compare overlap fields';
  const {archive}=imageData;
  const archived=link('Archived grids '+percent(archive.parent.dice)+' → '+percent(archive.candidate.dice),overlap);
  const summary=$('fixedSummary');
  summary.replaceChildren();
  if(best){
    const label=create('div');
    label.append(create('strong',best.title),create('small',best.arm+' · 9 previously studied images · 5 equal-weight regions'));
    const dice=create('div',undefined,'fixed-dice');
    dice.append(create('strong',percent(best.reference.dice)+' → '+percent(best.candidate.dice)),
      create('small','Best passing candidate · '+changes(best.delta.dice)+' vs archived overlap'));
    const secondary=create('div');
    secondary.append(create('small','Precision '+changes(best.delta.precision)+' · Recall '+changes(best.delta.recall)),archived);
    summary.append(label,dice,secondary);
    const control=imageData.strongest_readout_control;
    if(control&&control.scores.dice>best.candidate.dice){
      const note=create('div',undefined,'readout-control');
      const review='/research?'+new URLSearchParams({area:control.area,thread:control.trial})+'#readouts';
      note.append(link(control.title+' · '+percent(control.scores.dice)+' Dice',review),
        create('small','Higher-scoring control · Review all arms'));
      summary.append(note);
    }
  }else{
    summary.append(archived,create('small','Mean Dice · 9 previously studied images'));
  }
  summary.hidden=false;
  $('imagePreviews').replaceChildren(...panels.map(([title,summary,src,href])=>{
    const panel=create('figure'), caption=create('figcaption'), image=create('img');
    const placeholder=create('span','Image unavailable','preview-empty');
    caption.append(create('strong',title),create('small',summary));
    if(src){
      image.alt=field+' '+title;
      image.src=src;
      const action=link('',href);
      action.setAttribute('aria-label','Open '+field+' '+title.toLowerCase());
      image.onerror=()=>action.replaceChildren(placeholder);
      action.append(image);
      panel.append(caption,action);
    }else panel.append(caption,placeholder);
    return panel;
  }));
}

function loadImageIndex(revision){
  if(!revision||revision!==workspace?.revision||Date.now()-lastImageCheck<15000)return;
  if(imageRequest?.revision===revision)return imageRequest;
  const result=fetch('/api/image-overview',{cache:'no-store'}).then(response=>{
    if(!response.ok)throw Error();
    return response.json();
  }).catch(()=>null);
  imageRequest={revision,result};
  return imageRequest;
}

async function refreshImagePreviews(revision){
  const request=loadImageIndex(revision);
  if(!request)return;
  try{
    const next=await request.result;
    if(request!==imageRequest)return;
    imageRequest=undefined;
    if(!next)throw Error();
    if(next.revision!==revision||workspace?.revision!==revision||verified?.revision!==revision)return;
    const signature=JSON.stringify(next);
    const fields=Object.keys(next.fixed);
    if(!fields.length)throw Error();
    lastImageCheck=Date.now();
    if(signature===imageSignature)return;
    const select=$('imageField');
    const requested=select.value||new URLSearchParams(location.search).get('field');
    select.replaceChildren(...fields.map(field=>option(field,field)));
    select.value=fields.includes(requested)?requested:fields.reduce((loss,field)=>
      next.fixed[field].delta<next.fixed[loss].delta?field:loss);
    select.disabled=false;
    imageData=next;
    imageSignature=signature;
    $('imageShelfStatus').hidden=true;
    $('imagePreviews').hidden=false;
    showImagePreviews();
  }catch{
    if(!imageData&&workspace?.revision===revision)$('imageShelfStatus').textContent='Image results are unavailable.';
  }
}

function collectWork({runs,trials,trial_queue:queue,commands},agents,results){
  const {trial_topics:trialTopics={},comparison}=results||{};
  const matchingTopic=item=>{
    const topic=trialTopics[item.id];
    return topic&&topic.registration===item.registration?topic:null;
  };
  const rows=agents.map(agent=>({
    title:agent.name, kind:agent.role?'Agent · '+agent.role:'Workspace session', agent:true,
    state:agent.state, at:agent.seen||agent.changed,
    output:agent.has_output?{id:agent.id,label:'Read output'}:null
  }));
  const trialIds=new Set(trials.map(trial=>trial.id));
  for(const item of results?.waiting_studies||[]){
    if(trialIds.has(item.id)||queue.some(t=>t.id===item.id))continue;
    rows.push({title:item.title,kind:'Before admission',state:'planned',at:0,
      href:'/research?'+new URLSearchParams({area:item.area,view:'proposals'})+'#plan-'+item.id,
      plan:'Needs '+item.needs.map(t=>t.trial.replaceAll('-',' ')+' ('+
        (trialTopics[t.trial]?.status||t.status).toLowerCase()+')').join(' and ')+'.'});
  }
  for(const item of queue){
    const topic=matchingTopic(item);
    if(trialIds.has(item.id))continue;
    rows.push({title:topic?.title||item.id.replaceAll('-',' '),kind:'Registered study',state:'queued',
      href:topic?topicURL({area:topic.area,id:topic.thread}):null,
      plan:item.occupied>=item.capacity?item.occupied+' of '+item.capacity+' numeric slots in use. Starts when a slot opens.':
        'Waiting for the supervisor to start the study.'});
  }
  for(const trial of trials){
    const topic=matchingTopic(trial);
    const href=topic?'/research?'+new URLSearchParams({area:topic.area,thread:topic.thread}):null;
    const phase=trial.stages?.find(step=>step.phase===trial.current?.phase)||trial.stages?.at(-1);
    // A freshly verified journal may resolve the previous live poll's pending failures.
    const successor=trial.superseded_by||topic?.superseded_by;
    const state=trial.status==='verifying'&&topic?(successor?'superseded':'blocked'):trial.status;
    const blocked=state==='blocked'?trial.stages.reduce((sum,step)=>sum+(step.blocked||0),0):0;
    const published=topic?.published;
    const deltas=topic?.effect;
    const replacement=state==='superseded'?trialTopics[successor]:null;
    const output=replacement?{href:topicURL({area:replacement.area,id:replacement.thread})+
      (replacement.published?'#outcomes':''),label:replacement.published?'View corrected result':'Open replacement',
      summary:'Original attempt stopped',comparison:replacement.title}:published?{href:href+(deltas?'#outcomes':''),label:'View result',
      summary:Number.isFinite(deltas?.dice)?'Dice '+changes(deltas.dice):topic.status,
      comparison:topic.comparison}:null;
    rows.push({title:topic?.title||trial.id.replaceAll('-',' '),kind:'Numeric trial',numeric:true,href,state,
      plan:activeStates.has(state)?topic?.test:null,
      at:trial.updated,phase:activeStates.has(state)?phase:null,blocked,output});
  }
  for(const run of runs){
    if(run.adaptive_study){
      const {current}=run.adaptive_study;
      const study=results?.runs.find(r=>r.id===run.id&&r.started===run.started)?.adaptive_study;
      const href=inspect(run.id), live=activeStates.has(run.state);
      const stage=current&&live?{phase:current.stage,done:current.done,total:current.total}:null;
      const scope=current?(current.phase==='outer'?'Test '+current.search:current.search+' excluded'):'';
      const locked=study&&!study.released&&study.budget?.locked?
        study.locks+' of '+study.budget.locked+' choices locked · Outer scores sealed':null;
      rows.push({title:'Adaptive study · '+run.id,kind:current?[scope,current.detail].join(' · '):'Five-region study',
        plan:locked,
        study:true,href,state:run.state,at:current?.started||run.latest||run.started,phase:stage,
        output:study?.opened?{href:href+'#scores',label:study.released?'View released scores':'View development scores'}:null});
      continue;
    }
    const operations=(run.operations||[]).filter(step=>activeStates.has(step.status));
    if(operations.length){
      for(const step of operations){
        rows.push({title:step.title,kind:'Run analysis',href:inspect(run.id),state:step.status,
          at:step.started,phase:{phase:run.id,done:step.done,total:step.total}});
      }
    }
    if(run.counts.leased||run.state!=='complete'||run.counts.committed){
      const href=inspect(run.id);
      rows.push({title:run.id,kind:run.scope.replaceAll('-',' '),href,state:run.state,at:run.latest||run.started,
        phase:activeStates.has(run.state)?{phase:'jobs',done:run.counts.committed||0,
          total:Object.values(run.counts).reduce((sum,count)=>sum+count,0)}:null,
        output:results&&run.counts.committed?{href:href+'#scores',label:'Image scores'}:null});
    }
  }
  for(const command of commands){
    if(!activeStates.has(command.status)||trialIds.has(command.trial_id))continue;
    if(command.study_id&&runs.some(r=>r.id===command.study_id&&r.adaptive_study&&activeStates.has(r.state)))continue;
    rows.push({title:command.label,kind:'Workspace command',state:command.status,at:command.started});
  }
  if(comparison){
    rows.push({title:'Fixed W+E overlap comparison',kind:'Benchmark',state:'complete',
      at:runs.find(run=>run.id==='overlap01')?.latest||0,
      output:{href:'/research?area=context&thread=overlap#fields',label:'Masks and differences',
        summary:'Dice '+changes(comparison.delta.dice),comparison:percent(comparison.parent.dice)+' → '+percent(comparison.candidate.dice)}});
  }
  return rows.sort((a,b)=>b.at-a.at);
}

function renderWork(){
  if(!workspace)return;
  const active=work.filter(row=>activeStates.has(row.state)).sort((a,b)=>
    Number(!!b.agent)-Number(!!a.agent)||Number(!!b.numeric)-Number(!!a.numeric));
  const attention=work.filter(row=>attentionStates.has(row.state)||(row.blocked&&row.state!=='superseded'));
  const queue=work.filter(row=>row.state==='queued');
  const planned=work.filter(row=>row.state==='planned');
  const outputs=work.filter(row=>row.output&&row.state!=='superseded');
  $('activeCount').textContent=active.length;
  $('attentionCount').textContent=attention.length;
  $('outputCount').textContent=outputs.length;
  const agents=active.filter(row=>row.agent).length, trials=active.filter(row=>row.numeric).length;
  const studies=active.filter(row=>row.study).length;
  const others=active.length-agents-trials-studies;
  $('currentBreakdown').textContent=[
    !activity?'Checking agents':activity.available?agents+' active agent'+(agents===1?'':'s'):'Workspace agent status unavailable',
    trials+' numeric trial'+(trials===1?'':'s'),
    queue.length?queue.length+' queued':'',
    planned.length?planned.length+' awaiting evidence':'',
    studies?studies+' adaptive stud'+(studies===1?'y':'ies'):'',
    others?others+' other task'+(others===1?'':'s'):''
  ].filter(Boolean).join(' · ');
  $('workTable').hidden=view==='recent';
  $('workLanes').hidden=view!=='recent';
  if(view==='recent'){
    const current=[...new Set([...active,...queue,...attention,...planned])];
    const recent=outputs.filter(item=>!current.includes(item)).slice(0,5);
    $('currentWork').replaceChildren(...current.map(workRow));
    $('recentOutputs').replaceChildren(...recent.map(workRow));
    $('currentEmpty').hidden=current.length>0;
    $('currentEmpty').textContent=verified?'Nothing is running or needs attention.':'No current tasks reported.';
    $('outputsEmpty').hidden=recent.length>0;
    $('outputsEmpty').textContent=verified?'No outputs are available yet.':'Waiting for verified results.';
    $('workEmpty').hidden=true;
    return;
  }
  const visible={active,attention,outputs,history:work}[view];
  $('workRows').replaceChildren(...visible.map(workRow));
  $('workEmpty').hidden=visible.length>0;
  if(!visible.length)$('workEmpty').textContent={
    active:'Nothing is running.',
    attention:verified?'No work needs attention.':'Previous attempts are awaiting verification.',
    outputs:verified?'No outputs are available yet.':'Waiting for verified results.',history:'No recorded activity yet.'
  }[view];
}

function workRow(item){
  const row=create('li',undefined,'work-row');
  const identity=create('div'), status=create('div'), output=create('div',undefined,'work-output');
  const title=create('strong',undefined,'work-title');
  title.append(item.href?link(item.title,item.href):item.title);
  identity.append(title,create('small',item.kind));
  if(item.plan)identity.append(create('small',item.plan,'work-plan'));
  if(view==='history'&&item.at)identity.append(create('small',new Date(item.at*1000).toLocaleString('en-CA')));
  status.append(stateLabel(item.state));
  if(item.phase?.total){
    const bar=create('progress');
    bar.value=item.phase.done;
    bar.max=item.phase.total;
    const label=item.phase.phase+' '+item.phase.done+'/'+item.phase.total;
    bar.setAttribute('aria-label',item.title+' '+label);
    status.append(create('small',label),bar);
  }
  if(item.blocked&&item.state!=='superseded')status.append(create('small',item.blocked+' blocked'));
  if(item.output){
    const {summary,comparison,href,label,id}=item.output;
    if(summary)output.append(create('strong',summary));
    if(comparison)output.append(create('small',comparison));
    const action=href?link(label,href):create('button',label,'output-action');
    action.setAttribute('aria-label',label+' for '+item.title);
    if(id)action.onclick=()=>openOutput(id,item.title);
    output.append(action);
  }else{
    output.append(create('small','—'));
  }
  row.append(identity,status,output);
  return row;
}

async function openOutput(id,title){
  selectedOutput=id;
  const dialog=$('outputDialog');
  $('outputTitle').textContent=title;
  $('outputText').textContent='Loading final output';
  dialog.showModal();
  try{
    const response=await fetch('/api/agent-activity?'+new URLSearchParams({output:id}),{cache:'no-store'});
    if(!response.ok)throw Error();
    const {output,truncated}=await response.json();
    if(selectedOutput===id)$('outputText').textContent=output?
      output+(truncated?'\n\nOutput shortened for display.':''):'No final output is available.';
  }catch{
    if(selectedOutput===id)$('outputText').textContent='Could not load the final output.';
  }
}

if(!journal){
  $('imageField').onchange=()=>{
    const url=new URL(location.href);
    url.searchParams.set('field',$('imageField').value);
    history.replaceState({},'',url);
    showImagePreviews();
  };
  $('workFilters').onclick=event=>{
    const button=event.target.closest('button[data-view]');
    if(!button)return;
    view=button.dataset.view;
    for(const filter of $('workFilters').querySelectorAll('button')){
      filter.setAttribute('aria-pressed',filter===button);
    }
    renderWork();
  };
}

async function getActivity(){
  try{
    const response=await fetch('/api/agent-activity',{cache:'no-store'});
    if(response.ok)return await response.json();
  }catch{}
  return {available:false,agents:[]};
}
function updateWork(){
  if(!workspace)return;
  const next=collectWork(workspace,activity?.agents||[],verified);
  const signature=JSON.stringify([next,activity?.available,!!verified]);
  if(signature===previousWork)return;
  work=next;
  previousWork=signature;
  renderWork();
}

async function refreshAgents(){
  activity=await getActivity();
  $('agentUnavailable').hidden=activity.available;
  updateWork();
  setTimeout(refreshAgents,5000);
}

function clearResults(){
  verified=profileTopic=imageData=undefined;
  imageRequest=undefined;
  imageSignature='';
  lastImageCheck=0;
  $('verification').textContent='Verifying research results and previous attempts…';
  $('verification').hidden=false;
  $('imageShelfStatus').hidden=false;
  $('imageShelfStatus').textContent='Verifying image results…';
  $('imageField').disabled=true;
  $('fixedSummary').hidden=$('imagePreviews').hidden=$('openProfiles').hidden=true;
  $('openOverlap').href='/research?area=context&thread=overlap#fields';
  $('openOverlap').textContent='Compare overlap fields';
}

async function verifyResults(){
  if(verifying)return;
  verifying=true;
  try{
    // Fetch both indexes together. Wait to display the image shelf until
    // the monitor and both verified replies identify one publication.
    if(!imageData)loadImageIndex(workspace.revision);
    const response=await fetch('/api/overview',{cache:'no-store'});
    if(!response.ok)throw Error();
    const data=await response.json();
    // A result may have been published while the journal was being replayed.
    if(!workspace||data.revision!==workspace.revision)return;
    verified=data;
    $('verification').hidden=true;
    profileTopic=Object.values(data.trial_topics).filter(t=>t.profiles?.length)
      .sort((a,b)=>b.released.localeCompare(a.released))[0];
    profileLink();
    updateWork();
    refreshImagePreviews(data.revision);
  }catch{
    if(workspace){
      $('verification').textContent='Research results could not be verified. Live counts continue to update.';
      $('verification').hidden=false;
      $('imageShelfStatus').textContent='Image results await verification.';
    }
  }finally{
    verifying=false;
  }
}

async function refresh(){
  try{
    const response=await fetch(journal?'/api/overview':'/api/live-work',{cache:'no-store'});
    if(!response.ok)throw Error(journal?'Could not load the research record.':'Live activity is unavailable.');
    const data=await response.json();
    if(!data.revision)throw Error('The record changed during verification. Checking again.');
    if(journal)readJournal(data);
    else{
      if(workspace?.revision!==data.revision)clearResults();
      workspace=data;
      updateWork();
      if(!verified||data.runs.some(run=>run.adaptive_study&&
        !verified.runs.some(r=>r.id===run.id&&r.started===run.started&&r.latest===run.latest&&r.state===run.state))){
        verifyResults();
      }else refreshImagePreviews(data.revision);
    }
    $('connection').textContent=(journal?'Updated ':'Activity ')+clock(Date.now()/1000);
    $('alert').hidden=true;
  }catch(error){
    if(!journal){
      workspace=undefined;
      work=[];
      previousWork='';
      clearResults();
      $('workLanes').hidden=$('workTable').hidden=$('workEmpty').hidden=$('verification').hidden=true;
      $('imageShelfStatus').textContent='Waiting for the monitor.';
      for(const id of ['activeCount','attentionCount','outputCount'])$(id).textContent='—';
    }
    $('alert').textContent=error.message;
    $('alert').hidden=false;
    $('connection').textContent='Disconnected';
  }
  setTimeout(refresh,5000);
}
refresh();
if(!journal)refreshAgents();
