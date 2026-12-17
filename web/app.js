const $=id=>document.getElementById(id);let current=null,selected=null,renderKey='';
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n}
function option(value,text){const n=el('option',text);n.value=value;return n}
let groups={};
const pct=x=>x==null?'Undefined':(100*x).toFixed(1)+'%';
function parentOf(job,field){const phase=['adaptive','maps'].includes(job.phase)?'inner':job.phase;return current.jobs.find(j=>j.search===job.search&&j.phase===phase&&j.seed_offset===job.seed_offset&&j.method==='W'&&j.receipt?.fields[field]);}
function delta(job,field,metric='dice'){
  const baseline=parentOf(job,field)?.receipt.fields[field][metric];
  const value=job.receipt.fields[field][metric];
  return Number.isFinite(value)&&Number.isFinite(baseline)?value-baseline:null;
}
function changeText(x){
  if(x==null)return 'Pending';
  if(x!==0&&Math.abs(x)<0.0001)return x>0?'Gain <0.01 pp':'Loss <0.01 pp';
  return (x>0?'+':'')+(100*x).toFixed(2)+' pp';
}
const phaseNames={native:'Native benchmark',inner:'Benchmark',adaptive:'Adaptive',maps:'Frozen intervention',confirmation:'Confirmation',outer:'Outer scoring'};
async function get(url){const response=await fetch(url);const value=await response.json();if(!response.ok)throw Error(value.error||'Unable to load run');return value}
function stat(label,value){const n=el('div',undefined,'stat');n.append(el('strong',value),el('span',label));return n}
function imageURL(job,field,layer){return '/api/image?'+new URLSearchParams({run:current.id,job:job.key,field,layer})}
let reviewToken=0;
async function loadReview(run,job,field){
  const token=++reviewToken;
  $('review').hidden=true;
  if(!['inner','native','adaptive','maps'].includes(job.phase))return;
  try{
    const data=await get('/api/review?'+new URLSearchParams({run,job:job.key,field}));
    if(token!==reviewToken||data.pending)return;
    $('review').hidden=false;
    $('review-base').src=imageURL(job,field,'image');
    $('tensor').checked=false;
    $('orientation').hidden=!data.tensor;
    function draw(){
      const trial=$('tensor').checked&&data.tensor;
      $('order').disabled=Boolean(trial);
      if(trial)$('order').value='contrast';
      const order=$('order').value,budget=Number($('budget').value);
      const result=trial?trial.results:data.results[order];
      const summary=result.summary['Q'+budget];
      const losses=$('review-losses');
      losses.textContent='';
      if(trial){
        const old=data.results.contrast.summary['Q'+budget];
        losses.textContent=trial.added+' additional proposals before ranking. Original list retrieved '+old.hits+' of '+old.targets+' with '+old.unmatched+' unmatched positions.';
      }else if(data.targets){
        const stages=Object.values(data.targets).map(t=>t.orders[order]['Q'+budget]);
        const labels={search:'No nearby selected pixel',tracing:'No nearby proposal',suppression:'Suppressed',budget:'Outside budget',assignment:'Competing match'};
        losses.textContent=Object.entries(labels).map(([key,label])=>label+' '+stages.filter(stage=>stage===key).length).join(' · ');
      }
      $('review-stats').textContent=field+' / '+job.method+'\u00a0\u00b7 '+summary.hits+' of '+summary.targets+
        ' low-contrast targets retrieved\u00a0\u00b7 '+summary.unmatched+' unmatched positions\u00a0\u00b7 '+summary.empty+' empty slots';
      $('positions').replaceChildren();$('pins').replaceChildren();
      $('position-info').textContent='No positions returned for this field.';
      (trial?trial.worklist:data.worklists[order]).slice(0,budget).forEach((item,i)=>{
        const [row,column]=item.point,match=result.matches[i];
        const label=(match.low?'Low contrast':match.interval?'Other interval':'Unmatched')+
          (item.orientation==='image_tensor'?' · Added':'');
        const button=el('button',(i+1)+'\u00a0\u00b7 '+label);
        const pin=el('button',i+1,'pin');
        pin.style.top=(100*row/2048)+'%';
        pin.style.left=(100*column/2048)+'%';
        pin.setAttribute('aria-label','Position '+(i+1)+' '+label);
        button.onclick=pin.onclick=()=>{
          for(const n of document.querySelectorAll('#review button'))n.classList.remove('chosen');
          button.classList.add('chosen');pin.classList.add('chosen');
          $('position-info').textContent='Rank '+(i+1)+'\u00a0\u00b7 Row '+row.toFixed(1)+'\u00a0\u00b7 Column '+column.toFixed(1)+
              '\u00a0\u00b7 Contrast '+item.contrast.toFixed(2)+'\u00a0\u00b7 Search score '+item.score.toFixed(3)+
              '\u00a0\u00b7 '+(match.interval?match.interval+' at '+match.distance_nm.toFixed(1)+' nm':'No assigned interval');
        };
        $('positions').append(button);$('pins').append(pin);
        if(i===0)button.click();
      });
    }
    $('order').onchange=$('budget').onchange=$('tensor').onchange=draw;
    draw();
  }catch(error){
    if(token===reviewToken){$('error').hidden=false;$('error').textContent=error.message}
  }
}
function inspect(job,field){loadReview(current.id,job,field);selected={key:job.key,field};$('image-empty').hidden=true;$('image-detail').hidden=false;$('image-title').textContent=`${field} / ${job.method} / ${phaseNames[job.phase]} / search ${job.search}`;
for(const [id,layer]of [['clean','image'],['prediction','prediction'],['errors','errors']])$(id).src=imageURL(job,field,layer);
const scores=job.receipt.fields[field];
const metrics=['dice','precision','recall'].map(metric=>{
  const cell=el('div',undefined,'field-metric');
  const change=delta(job,field,metric);
  cell.append(el('strong',pct(scores[metric])),el('span',metric[0].toUpperCase()+metric.slice(1)));
  if(change!==null)cell.append(el('small',changeText(change)+' vs W',change<0?'loss':change>0?'gain':''));
  return cell;
});
const reference=el('div',undefined,'field-metric');
reference.append(el('strong',scores.painted.toLocaleString()),el('span','Painted pixels'));
$('image-metrics').replaceChildren(...metrics,reference);
document.querySelectorAll('td button').forEach(button=>{
  const chosen=button.dataset.job===job.key&&button.dataset.field===field;
  button.classList.toggle('selected',chosen);
  button.setAttribute('aria-pressed',chosen);
});
}
function matrix(){if(!current)return;const search=$('search').value,phase=$('phase').value,metric=$('metric').value;const jobs=phase==='maps'?
  [...current.maps.filter(j=>j.search===search),
   ...current.jobs.filter(j=>j.search===search&&j.phase==='inner'&&
     current.interventions.some(t=>t.search===search&&Object.hasOwn(t.summary.comparisons,j.method)))]:
  current.jobs.filter(j=>j.search===search&&j.phase===phase);const fields=(phase==='outer'||phase==='native')?groups[search]:Object.entries(groups).filter(([g])=>g!==search).flatMap(([,v])=>v);const methods=[...new Set(jobs.map(j=>j.method))].sort();const wrap=$('matrix');wrap.replaceChildren();$('sealing').textContent=phase==='outer'&&!current.released?'Outer evidence is sealed until all searches and outer scoring finish.':'Each cell is one held-out image. Different searches fit different training regions.';
if(!methods.length){wrap.append(el('div','No jobs in this phase yet.','empty'));return}
if(current.adaptive_study&&phase!=='outer'&&jobs.some(j=>j.sealed)){
  $('sealing').textContent='Scores and masks appear together after all methods and validation regions in a comparison have been assessed.';
  if(!jobs.some(j=>j.receipt)){
    const committed=jobs.filter(j=>j.state==='committed').length;
    wrap.append(el('div',committed+' of '+jobs.length+' jobs scored · Waiting for the matched assessment.','empty'));
    return;
  }
}
const table=el('table'),thead=el('thead'),header=el('tr');header.append(el('th','Method'));fields.forEach(f=>{const th=el('th',f);th.scope='col';header.append(th)});thead.append(header);table.append(thead);const body=el('tbody');let first=null;
for(const method of methods){const tr=el('tr'),th=el('th',method);th.scope='row';tr.append(th);for(const field of fields){const td=el('td'),job=jobs.find(j=>j.method===method&&j.receipt?.fields[field]);if(job){const value=metric==='delta'?delta(job,field):job.receipt.fields[field][metric];const button=el('button',metric==='delta'?changeText(value):pct(value));button.dataset.job=job.key;button.dataset.field=field;button.style.setProperty('--strength',`${Math.round((value||0)*80)}%`);if(metric==='delta'){button.style.background=value==null?'#f2f7f0':value<0?'#ffe0d4':value>0?'#c2e7d6':'#edf1ed';}button.setAttribute('aria-label',`${field}, ${method}, ${metric} ${metric==='delta'?changeText(value):pct(value)}`);button.onclick=()=>{
    inspect(job,field);
    $('inspection-heading').focus({preventScroll:true});
    $('inspection').scrollIntoView();
  };const chosen=selected?.key===job.key&&selected?.field===field;button.classList.toggle('selected',chosen);button.setAttribute('aria-pressed',chosen);td.append(button);if(!first)first={job,field}}else{td.append(el('span',phase==='outer'&&!current.released?'Sealed':'—','cell-empty'))}tr.append(td)}body.append(tr)}table.append(body);wrap.append(table);if(!selected&&first)inspect(first.job,first.field);}
