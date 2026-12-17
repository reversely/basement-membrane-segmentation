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
let previousJournal='', entries=[], archive, topics={};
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
    headline.append(create('h3','Overlapping tiles'),
      create('div',percent(comparison.parent.dice)+' → '+percent(comparison.candidate.dice),'big'),
      create('strong',changes(comparison.delta.dice)+' Dice   ·   '+changes(comparison.relative,'%')+' relative'));
    const description=create('div');
    description.append(create('p',comparison.wins+' of '+Object.keys(comparison.regions).length+' regions improved in the fixed comparison.'),
      create('p','Precision '+changes(comparison.delta.precision)+'   ·   Recall '+changes(comparison.delta.recall)),
      create('p','Same W+E models, training-only calibration and previously studied fields. The adaptive comparison remains sealed.'),
      link('See the controls and counterexamples →',topicURL(topics.overlap)));
    $('effectOverview').replaceChildren(headline,description);
    $('areaCards').replaceChildren(...areas.map(a=>{
      const card=link('',topicURL(topics[a.lead]));
      card.className='card area-card';
      card.append(create('h3',a.title+' ↗'),create('p',a.question),
        create('small',a.threads.length+' threads'+(a.included===null?'':' · '+a.included+' abstracts · '+a.proposals+' proposals')));
      return card;
    }));
    $('updates').replaceChildren(...entries.slice(-3).map(item=>{
      const card=create('article',undefined,'card');
      card.append(create('h3',item.title),create('small',item.date),create('p',item.blocks[0]),
                  link('Read the evidence →','/journal#'+item.slug),tags(item));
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
function live(runs){
  const latest=runs.filter(r=>r.state==='running'||r.operations?.some(x=>x.status==='running')).at(-1)||runs.at(-1);
  if(!latest){
    $('live').textContent='No local run ledger is available. Archived results remain below.';
    return;
  }
  $('currentLink').href=inspect(latest.id);
  const card=create('article',undefined,'liveGrid'),text=create('div'),status=create('div');
  const done=latest.counts.committed||0, total=Object.values(latest.counts).reduce((a,b)=>a+b,0);
  const groups=latest.groups.filter(g=>g.done===g.total).length;
  const development=latest.scope==='development';
  const confirming=latest.confirmations?.length>0;
  const confirmed=latest.confirmations?.reduce((count,item)=>count+item.done,0)||0;
  const finished=latest.state==='complete';
  const adapting=latest.adaptive?.total>0&&(latest.active.some(k=>k.startsWith('adaptive/'))||
    latest.adaptive.done<latest.adaptive.total||finished);
  const heading=adapting?(finished?'Adaptive fits verified':'Testing segmentation changes'):
    confirming?(finished?'Second training draw verified':'Checking the second training draw'):
    development?(finished?'First training draw complete':'Testing how well each method transfers'):
    (finished?'Native predictions complete':'Regenerating native predictions');
  text.append(create('h3',heading),
    create('small',latest.id+' · '+(development?'Fitting':'Prediction')+' · '+latest.state),
    create('p',latest.reason||(development?groups+' of '+latest.groups.length+' searches have all four methods across all four validation regions.':'Restoring saved models and thresholds.')));
  if(latest.active.length){
    const [,search,fold,method]=latest.active[0].split('/');
    text.append(create('small',method+' · Validating '+fold+(development?' · '+search+' sealed':'')));
  }
  const row=create('div',undefined,'row'),progress=create('progress');
  progress.max=total||1;progress.value=done;
  progress.setAttribute('aria-label','Committed jobs');
  row.append(create('strong',done+' / '+total),create('small',development?'Development fits':'Prediction jobs'));
  status.append(row,progress);
  if(latest.adaptive?.total)status.append(create('p',latest.adaptive.done+' / '+latest.adaptive.total+' adaptive fits'));
  if(confirming)status.append(create('p',confirmed+' / '+latest.confirmations.reduce((n,c)=>n+c.total,0)+' confirmation fits · '+groups+' complete first-draw searches'));
  const t=latest.tasks;
  status.append(create('p',development?t.smoothing+' smoothing comparisons · '+t.sampling+' sampling reports · '+latest.reviews+' review lists':
    t.repeats+' repeat pairs · '+latest.reviews+' review lists'));
  if(latest.latest)status.append(create('small','Last commit to ledger at '+clock(latest.latest)));
  card.append(text,status);
  const operations=(latest.operations||[]).map(task=>{
    const panel=create('article',undefined,'liveGrid'),summary=create('div'),meter=create('div');
    summary.append(create('h3',task.title),
      create('small',latest.id+' · '+task.status),create('p',task.detail));
    const bar=create('progress');
    bar.max=task.total||1;bar.value=task.done;
    bar.setAttribute('aria-label',task.title);
    meter.append(create('strong',task.done+' / '+task.total),bar,create('small','Updated '+clock(task.updated)));
    panel.append(summary,meter);
    return panel;
  });
  $('live').replaceChildren(...operations.filter((_,i)=>latest.operations[i].status==='running'),card);
  $('analyses').replaceChildren(...operations.filter((_,i)=>latest.operations[i].status!=='running'));
  $('analysisHeading').hidden=!$('analyses').children.length;
  $('runs').replaceChildren(...runs.map(r=>{
    const row=create('div',undefined,'run');
    row.append(link(r.id+' ↗',inspect(r.id)),create('small',new Date(r.started*1000).toLocaleString()),
               create('span',r.scope),create('strong',r.operations?.some(task=>task.status==='running')?'Analyzing':
                 r.scope==='development'&&r.state==='complete'?'Fits verified':r.state));
    return row;
  }));
}
function commands(history){
  $('historyBox').hidden=!history.length;
  const active=history.filter(c=>['running','starting'].includes(c.status));
  $('historyBox').querySelector('summary').textContent='Workspace commands · '+active.length+' active · '+history.length+' recorded';
  $('deskHistory').replaceChildren(...history.map(c=>{
    const row=create('div',undefined,'run');
    row.append(create('small',new Date(c.started*1000).toLocaleString()),create('strong',c.label),
      create('small',c.ended?((c.ended-c.started).toFixed(1)+' s'):'—'),create('span',c.status));
    return row;
  }));
  for(const c of active){
    const card=create('article',undefined,'liveGrid');
    card.append(create('h3',c.label),create('p',c.status+' · started '+clock(c.started)));
    $('live').prepend(card);
  }
}
async function refresh(){
  try{
    const response=await fetch('/api/overview',{cache:'no-store'});
    if(!response.ok)throw Error('The monitor could not load the research record.');
    const data=await response.json();
    if(data.entries)readJournal(data);
    if(!journal){
      live(data.runs);
      commands(data.commands||[]);
      if(data.figure&&$('micrograph').hidden){
        $('micrograph').hidden=false;
        $('micrograph').querySelector('img').src='/figure.jpg';
      }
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
