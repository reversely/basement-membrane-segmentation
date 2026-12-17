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
let previousJournal='', entries=[], archive;
$('overview').hidden=journal;
$('journal').hidden=!journal;
document.querySelector('nav a[href="'+location.pathname+'"]').setAttribute('aria-current','page');
if(journal) document.title='Research worklog · NOMAD 1.12';

function readJournal(text,ids){
  const signature=JSON.stringify([text,ids]);
  if(signature===previousJournal)return;
  previousJournal=signature;
  entries=text.replaceAll('\r','').split(/^## /m).slice(1).map(entry=>{
    const [heading,...blocks]=entry.trim().split(/\n\n+/);
    const [date,title]=heading.split(' | ');
    return {date,title,blocks,slug:title.toLowerCase().replace(/[^a-z0-9]+/g,'-')};
  });
  if(!journal){
    $('updates').replaceChildren(...entries.slice(-3).map(item=>{
      const card=create('article',undefined,'card');
      card.append(create('small',item.date),create('h3',item.title),create('p',item.blocks[0]),
                  link('Read the evidence →','/journal#'+item.slug));
      return card;
    }));
  }else{
    const opened=new Set([...document.querySelectorAll('details[open]')].map(d=>d.id));
    $('entries').replaceChildren(...entries.map(item=>{
      const panel=create('details'),summary=create('summary');
      panel.id=item.slug;
      summary.append(create('small',item.date),item.title);
      panel.append(summary);
      for(const block of item.blocks){
        const title=block.startsWith('### ');
        panel.append(create(title?'h3':'p',title?block.slice(4):block));
      }
      for(const id of ids){
        if(item.blocks.join(' ').split(/[^a-zA-Z0-9_-]+/).includes(id))panel.append(link('Inspect '+id+' →',inspect(id)));
      }
      panel.open=opened.has(panel.id)||location.hash==='#'+panel.id;
      return panel;
    }));
    filter();
    document.getElementById(location.hash.slice(1))?.scrollIntoView();
  }
}
function filter(){
  const query=$('filter').value.toLowerCase().trim();
  let count=0;
  for(const entry of $('entries').children){
    entry.hidden=!entry.textContent.toLowerCase().includes(query);
    if(!entry.hidden)count++;
  }
  $('total').textContent=count+' of '+entries.length+' entries';
}
$('filter').oninput=filter;
$('expand').onclick=()=>{
  const opening=$('expand').textContent==='Expand all';
  for(const entry of $('entries').children) if(!entry.hidden) entry.open=opening;
  $('expand').textContent=opening?'Collapse all':'Expand all';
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
  text.append(create('div',latest.id+' · '+(development?'Fitting':'Prediction')+' · '+latest.state,'eyebrow'),
    create('h3',heading),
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
    summary.append(create('div',latest.id+' · '+task.status,'eyebrow'),
      create('h3',task.title),create('p',task.detail));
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
async function refresh(){
  try{
    const response=await fetch('/api/overview',{cache:'no-store'});
    if(!response.ok)throw Error('The monitor could not load the research record.');
    const data=await response.json();
    readJournal(data.journal,[...new Set([...data.runs,...data.archives].map(run=>run.id).filter(Boolean))]);
    if(!journal){
      live(data.runs);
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