function quality(data){
const wrap=$('quality');wrap.hidden=data.profile!=='native-benchmark';wrap.replaceChildren();if(wrap.hidden)return;
const methods=data.methods.length?data.methods:['L','W'],table=el('table'),head=el('tr');head.append(el('th','Held-out region'));methods.forEach(m=>head.append(el('th',m)));const thead=el('thead');thead.append(head);table.append(thead);const body=el('tbody'),values={};
for(const group of Object.keys(groups)){const row=el('tr');row.append(el('th',group));for(const method of methods){const job=data.jobs.find(j=>j.search===group&&j.method===method&&j.state==='committed'&&j.receipt);const scores=job?Object.values(job.receipt.fields).map(f=>f.dice):[];const mean=scores.length?scores.reduce((a,b)=>a+b,0)/scores.length:null;if(mean!==null)(values[method]??=[]).push(mean);row.append(el('td',mean===null?'Pending':pct(mean)))}body.append(row)}
const meanRow=el('tr');meanRow.append(el('th','Mean Dice'));for(const method of methods){const scores=values[method]||[];meanRow.append(el('td',scores.length===5?pct(scores.reduce((a,b)=>a+b,0)/5):'Pending'))}body.append(meanRow);table.append(body);wrap.append(el('h2','Segmentation quality'));const panel=el('div',undefined,'panel table-wrap');panel.append(table);wrap.append(panel,el('p','Fields count equally within each region; the five regions count equally in the mean.'));
}
function renderStudy(data){
  const study=data.adaptive_study;
  $('adaptiveProgress').hidden=!study;
  if(!study)return;
  const {current:task,regions,operations,usage,budget,outcome}=study;
  const duration=s=>s<60?Math.round(s)+'s':s<3600?Math.floor(s/60)+'m '+Math.floor(s%60)+'s':(s/3600).toFixed(2)+'h';
  const count=n=>n.toLocaleString('en-CA');
  const perRegion=budget.inner/regions.length;
  const locked=regions.filter(r=>r.selected).length;
  const blocked=data.jobs.filter(j=>j.state==='blocked').length;
  $('summary').textContent=data.reason||'Compare four methods, investigate regional losses and confirm the leader against W.';
  $('stats').replaceChildren(stat('Training fits',count(study.fits)+' / '+count(study.fit_limit)),
    stat('Active roles',task?.leased||0),stat('Searches locked',locked+' / '+regions.length),stat('Blocked jobs',blocked));
  $('adaptiveNote').textContent=outcome?'Final evaluation · '+(outcome.observed?.groups.length||0)+' regions compared with W':
    'Each search excludes one region. Its final images stay sealed until every search has a decision.';
  const step=$('adaptiveStep');
  step.replaceChildren();
  if(task){
    const heading=el('div',undefined,'adaptive-heading');
    heading.append(el('strong',task.stage+' · '+task.detail),
      el('span',task.done+' of '+task.total+' steps'));
    const meter=el('progress');
    meter.max=task.total;meter.value=task.done;
    meter.setAttribute('aria-label',task.stage+' for '+task.search);
    step.append(heading,meter);
  }else step.append(el('strong',data.released?'Outer scores released':data.reason||'Preparing the next comparison'));
  const strip=$('adaptiveRegions');
  const previous=strip.contains(document.activeElement)?document.activeElement.dataset.region:null;
  strip.replaceChildren(...regions.map(r=>{
    const cell=el('button',undefined,'study-region');
    cell.type='button';cell.dataset.region=r.region;
    const selected=r.region===task?.search;
    cell.classList.toggle('in-progress',selected);
    const status=r.locked?r.selected?'Locked · '+r.selected:'Blocked':selected?task.stage:r.benchmarks?'Development':'Waiting';
    cell.append(el('strong',r.region),el('span',status),el('small',r.benchmarks+' / '+perRegion+' benchmarks'));
    if(r.timings||r.experiments)cell.append(el('small',r.timings+' timed · '+r.experiments+' tested'));
    cell.setAttribute('aria-label','Inspect '+r.region+' · '+status);
    cell.onclick=()=>{
      $('search').value=r.region;
      $('phase').value=data.released?'outer':r.confirmed?'confirmation':'inner';
      $('search').onchange();
      $('scores').scrollIntoView();
      $('search').focus({preventScroll:true});
    };
    return cell;
  }));
  if(previous)strip.querySelector('[data-region="'+previous+'"]')?.focus({preventScroll:true});
  $('adaptiveUsage').textContent=[count(operations.infer||0)+' predictions', count(operations.calibrate||0)+' recalibrations',
    duration(usage.cpu_seconds||0)+' CPU',((usage.storage_bytes||0)/1e9).toFixed(2)+' GB written',
    count(usage.agent_tokens||0)+' model tokens'].join(' · ');
  const results=$('adaptiveResults');
  results.hidden=!outcome;
  results.replaceChildren();
  if(outcome){
    const estimate=outcome.observed?.estimate;
    if(estimate)results.append(el('strong','Dice '+pct(estimate.candidate.dice)+' · '+changeText(estimate.delta.dice)+' vs W'));
    const table=el('table'),row=el('tr');
    for(const title of ['Test region','Method','Dice','Change vs W'])row.append(el('th',title));
    table.append(row);
    for(const {region} of regions){
      const record=estimate?.regions[region],line=el('tr');
      line.append(el('th',region),el('td',outcome.methods[region]||'Unavailable'),
        el('td',record?pct(record.candidate.dice):'Unavailable'),
        el('td',record?changeText(record.delta.dice):outcome.missing[region]));
      table.append(line);
    }
    results.append(table);
  }
  $('worker-count').textContent=study.backend==='builtin'?'Built-in operators':'Coding agent · isolated operators';
  if(task){
    const active=task.leased>0;
    const row=el('div',undefined,'worker'),text=el('div');
    text.append(el('strong',task.detail),el('small',[task.stage,task.phase==='outer'?'Test region '+task.search:task.search+' excluded',
      active?'Attempt '+task.attempt:data.state].join(' · ')));
    row.append(el('span',undefined,active?'dot':''),text);
    if(active)row.append(el('span',duration(Math.max(0,Date.now()/1000-task.started)),'time'));
    $('workers').replaceChildren(row);
  }
}

function render(data){
  const params=new URLSearchParams(location.search);
  const field=params.get('field');
  const linked=!current&&[...data.jobs,...data.maps].find(job=>
    job.key===params.get('job')&&!job.sealed&&job.receipt?.fields[field]);
  if(JSON.stringify(data.regions)!==JSON.stringify(groups)){
    groups=data.regions;
    $('search').replaceChildren(...Object.keys(groups).map(g=>option(g,g)));
  }
  $('phase').querySelector('option[value="maps"]').disabled=!data.maps.length;
  quality(data);renderComparisons(data);const changedProfile=current?.profile!==data.profile||($('phase').value==='maps'&&!data.maps.length);current=data;if(changedProfile)$('phase').value=data.profile==='native-benchmark'?'native':'inner';$('data-label').textContent=data.profile==='native-benchmark'?'Audited lung TEM':'Lung TEM study';document.querySelector('footer').textContent=data.profile==='native-benchmark'?'Full-resolution scores against supplied drawings. Image previews are reduced to 512 pixels. Refreshes every 3 seconds.':'Scores measure agreement with supplied drawings. Refreshes every 3 seconds.';$('title').textContent=data.id;
  const tasks=(data.operations||[]).filter(task=>task.status==='running');
  $('state').textContent=tasks.length?'Analyzing':
    data.profile==='study'&&data.state==='complete'&&!data.released?'Fits verified':data.state;
  $('summary').textContent=tasks.length?tasks.map(task=>task.title+' ('+task.done+'/'+task.total+') '+task.detail).join(' \u00b7 '):
    data.reason||(data.profile==='native-benchmark'?'Fixed comparison across five held-out tissue regions':
    data.released?'Grouped lung TEM results released':'Lung TEM \u00b7 Grouped development fits \u00b7 Outer results sealed');
  const committed=data.jobs.filter(j=>j.state==='committed').length,active=data.jobs.filter(j=>j.state==='leased'),blocked=data.jobs.filter(j=>j.state==='blocked').length;
$('stats').replaceChildren(stat(data.reproduction?'Predictions restored':'Fits committed',committed),stat('Workers active',active.length),stat(data.profile==='native-benchmark'?'Regions evaluated':'Searches locked',data.profile==='native-benchmark'?`${Object.keys(groups).filter(g=>(data.methods.length?data.methods:['L','W']).every(m=>data.jobs.some(j=>j.search===g&&j.method===m&&j.state==='committed'))).length} / 5`:`${data.decisions.length} / 5`),stat('Blocked jobs',blocked));$('worker-count').textContent=data.reproduction?'Saved models\u00a0\u00b7 '+data.reproduction:'Built-in backend';const workers=$('workers');workers.replaceChildren();if(!active.length)workers.append(el('div',data.state==='complete'?'All workers finished.':`No active worker. Run is ${data.state}.`,'empty'));for(const job of active){const row=el('div',undefined,'worker'),content=el('div');content.append(el('strong',`${job.method} / ${phaseNames[job.phase]}`),el('small',`Search ${job.search}, held-out ${job.fold}, attempt ${job.attempt}`));row.append(el('span',undefined,'dot'),content,el('span',`${Math.max(0,Math.floor(Date.now()/1000-job.leased_at))}s`,'time'));workers.append(row)}
$('phases').replaceChildren(...Object.entries(phaseNames).filter(([p])=>data.profile==='native-benchmark'?p==='native':p!=='native').map(([p,name])=>{const jobs=data.jobs.filter(j=>j.phase===p),done=jobs.filter(j=>j.state==='committed').length;const cell=el('div'),label=el('div',undefined,'phase-label');label.append(el('span',name),el('span',jobs.length?`${done} / ${jobs.length}`:'Pending'));const progress=el('progress');progress.max=jobs.length||1;progress.value=done;progress.setAttribute('aria-label',name);cell.append(label,progress);return cell}));
const events=$('events');events.replaceChildren();for(const d of data.decisions){const n=el('div',undefined,'event');n.append(el('strong',d.search),el('span',d.selected),el('p',d.reason));events.append(n)}for(const e of data.events.slice(-5)){const detail=JSON.parse(e.detail);const n=el('div',undefined,'event');n.append(el('strong',e.kind.replaceAll('_',' ')),el('p',detail.reason||detail.key));events.append(n)}if(!events.children.length)events.append(el('div','No locked decisions or exceptions yet.','empty'));
  renderStudy(data);
  const key=data.id+data.jobs.map(j=>j.state+j.key+j.sealed).join('|')+data.maps.map(j=>j.artifact_hash).join('|');
  if(key!==renderKey){
    renderKey=key;
    if(linked){
      $('search').value=linked.search;
      $('phase').value=linked.phase;
      selected={key:linked.key,field};
    }
    matrix();
    if(linked)inspect(linked,field);
  }
}
async function refreshAgents(){
  const list=$('agent-list');
  try{
    const agents=await get('/api/agents');
    const labels={leased:'Implementing',submitted:'Awaiting validation',accepted:'Build verified',
                  blocked:'Blocked',failed:'Build failed',expired:'Lease expired',ready:'Queued'};
    const rows=agents.map(agent=>{
      const card=el('article',undefined,'implementation');
      const counts=agent.counts||{},done=counts.committed||0,total=Object.values(counts).reduce((a,b)=>a+b,0);
      const state=agent.measured?'Measured':counts.blocked?'Blocked':counts.leased?'Running matched jobs':
                  total&&done===total?'Predictions ready':labels[agent.state]||agent.state;
      const backend=agent.backend==='builtin'?'Built-in operator':agent.backend||'Implementation';
      const title=el('div',undefined,'implementation-title');
      title.append(el('strong',agent.run+' · '+backend+' · '+agent.family),el('strong',state));
      card.append(title,el('h3',agent.question));
      const details=[agent.arms.join(' / ')];
      if(agent.revision)details.push('Revision '+agent.revision.slice(0,10));
      if(agent.reported_tokens!=null&&agent.backend!=='builtin')details.push(agent.reported_tokens.toLocaleString()+' tokens');
      if(agent.started)details.push(new Date(agent.started*1000).toLocaleString());
      card.append(el('p',details.join(' · ')));
      if(total){
        const meter=el('progress');
        meter.value=done;meter.max=total;
        meter.setAttribute('aria-label','Completed verification jobs');
        card.append(meter,el('p',done+' / '+total+' matched jobs · '+agent.images+' predictions · '+
             Math.round(agent.seconds)+' s elapsed · '+Math.round(agent.cpu_seconds)+' CPU s in completed steps'));
      }
      if(agent.measured){
        const m=agent.measured;
        card.append(el('p',m.identical_scores+' / '+m.images+' exactly matching maps · '+
             m.identical_thresholds+' matching thresholds · '+m.changed_binary_pixels+' changed mask pixels'));
      }
      if(agent.reason)card.append(el('p','Last recorded problem · '+agent.reason));
      return card;
    });
    list.replaceChildren(...rows);
    if(!agents.length)list.append(el('div','No implementation tasks have been issued.','empty'));
  }catch{
    list.textContent='Agent activity is unavailable.';
  }
}
async function refresh(){refreshAgents();try{const id=$('runs').value;if(!id)return;const data=await get('/api/runs/'+encodeURIComponent(id));if($('runs').value!==id)return;render(data);$('connection').textContent='Updated '+new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'});$('error').hidden=true}catch(e){$('error').hidden=false;$('error').textContent=e.message;$('connection').textContent='Connection interrupted'}}
async function init(){try{const runs=await get('/api/runs');runs.sort((a,b)=>a.started-b.started);$('runs').replaceChildren(...runs.map(r=>option(r.id,r.id)));if(!runs.length){$('title').textContent='No active run';$('summary').textContent='Archived comparisons are under Run history.';$('connection').textContent='Connected';setTimeout(init,5000);return}const requested=new URLSearchParams(location.search).get('run');$('runs').value=runs.some(r=>r.id===requested)?requested:runs.at(-1).id;$('runs').onchange=()=>{selected=null;renderKey='';reviewToken++;$('review').hidden=true;$('image-detail').hidden=true;$('image-empty').hidden=false;history.replaceState(null,'','?run='+encodeURIComponent($('runs').value));refresh()};for(const id of ['search','phase','metric'])$(id).onchange=()=>{
  if(id!=='metric'){
    selected=null;
    $('image-detail').hidden=true;
    $('image-empty').hidden=false;
    $('review').hidden=true;
    reviewToken++;
  }
  matrix()
};await refresh();setInterval(refresh,3000);setInterval(async()=>{try{const runs=await get('/api/runs');const chosen=$('runs').value;runs.sort((a,b)=>a.started-b.started);$('runs').replaceChildren(...runs.map(r=>option(r.id,r.id)));$('runs').value=chosen}catch{}},15000)}catch(e){$('error').hidden=false;$('error').textContent=e.message}}

function renderComparisons(data){
  $('comparisons').hidden=data.profile!=='study';
  if($('comparisons').hidden)return;
  pairedTable(data,'inner','paired');
  pairedTable(data,'confirmation','second-draw');
  $('experiments').hidden=!data.trials?.length;
  if(data.trials?.length){
    const table=el('table'),head=el('tr');
    for(const title of ['Sealed','Parent','Rank loss in','Fits','Inspect'])head.append(el('th',title));
    table.append(head);
    for(const trial of data.trials){
      const jobs=data.jobs.filter(j=>j.phase==='adaptive'&&j.search===trial.search&&trial.methods.includes(j.method));
      const completed=jobs.filter(j=>j.state==='committed').length;
      const row=el('tr'),cell=el('td'),button=el('button','Image scores');
      button.onclick=()=>{
        $('search').value=trial.search;
        $('phase').value='adaptive';
        $('phase').dispatchEvent(new Event('change'));
        $('scores').scrollIntoView();
      };
      cell.append(button);
      row.append(el('th',trial.search),el('td',trial.parent),el('td',trial.trigger.join(', ')),
        el('td',completed+' / '+jobs.length),cell);
      table.append(row);
    }
    $('trial-plan').replaceChildren(table);
    pairedTable(data,'adaptive','adaptive-effects');
  }
  renderProbes(data);
  renderSmoothing(data);
}
function renderProbes(data){
  const pp=x=>x==null?'Unavailable':changeText(x);
  function tableWithHead(titles){
    const table=el('table'),header=el('tr');
    for(const title of titles)header.append(el('th',title));
    table.append(header);
    return table;
  }
  function appendRow(table,values){
    const row=el('tr');
    for(const v of values)row.append(el('td',v));
    table.append(row);
    return row;
  }
  const contrast=(data.trials||[]).filter(t=>t.contrast);
  $('contrast-probe').hidden=!contrast.length;
  const table=tableWithHead(['Sealed','Parent','Faint reach','Half contrast','Retention','Recovery','Half contrast','Retention']);
  for(const {search,parent,contrast:c} of contrast){
    appendRow(table,[search,parent,...[c.original.F,c.half.F,c.F_retention,c.original.R,c.half.R,c.R_retention].map(pp)]);
  }
  $('contrast-table').replaceChildren(table);
  $('grid-probe').hidden=!data.grid?.length;
  $('grid-tables').replaceChildren(...(data.grid||[]).map(probe=>{
    const card=el('article',undefined,'panel table-wrap');
    card.append(el('h4',probe.search+' sealed · Triggered in '+probe.trigger.join(', ')));
    if(!probe.regions.length){
      card.append(el('p','Awaiting all four regions.'));
      return card;
    }
    const t=tableWithHead(['Region','Images','Interior routes','Original','7 px','14 px','Seam routes','7 px','14 px','Follow-up']);
    for(const {fold,fields,counts,comparisons:c,actions} of probe.regions){
      const interior=['W+E vs W','W+E@7 vs W','W+E@14 vs W'].map(k=>pp(c[k].interior.P));
      const seam=['W+E@7 vs W+E','W+E@14 vs W+E'].map(k=>pp(c[k].seam.P));
      appendRow(t,[fold,fields.join(', '),counts.interior.join(' / '),...interior,counts.seam.join(' / '),...seam,actions.join(', ')||'None']);
    }
    card.append(t);
    return card;
  }));
  $('interventions').replaceChildren(...data.interventions.map(row=>{
    const card=el('article',undefined,'panel table-wrap');
    const action=row.action==='overlap'?'Overlapping cores':'Averaged predictions';
    const heading=el('h4',action+' · '+row.search+' sealed');
    const effect=Object.entries(row.summary.triggering).map(([group,value])=>group+' '+pp(value)).join(', ');
    const button=el('button','Compare masks and review positions');
    button.onclick=()=>{
      $('search').value=row.search;
      $('phase').value='maps';
      $('phase').onchange();
      const first=current.maps.find(j=>j.fold===row.trigger[0]&&j.search===row.search&&j.method===row.method);
      if(first)inspect(first,Object.keys(first.receipt.fields)[0]);
      $('matrix').scrollIntoView({block:'center'});
    };
    const t=tableWithHead(['Versus','Region','Dice','Precision','Recall','Recovery','Faint reach','Route','Seam','Interior','Q10']);
    for(const [against,result] of Object.entries(row.summary.comparisons)){
      for(const [region,values] of [...Object.entries(result.regions),['Mean',result.mean]]){
        const zone=region==='Mean'?result.zones.mean:result.zones.regions[region];
        const line=appendRow(t,[against,region,...[values.dice,values.precision,values.recall,values.R,values.F,values.P,
          zone.seam.P,zone.interior.P,values.Q10].map(pp)]);
        if(region==='Mean')line.className='overall';
      }
    }
    card.append(heading,el('p','Change in '+row.summary.endpoint+' route preference versus '+row.parent+
      ' in the triggering region · '+effect),button,t);
    return card;
  }));
}
function pairedTable(data,phase,target){
  const metrics=['dice','precision','recall'];
  const table=el('table'),head=el('tr');
  for(const title of ['Sealed','Comparison','Dice','Precision','Recall'])head.append(el('th',title));
  table.append(head);
  for(const group of Object.keys(groups)){
    const folds=Object.keys(groups).filter(f=>f!==group);
    const jobs=data.jobs.filter(j=>j.search===group&&j.phase===phase&&j.state==='committed');
    const reference=phase==='adaptive'?data.jobs.filter(j=>j.search===group&&j.phase==='inner'&&j.state==='committed'):[];
    const lookup=(m,f)=>[...jobs,...reference].find(j=>j.method===m&&j.fold===f)?.receipt?.fields;
    const pairs=phase==='adaptive'?data.trials.filter(t=>t.search===group).flatMap(t=>{
      const [candidate,control]=t.methods;
      return [[candidate,t.parent],[control,t.parent],[candidate,control],...(t.parent==='W'?[]:[[candidate,'W']])];
    }):phase==='inner'?[['W','L'],['W+E','W'],['W+E','E']]:
      [...new Set(jobs.map(j=>j.method))].filter(m=>m!=='W').map(m=>[m,'W']);
    for(const [a,b] of pairs){
      if(!folds.every(f=>groups[f].every(k=>lookup(a,f)?.[k]&&lookup(b,f)?.[k])))continue;
      const row=el('tr'); row.append(el('th',group),el('td',a+' vs '+b));
      for(const metric of metrics){
        const effects=folds.map(f=>mean(groups[f].map(k=>{
          const x=lookup(a,f)[k][metric],y=lookup(b,f)[k][metric];
          return x==null||y==null?NaN:x-y;
        })));
        row.append(el('td',effects.every(Number.isFinite)?changeText(mean(effects)):'Unavailable'));
      }
      table.append(row)
    }
  }
  $(target).replaceChildren(table.rows.length>1?table:el('p','Waiting for four matched regions.'));
}
function renderSmoothing(data){
  const results=$('smoothing');results.replaceChildren();
  for(const c of data.comparisons||[]){
    const article=el('article',undefined,'panel');
    article.append(el('h3',c.search+' sealed\u00a0\u00b7 '+c.parent+' parent'));
    for(const [scale,value] of Object.entries(c.scales)){
      const m=value.smoothing.mean;
      const text=x=>x==null?'Unavailable':changeText(x);
      const effects=Object.entries(value.smoothing.regions);
      const gained=effects.filter(([,r])=>r.R>0||r.F>0);
      const unknown=gained.filter(([,r])=>r.Err==null).map(([region])=>region);
      const review=value.review;
      const placement=review?.actions.M||value.triggering_regions;
      let note=placement.length?'Higher paired error after a reach gain in '+placement.join(', ')+'.':
               !gained.length?'No region improved recovery or faint-site reach.':
               'No measured rise in paired error where reach improved.';
      if(unknown.length)note+=' Shared-site error unavailable in '+unknown.join(', ')+'.';
      if(review?.placement||value.placement)note+=' Placement tested with unchanged search scores.';
      article.append(el('strong',scale+' nm smoothing'),
        el('p','Dice '+text(m.dice)+'\u00a0\u00b7 Precision '+text(m.precision)+'\u00a0\u00b7 Recall '+text(m.recall)),
        el('p','Recovery '+text(m.R)+'\u00a0\u00b7 Faint-site reach '+text(m.F)+'\u00a0\u00b7 Route preference '+text(m.P)),
        el('p',note));
      if(review){
        const q=review.mean;
        article.append(el('p','Retrieval · 5 slots '+text(q.Q5)+' · 10 slots '+text(q.Q10)+' · 20 slots '+text(q.Q20)));
        const affected=Object.entries(review.regions).filter(([,info])=>info.retrieval_loss||info.faint_gain_without_retrieval);
        for(const [region,info] of affected){
          article.append(el('p',region+' · '+(info.retrieval_loss?'Fewer targets retrieved':'No increase in retrieval')+
            (info.stages.first?' · First net loss at '+info.stages.first:'. No stage lost more targets than it gained.')));
        }
      }
    }
    results.append(article)
  }
  if(!results.children.length)results.append(el('p','Waiting for calibrated map comparisons.'));
}
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
async function journey(){
  try{
    const d=await get('/api/journey');
    const figure=$('reference');
    if(d.figure&&figure.hidden){figure.querySelector('img').src='/figure.jpg';figure.hidden=false}
    const pitches=Object.values(d.pitch);
    $('calibration').textContent=pitches.length+' marked fields · 2048 × 2048 pixels. Each field uses its NeXus calibration, ranging from '+Math.min(...pitches).toFixed(2)+' to '+Math.max(...pitches).toFixed(2)+' nm per pixel.';
    if(!$('history').children.length)for(const run of d.archives){
      const card=el('article',undefined,'panel');
      card.append(el('h3',run.id),el('p',run.scope));
      const table=el('table'),head=el('tr');
      for(const text of ['Method','Dice','Precision','Recall'])head.append(el('th',text));
      table.append(head);
      for(const m of ['L','W','E','W+E']){
        const jobs=Object.entries(run.fields).filter(([k])=>k.split('/')[3]===m);
        if(!jobs.length)continue;
        const row=el('tr');row.append(el('th',m));
        for(const metric of ['dice','precision','recall']){
          const regions=jobs.map(([,fields])=>Object.values(fields).map(f=>f[metric]));
          const valid=regions.length===Object.keys(run.regions).length&&regions.flat().every(Number.isFinite);
          row.append(el('td',valid?(100*mean(regions.map(mean))).toFixed(2)+'%':'Incomplete'));
        }
        table.append(row)
      }
      card.append(table);$('history').append(card);
    }
    const p=d.progress;
    $('extraction').textContent=!p?'':p.state==='complete'?'Frozen encoder · '+p.fields_complete+' fields processed':'Frozen encoder · '+p.fields_complete+' / '+p.fields_total+' fields complete · '+p.field+' · '+p.tiles_done+' / '+p.tiles_total+' tiles';
  }catch(e){$('extraction').textContent=e.message}
}
journey();setInterval(journey,3000);init();
