const $=id=>document.getElementById(id);
const params=new URLSearchParams(location.search);
function el(tag,text,cls){
  const n=document.createElement(tag);
  if(text!=null)n.textContent=text;
  if(cls)n.className=cls;
  return n;
}
function link(label,href,cls){
  const a=el('a',label,cls);
  a.href=href;
  return a;
}
function ref(label,url){
  const a=link(label,url);
  a.target='_blank';
  a.rel='noopener noreferrer';
  return a;
}
const route=(area,view='findings',thread)=>'/research?'+new URLSearchParams({area,view,...(thread?{thread}:{})});
const status=s=>el('span',s,'status '+s.toLowerCase());
const pct=x=>x==null?'Unavailable':(x*100).toFixed(2)+'%';
function delta(x,units=' pp'){
  if(x==null)return 'Unavailable';
  if(x!==0&&Math.abs(x)<0.00005)return (x>0?'+':'−')+'<0.01'+units;
  return (x>0?'+':'')+(100*x).toFixed(2)+units;
}
const tone=x=>x==null||x===0?'':x>0?'positive':'negative';
const metric=(label,value,colour='')=>{
  const node=el('div');
  node.append(el('small',label),el('strong',value,colour));
  return node;
};
function title(text,tag){
  const row=el('div',null,'row');
  row.append(el('h2',text));
  if(tag)row.append(status(tag));
  return row;
}
function prose(label,text,cls){
  const node=el('div',null,cls);
  node.append(el('h3',label),el('p',text));
  return node;
}
function details(label){
  const node=el('details');
  node.append(el('summary',label));
  return node;
}
let data,area,topics,thread;

function matrix(effects){
  const wrap=el('div',null,'scroll'),table=el('table'),tr=el('tr');
  for(const h of ['Comparison','Parent Dice','New Dice','Change','Relative','Precision Δ','Recall Δ','Wins']){
    const th=el('th',h);
    th.scope='col';
    tr.append(th);
  }
  const head=el('thead'),body=el('tbody');
  head.append(tr);
  for(const r of effects){
    const row=el('tr'),name=el('td',r.name);
    name.append(el('small',r.scope));
    row.append(name,el('td',pct(r.parent.dice)),el('td',pct(r.candidate.dice)),
      el('td',delta(r.delta.dice),tone(r.delta.dice)),el('td',delta(r.relative,'%'),tone(r.relative)),
      el('td',delta(r.delta.precision),tone(r.delta.precision)),el('td',delta(r.delta.recall),tone(r.delta.recall)),
      el('td',r.wins+' / '+Object.keys(r.regions).length));
    body.append(row);
  }
  table.append(head,body);
  wrap.append(table);
  return wrap;
}

function comparison(){
  const result=data.comparison;
  const best=data.best_fixed, bestFields=data.best_fixed_images||{};
  const availableBest=best&&Object.keys(bestFields).length>0;
  const compareBest=availableBest&&params.get('compare')==='best';
  const rows=compareBest?Object.fromEntries(Object.entries(bestFields).map(([field,changed])=>{
    const parent=result.fields[field].changed;
    const delta=Object.fromEntries(['dice','precision','recall'].map(key=>[key,
      Number.isFinite(parent[key])&&Number.isFinite(changed[key])?changed[key]-parent[key]:null]));
    return [field,{parent,changed,delta}];
  })):result.fields;
  const node=el('section',null,'resultCard');
  node.id='fields';
  node.append(title(compareBest?best.title:'Compare archived grids'));
  const fields=Object.keys(rows);
  const ordered=[...fields].sort((a,b)=>rows[a].delta.dice-rows[b].delta.dice);
  const primary=el('select'),secondary=el('select');
  const choice=(value,label)=>{
    const option=el('option',label);
    option.value=value;
    return option;
  };
  for(const field of fields){
    const label=field+' ('+delta(rows[field].delta.dice)+' Dice)';
    primary.append(choice(field,label));
  }
  primary.value=fields.includes(params.get('field'))?params.get('field'):ordered[0];

  function compareOptions(selected){
    secondary.replaceChildren(choice('','No second field'));
    for(const field of fields.filter(field=>field!==primary.value)){
      secondary.append(choice(field,field+' ('+delta(rows[field].delta.dice)+' Dice)'));
    }
    secondary.value=fields.includes(selected)&&selected!==primary.value?selected:'';
  }
  const requested=params.get('compareField');
  compareOptions(requested??ordered.findLast(field=>field!==primary.value));
  const controls=el('div',null,'comparison-controls');
  for(const [label,control] of [['Field',primary],['Compare with',secondary]]){
    const wrapper=el('label',label);
    control.setAttribute('aria-label',label);
    wrapper.append(control);
    controls.append(wrapper);
  }
  const other=link(compareBest?'Compare archived grids':'Compare best with archive','');
  if(availableBest)controls.append(other);
  node.append(controls);

  const layers=[['image','Original image'],['reference','Reference drawing'],...(compareBest?
    [['overlap','Archived overlap'],['best','Best fixed candidate']]:
    [['original','W+E'],['overlap','Overlapping tiles'],['changes','Pixel changes']])];
  const table=el('table',null,'field-matrix'),head=el('thead'),body=el('tbody');
  const header=el('tr');
  for(const label of ['Field',...layers.map(([,label])=>label)]){
    const cell=el('th',label);
    cell.scope='col';
    header.append(cell);
  }
  head.append(header);
  table.append(head,body);
  const viewport=el('div',null,'field-viewport');
  viewport.tabIndex=0;
  viewport.setAttribute('role','region');
  viewport.setAttribute('aria-label','Field comparison image grid');
  viewport.append(table);
  node.append(viewport);

  function renderRow(field){
    const record=rows[field],d=record.delta;
    const group=Object.keys(result.groups).find(g=>result.groups[g].test.includes(field));
    const base='/api/overlap?field='+encodeURIComponent(field)+'&layer=';
    const row=el('tr'),summary=el('th',null,'field-score');
    row.dataset.field=field;
    summary.scope='row';
    summary.append(el('strong',field),el('small',group+' held out'),
      el('strong','Dice '+delta(d.dice),tone(d.dice)),
      el('small',pct(record.parent.dice)+' → '+pct(record.changed.dice)),
      el('small','Precision '+delta(d.precision),tone(d.precision)),
      el('small','Recall '+delta(d.recall),tone(d.recall)));
    if(data.images&&!compareBest){
      const download=link('Download mask',base+'mask');
      download.download=result.run+'-'+field+'-overlap.png';
      summary.append(download);
    }
    row.append(summary);
    for(const [layer,label] of layers){
      const cell=el('td');
      const source=layer==='best'?'/api/trial-image?'+new URLSearchParams({trial:best.trial,arm:best.arm,field}):
        data.images?base+layer:null;
      if(!source){
        cell.append(el('span','Image unavailable','image-missing'));
      }else{
        const img=el('img'),a=ref('',source);
        a.setAttribute('aria-label','Open '+field+' '+label.toLowerCase()+' at native resolution');
        img.alt=field+' '+label.toLowerCase();
        img.src=source+'&preview=1';
        img.onerror=()=>a.replaceWith(el('span','Image unavailable','image-missing'));
        a.append(img);
        cell.append(a);
      }
      row.append(cell);
    }
    return row;
  }

  function render(){
    const existing=new Map([...body.rows].map(row=>[row.dataset.field,row]));
    body.replaceChildren(...[primary.value,secondary.value].filter(Boolean)
      .map(field=>existing.get(field)||renderRow(field)));
    if(availableBest){
      const target=new URL(location.href);
      target.searchParams.set('field',primary.value);
      target.searchParams.set('compareField',secondary.value);
      if(compareBest)target.searchParams.delete('compare');
      else target.searchParams.set('compare','best');
      target.hash='fields';
      other.href=target;
    }
  }
  function select(){
    const url=new URL(location.href);
    url.searchParams.set('field',primary.value);
    url.searchParams.set('compareField',secondary.value);
    url.hash='fields';
    history.replaceState({},'',url);
    render();
  }
  let selectedField=primary.value;
  primary.onchange=()=>{
    const second=secondary.value;
    compareOptions(second===primary.value?selectedField:second);
    selectedField=primary.value;
    select();
  };
  secondary.onchange=select;
  render();

  const legends=el('div',null,'comparison-legends');
  for(const [label,colors] of [
    ['Predictions',[['#25e6a9','Agreement'],['#ffa22c','Missed drawing'],['#ea558a','Outside drawing']]],
    ...(!compareBest?[['Pixel changes',[['#25e6a9','Recovered'],['#ffa22c','Lost'],['#ea558a','Added outside drawing'],['#5896ff','Removed outside drawing']]]]:[])
  ]){
    const row=el('div',null,'legend');
    row.append(el('strong',label));
    for(const [color,text] of colors){
      const chip=el('span',text);
      chip.style.setProperty('--chip',color);
      row.append(chip);
    }
    legends.append(row);
  }
  node.append(legends);
  if(compareBest)return node;
  const detailsNode=details('Pixel counts by field');
  const counts=el('table'),countHeader=el('tr'),countBody=el('tbody');
  for(const name of ['Field','Recovered','Lost','Added outside drawing','Removed outside drawing']){
    const cell=el('th',name);
    cell.scope='col';
    countHeader.append(cell);
  }
  for(const field of fields){
    const row=el('tr'),label=el('th',field),record=result.fields[field];
    label.scope='row';
    row.append(label,...['recovered','lost','new_unmarked','removed_unmarked'].map(key=>el('td',record[key].toLocaleString())));
    countBody.append(row);
  }
  const countHead=el('thead'),countWrap=el('div',null,'scroll');
  countHead.append(countHeader);
  counts.append(countHead,countBody);
  countWrap.append(counts);
  detailsNode.append(countWrap);
  node.append(detailsNode);
  return node;
}

function interaction(match){
  const panel=el('section',null,'resultCard');
  panel.append(title('Brightness interaction'),
    el('p',match.search+' excluded · '+Object.keys(match.record.coordinates).length+' matched folds · Seed offset '+match.offset+'. The interaction is the joint gain minus the native gain.'));
  for(const arm of match.record.interactions){
    const native=arm.first_only,joint=arm.over_second;
    const group=el('div',null,'factorCard');
    const heading=el('div',null,'row');
    heading.append(el('strong',arm.first),el('strong',delta(arm.interaction)+' interaction',tone(arm.interaction)));
    group.append(heading);
    for(const [name,pair] of [[arm.base,native],[arm.second,joint]]){
      const row=el('div',null,'factorLine');
      row.append(el('strong',name),el('span',pct(pair.parent.dice)+' → '+pct(pair.candidate.dice)),
        el('strong',delta(pair.delta.dice),tone(pair.delta.dice)),el('small',delta(pair.relative,'%')+' relative'));
      group.append(row);
    }
    group.append(el('small',Object.entries(arm.regions).map(([id,d])=>id+' '+delta(d)).join('   ·   ')));
    panel.append(group);
  }
  panel.append(el('p','Global scaling is a matched control. These results reuse the recorded training draws. No other search had all six methods.'));
  return panel;
}

function localizationPanel(){
  const design=thread.registration.design, result=thread.outcome.results;
  const cards=data.native_images?.[thread.trial]||{};
  const panel=el('section',null,'resultCard');
  panel.id='profiles';
  panel.append(title('Compare profile placement'),el('p',thread.decision));
  const controls=el('div',null,'comparison-controls');
  const menu=(label,options,preferred)=>{
    const wrapper=el('label',label),select=el('select');
    select.setAttribute('aria-label',label);
    for(const [value,label] of options){
      const option=el('option',label);
      option.value=value;
      select.append(option);
    }
    if(options.some(([value])=>value===preferred))select.value=preferred;
    wrapper.append(select);
    controls.append(wrapper);
    return select;
  };
  const names={middle:'Block 6',adjacent:'Blocks 6 and 9',aligned:'Aligned',perpendicular:'Perpendicular',
    shuffled:'Shuffled',isotropic:'Isotropic',contrast:'Contrast only'};
  const formats=Object.keys(result.fields).sort();
  const draw=menu('Training draw',design.draws.map((d,i)=>[d.trial,'Draw '+(i+1)]),params.get('draw'));
  const guard=design.guard.find(f=>result.draws[draw.value].tests?.guard[f]===false);
  const field=menu('Field',formats.map(f=>[f,f]),params.get('field')||guard||design.guard[0]);
  const baseline=menu('Compare with',design.arms.filter(a=>a!==design.primary).map(a=>[a,names[a]]),
                      params.get('control')||design.reference);
  const views=el('div',null,'profile-images'),metrics=el('div',null,'scroll');
  const note=el('p',null,'muted'),legend=el('div',null,'legend');
  for(const [colour,label] of [['#25e6a9','Agreement'],['#ffa22c','Missed drawing'],['#ea558a','Outside drawing']]){
    const chip=el('span',label);
    chip.style.setProperty('--chip',colour);
    legend.append(chip);
  }
  panel.append(controls,views,legend,metrics,note);
  const number=x=>x==null?'Unavailable':x.toFixed(3);
  const change=x=>x==null?'Unavailable':(x>0?'+':'')+number(x);
  function render(){
    const f=field.value,n=draw.value,a=baseline.value,b=design.primary;
    const row=result.fields[f][n],card=cards[f],table=el('table');
    const arms=Object.entries(card?.arms||{}).filter(([,v])=>v.source_trial===n);
    views.replaceChildren();
    for(const method of [a,b]){
      const figure=el('figure'),caption=el('figcaption');
      const selected=arms.find(([,v])=>v.method===method);
      const native=row.deployed[method];
      if(selected){
        const url='/api/trial-image?'+new URLSearchParams({trial:thread.trial,field:f,arm:selected[0]});
        const anchor=ref('',url),img=el('img');
        img.alt=f+' · '+names[method]+' · '+draw.selectedOptions[0].text+' · frozen cutoff';
        img.src=url+'&preview=1';
        img.onerror=()=>anchor.replaceWith(el('span','Image unavailable','image-missing'));
        anchor.append(img);
        figure.append(anchor);
      }
      caption.append(el('strong',names[method]+' · Dice '+pct(native.dice)),
        el('small','Training cutoff '+number(native.threshold)+' · '+native.reached.toLocaleString()+' profiles reached'));
      figure.append(caption);
      views.append(figure);
    }
    legend.hidden=!arms.length;
    const headers=el('tr');
    headers.append(...['Operating point',names[a]+' error','Aligned error','Error Δ','Reach Δ','Dice Δ'].map(t=>el('th',t)));
    table.append(headers);
    for(const [label,values] of [['Frozen cutoff',row.deployed],['Recall '+pct(design.policy.target),
          Object.fromEntries([a,b].map(k=>[k,row.matched[k].metrics]))]]){
      const tr=el('tr'),left=values[a],right=values[b];
      const diff=k=>left[k]==null||right[k]==null?null:right[k]-left[k];
      const error=diff('Err');
      tr.append(el('th',label),el('td',number(left.Err)),el('td',number(right.Err)),
        el('td',change(error),error==null?'':tone(-error)),el('td',delta(diff('reach'))),
        el('td',delta(diff('dice')),tone(diff('dice'))));
      table.append(tr);
    }
    metrics.replaceChildren(table);
    const shared=row.shared[a];
    note.textContent='Lower contrast error is better. Changes show aligned minus '+names[a]+'. '+
      (shared.available?'On '+shared.count.toLocaleString()+' shared profiles, the error change at equal recall was '+
        change(shared.difference)+' grey levels. ':'The shared-site estimate is unavailable. ')+
      'Only frozen cutoffs produce the masks shown. Equal recall uses the drawing for diagnosis.';
  }
  controls.onchange=()=>{
    const url=new URL(location.href);
    for(const [key,value] of [['draw',draw.value],['field',field.value],['control',baseline.value]])url.searchParams.set(key,value);
    url.hash='profiles';
    history.replaceState({},'',url);
    render();
  };
  render();
  return panel;
}

function trialProgress(summary){
  const name=thread.trial;
  if(!name||thread.outcome||thread.status==='Unresolved')return;
  const live=el('section',null,'trialProgress');
  live.setAttribute('aria-live','polite');
  const badge=summary.querySelector('.status');
  summary.append(live);
  function render(trials,queue=[]){
    const info=trials.find(t=>t.id===name&&t.registration===thread.registration.identity);
    const waiting=queue.find(t=>t.id===name&&t.registration===thread.registration.identity);
    if(!info){
      if(waiting){
        badge.textContent='Queued';
        badge.className='status queued';
        const text=waiting.occupied>=waiting.capacity?
          'All '+waiting.capacity+' numeric slots are in use. The supervisor will start this study when a slot opens.':
          'Waiting for the supervisor to start the study.';
        live.replaceChildren(el('p',text));
      }else if(badge.classList.contains('queued')){
        badge.textContent='Registered';
        badge.className='status registered';
        live.replaceChildren();
      }
      return;
    }
    live.replaceChildren();
    const step=info.stages.find(s=>s.phase===info.current?.phase)||info.stages.at(-1);
    badge.textContent=info.status.charAt(0).toUpperCase()+info.status.slice(1);
    badge.className='status '+info.status;
    if(info.status==='complete'){
      live.append(link('Open the released comparison →',location.pathname+location.search));
      return;
    }
    if(!step)return;
    const labels={allocation:'Check training weights',fit:'Train classifiers',reference:'Verify parent',
      bank:'Collect training examples',project:'Project training fields',
      extract:'Extract transposed views',
      bound:'Bound the possible weight changes',training:'Reproduce training projections',
      verify:'Check schedules and original heads',pilot:'Time training projections and calibration',
      measure:'Measure training diagnostics and storage',
      calibrate:'Calibrate thresholds',predict:'Seal predictions',evaluate:'Measure agreement'};
    const title=labels[step.phase]||step.phase, row=el('div',null,'trialStage');
    const track=el('progress');
    track.max=step.total;
    track.value=step.done;
    track.setAttribute('aria-label',title);
    row.append(el('strong',title),el('span',step.done+' / '+step.total));
    live.append(row,track);
    if(info.current){
      const operator=thread.registration?.design?.operator;
      const {fold,method}=info.current;
      const location=operator==='serial-transfer'?'Serial face '+fold:
        operator==='native-boundary'?'Profile field '+fold:fold+' held out';
      const task=operator==='reference-recognition'&&['project','bank'].includes(step.phase)?
        'Training field '+method:method;
      live.append(el('small',[location,task].join(' · ')));
    }
    if(step.blocked)live.append(el('small',step.blocked+' jobs require attention.'));
  }
  render(data.trials||[],data.trial_queue);
  async function update(){
    if(!live.isConnected)return;
    if(!document.hidden){
      try{
        const response=await fetch('/api/overview',{cache:'no-store'});
        if(!response.ok)throw Error();
        const snapshot=await response.json();
        render(snapshot.trials,snapshot.trial_queue);
        if(live.querySelector('a'))return;
      }catch{
        live.replaceChildren(el('small','Live progress is unavailable. Reconnecting…'));
        badge.textContent='Last known state';
        badge.className='status paused';
      }
    }
    setTimeout(update,10000);
  }
  setTimeout(update,10000);
}

function scoredQuestion(summary){
  const q=thread.trigger;
  const v=thread.outcome?.results;
  const effect=v?.comparisons[v.control].estimate;
  const row=el('div',null,'metricRow');
  row.append(metric('Parent Dice',pct(q.current.dice)));
  if(effect){
    row.append(metric('New Dice',pct(effect.candidate.dice)),metric('Change',delta(effect.delta.dice),tone(effect.delta.dice)),
      metric('Relative',delta(effect.relative,'%'),tone(effect.relative)));
  }else{
    row.append(metric('Parent precision',pct(q.current.precision)),metric('Parent recall',pct(q.current.recall)),
      metric('Planned fits',q.fits));
  }
  summary.id='scoredQuestion';
  summary.append(el('small','Five regions · Nine reused drawings · '+thread.method),row);
  trialProgress(summary);
  if(effect)summary.append(el('p',thread.decision));
  if(thread.arm_scores?.length){
    const wrap=el('div',null,'scroll'),table=el('table'),head=el('thead'),body=el('tbody');
    wrap.id='readouts';
    const header=el('tr');
    for(const label of ['Readout','Role','Dice','Precision','Recall','Dice Δ','Relative','Wins']){
      header.append(el('th',label));
    }
    head.append(header);
    for(const arm of thread.arm_scores){
      const item=el('tr');
      item.dataset.arm=arm.arm;
      item.append(el('th',arm.title),el('td',arm.role),el('td',pct(arm.scores.dice)),
        el('td',pct(arm.scores.precision)),el('td',pct(arm.scores.recall)),
        el('td',delta(arm.delta.dice),tone(arm.delta.dice)),el('td',delta(arm.relative,'%')),
        el('td',arm.wins+' / '+Object.keys(effect.regions).length));
      body.append(item);
    }
    table.append(head,body);
    wrap.append(table);
    summary.append(wrap,el('small','Overlap grid · Changes and wins compare each arm with the same parent. Only the primary can pass this study.'));
  }
  const reasons=details('Why test this change?');
  reasons.open=!effect;
  if(q.signal){
    const factor=q.branch==='representation'?'Using block 6 instead of block 12':'Giving difficult examples more weight';
    const pairs=q.signal.contrasts;
    reasons.append(el('p',factor+' improved mean Dice with and without centerline supervision. '+
      'Recall fell under both training objectives in '+q.signal.regional_losses.join(', ')+'.'));
    const strip=el('div',null,'regionSignal');
    for(const [id,v] of Object.entries(pairs.centerline.regions)){
      const box=el('div');
      const other=pairs.untreated.regions[id];
      box.append(el('strong',id),el('span',delta(v.recall),tone(v.recall)),
        el('span',delta(other.recall),tone(other.recall)));
      strip.append(box);
    }
    reasons.append(strip,el('small','Recall change by region. The first row uses centerline supervision. The second omits it.'));
  }else for(const line of q.evidence)reasons.append(el('p',line));
  reasons.append(prose('Comparison',thread.control));
  if(thread.falsifier)reasons.append(prose('What would rule it out?',thread.falsifier));
  reasons.append(link('Inspect the parent experiment →',route(topics[thread.prior].area,'findings',thread.prior)));
  summary.append(reasons);
}

function serialQuestion(summary){
  const d=thread.registration.design, r=thread.outcome?.results;
  const row=el('div',null,'metricRow');
  row.append(metric('Prior Dice',pct(d.serial_baseline.dice)));
  if(r){
    const effect=r.comparisons[d.primary+'-vs-prior'];
    row.append(metric('Primary Dice',pct(r.scores[d.primary].dice)),
      metric('Change',delta(effect.delta.dice),tone(effect.delta.dice)),
      metric('Relative',delta(effect.relative.dice,'%'),tone(effect.relative.dice)));
  }else{
    row.append(metric('Prior precision',pct(d.serial_baseline.precision)),
      metric('Prior recall',pct(d.serial_baseline.recall)),metric('New fits',d.limits.max_fits));
  }
  summary.id='serialQuestion';
  summary.append(el('small','SBF-SEM · One marked face '+d.held+' · '+thread.method),row);
  trialProgress(summary);
  if(r)summary.append(el('p',thread.decision));
  const reasons=details('How is the transfer judged?');
  reasons.open=!r;
  reasons.append(el('p',thread.prediction),el('p',thread.falsifier),
    link('Inspect the TEM comparison →',route(topics[thread.prior].area,'findings',thread.prior)));
  summary.append(reasons);
}

function evidenceQuestion(summary){
  summary.id='evidenceQuestion';
  const result=thread.outcome?.results;
  const design=thread.registration?.design;
  const row=el('div',null,'metricRow');
  summary.append(el('small',thread.method));
  if(result&&thread.effects.length){
    const effect=thread.effects.at(-1);
    row.append(metric('Parent Dice',pct(effect.parent.dice)),metric('New Dice',pct(effect.candidate.dice)),
      metric('Change',delta(effect.delta.dice),tone(effect.delta.dice)),
      metric('Relative',delta(effect.relative,'%'),tone(effect.relative)));
  }else if(result&&design?.operator==='spatial-cost'){
    const {measurement,forecast}=result;
    row.append(metric('Costed fold',measurement.fold),metric('Fits reused if admitted',measurement.fits),
      metric('Training cutoffs',measurement.cutoffs),
      metric('Time with margin',(forecast.request.wall_seconds/3600).toFixed(2)+' h'));
  }else if(result&&design?.operator==='pairing-pilot'){
    const {forecast,measurement}=result;
    row.append(metric('Training cutoffs',measurement.timing.units.matched_arm_grids),
      metric('Fits projected',forecast.fits),metric('Time with margin',(forecast.request.wall_seconds/3600).toFixed(2)+' h'),
      metric('Storage with margin',(forecast.request.bytes/1e9).toFixed(2)+' GB'));
  }else if(result&&design?.operator==='censored-ranking'){
    const {scores,effects,ceiling}=result.summary;
    row.append(metric('W · marks reached',pct(scores.w.region_mean)),metric('Late · marks reached',pct(scores.late.region_mean)),
      metric('Region change',delta(effects.late.actual.region_mean),tone(effects.late.actual.region_mean)),
      metric('Hits / ceiling',scores.late.hits+' / '+ceiling));
  }else if(result&&design?.operator==='flank-alignment'){
    const {region_mean:r,pooled:p}=result.summary;
    row.append(metric('Shifted · region mean',pct(r.shifted.value)),metric('Aligned · region mean',pct(r.aligned.value)),
      metric('Change',delta(r.delta.value),tone(r.delta.value)),
      metric('Hits · aligned / final',p.aligned_hits+' / '+p.final_hits));
  }else if(result&&design?.operator==='axis-budget'){
    const cell=result.summary.grids.overlap['1.0'],diff=cell.controls.acquired.delta;
    row.append(metric('Overlap · recall',delta(diff.recall),tone(diff.recall)),
      metric('Mean longest miss',diff.omission_nm.toFixed(1)+' nm',tone(-diff.omission_nm)),
      metric('Regions improving on both',cell.joint_regions.length+' / '+Object.keys(cell.controls.acquired.regions).length));
    summary.append(el('small','Mean versus acquired at equal area · change from the original view'));
  }else if(result&&design?.operator==='route-dependence'){
    const groups=Object.values(result.dependence.groups);
    for(const g of ['original','overlap']){
      const before=groups.reduce((n,v)=>n+v[g].unequal,0);
      const after=groups.reduce((n,v)=>n+v[g].residual,0);
      row.append(metric((g==='original'?'Original':'Overlap')+' · remaining',after+' / '+before),
        metric('Smallest region',Math.min(...groups.map(v=>v[g].residual))));
    }
    summary.append(el('small','Unequal comparisons after removing the largest connected group from each field'));
  }else if(result&&design?.operator==='route-census'){
    const v=result.summary.grids.overlap;
    row.append(metric('Overlap · matched bends',v.competing.toLocaleString()),
      metric('Spans reached',v.reached_spans+' / '+v.spans),
      metric('Spans distinguishing routes',v.differential_spans),
      metric('Distinct sites',v.differential_sites));
  }else if(result&&design?.operator==='native-boundary'){
    const v=result.metrics[result.candidate];
    row.append(metric('Common sites',result.common+' / '+result.total),
      metric('Intensity error',v.mae==null?'Unavailable':v.mae.toFixed(2)),
      metric('Both signs',pct(v.joint)),metric('Abstentions',result.coverage[result.candidate].abstained));
  }
  if(row.childElementCount)summary.append(row);
  trialProgress(summary);
  if(result||thread.observations)summary.append(el('p',thread.decision));
  const question=details('Why was this comparison opened?');
  question.open=!result&&!thread.observations;
  for(const line of thread.criterion)question.append(el('p',line));
  for(const id of thread.related){
    const t=topics[id];
    question.append(link(t.title+' →',route(t.area,'findings',id)),el('br'));
  }
  if(thread.caution)question.append(prose('Counterexample',thread.caution));
  const links=el('p');
  links.append(link('Evidence and literature','/method/maps/'+thread.evidence_map.replace(/\.md$/,'')),
    document.createTextNode(' · '),link('Study protocol','/method/studies/'+thread.cycle));
  summary.append(question,links);
}

function findings(){
  const layout=el('div',null,'reading'),aside=el('aside'),main=el('article');
  for(const t of area.threads){
    const a=link(t.title,route(area.id,'findings',t.id),'thread');
    if(t.id===thread.id)a.setAttribute('aria-current','true');
    a.append(el('small',t.status+' · '+t.entries.length+' entries'));
    aside.append(a);
  }
  const summary=el('section',null,'resultCard');
  summary.append(title(thread.title, thread.status));
  if(thread.source_check){
    const review=thread.source_check;
    if(thread.prerequisite){
      const earlier=details('Earlier input decision · '+review.label);
      earlier.append(el('p',review.reason));
      summary.append(earlier);
    }else summary.append(prose('Next investigation · '+review.label,review.reason));
  }
  if(thread.prerequisite){
    const checked=topics[thread.prerequisite.trial];
    const assessment=thread.prerequisite.assessment;
    summary.append(prose('Reassessment',thread.prerequisite.verdict));
    if(assessment)summary.append(prose('Investigator decision · '+assessment.action,assessment.next));
    summary.append(link(checked.title+' →',route(checked.area,'findings',checked.id)));
  }
  if(thread.trigger)scoredQuestion(summary);
  if(thread.criterion)evidenceQuestion(summary);
  if(thread.registration?.design?.operator==='serial-transfer')serialQuestion(summary);
  const top=thread.effects.at(-1);
  if(top&&thread.effects.length<=3){
    const points=el('div',null,'metricRow');
    points.append(metric('Parent Dice',pct(top.parent.dice)),metric('New Dice',pct(top.candidate.dice)),
      metric('Absolute',delta(top.delta.dice),tone(top.delta.dice)),metric('Relative',delta(top.relative,'%'),tone(top.relative)));
    summary.append(el('small',top.scope+' · '+top.name+' · '+top.fields+' images'),points);
  }
  main.append(summary);
  if(thread.registration?.design?.operator==='censored-ranking'&&data.images)
    main.append(window.selectionEvidence(thread));
  if(thread.registration?.design?.operator==='flank-alignment')
    main.append(window.flankEvidence(thread));
  if(thread.registration?.design?.operator==='axis-budget')
    main.append(window.allocationEvidence(thread));
  if(thread.registration?.design?.operator==='depth-pairing')
    main.append(window.pairingEvidence(thread));
  if(['spatial-head','field-centering'].includes(thread.registration?.design?.operator))
    main.append(evidenceViews.readout(thread));
  if(thread.registration?.design?.operator==='route-census'&&data.images)
    main.append(window.routeEvidence(thread));
  if(thread.outcome){
    const op=thread.registration?.design?.operator;
    if(op==='native-boundary')main.append(evidenceViews.profiles(thread));
    if(op==='serial-transfer'&&data.images)main.append(evidenceViews.serial(thread));
    if(op==='directional-gaps')main.append(evidenceViews.gaps(thread));
    if(op==='axis-exchange'&&data.images)main.append(evidenceViews.orientation(thread));
    if(op==='reference-recognition'&&data.images)main.append(evidenceViews.references(thread));
  }
  const profiles=thread.registration?.design?.operator==='directional-continuity'&&
    Object.keys(thread.outcome?.results?.fields||{}).length>0;
  if(profiles)main.append(localizationPanel());
  if(thread.id==='overlap')main.append(comparison());
  if(thread.contrasts)main.append(...thread.contrasts.map(interaction));
  if(thread.effects.length){
    const results=el('div',null,'resultCard');
    results.id='outcomes';
    results.append(title('Matched comparisons'),matrix(thread.effects),
      el('small','Wins count regions with a positive Dice change. Absolute changes use percentage points. Relative change divides the gain by parent Dice.'));
    if(thread.effects.some(r=>r.diagnostic)){
      const d=details('Recovery, route preference and retrieval');
      for(const row of thread.effects.filter(r=>r.diagnostic)){
        const v=row.diagnostic;
        d.append(el('strong',row.scope+' · '+row.name),el('p','Recovery '+delta(v.R)+' · Faint reach '+delta(v.F)+' · Route preference '+delta(v.P)+' · Ten-slot retrieval '+delta(v.Q10)));
      }
      results.append(d);
    }
    main.append(results);
  }
  if(thread.observations){
    const evidence=thread.observations;
    const panel=el('div',null,'resultCard'),wrap=el('div',null,'scroll'),table=el('table');
    if(!thread.effects.length)panel.id='outcomes';
    for(const [i,values] of [evidence.columns,...evidence.rows].entries()){
      const row=el('tr');
      row.append(...values.map(v=>el(i?'td':'th',v)));
      table.append(row);
    }
    wrap.append(table);
    const registered=topics[evidence.run]?.trial||data.cycles.some(c=>c.id===evidence.run);
    panel.append(title('Measured outcomes'),wrap,el('p',evidence.note),profiles?
      link('Compare native masks ↑','#profiles'):registered?
      link('Read the worklog →','/journal?thread='+thread.id):link('Inspect '+evidence.run+' →','/monitor?run='+evidence.run));
    main.append(panel);
  }
  const context=details('Interpretation and next decision');
  context.open=!thread.effects.length&&!thread.observations&&!thread.contrasts;
  if(!(thread.trigger||thread.criterion)||!thread.outcome)context.append(el('p',thread.decision));
  context.append(prose('Prediction',thread.prediction));
  if(!thread.trigger)context.append(prose('Matched control',thread.control));
  if(thread.caution)context.append(prose('Counterevidence',thread.caution));
  context.append(prose('Next decision',thread.next));
  main.append(context);
  const log=el('section',null,'resultCard'),entries=el('ol',null,'timeline');
  for(const entry of data.entries.filter(e=>e.threads.includes(thread.id))){
    const li=el('li');
    li.append(el('small',entry.date+' · '+entry.stage),link(entry.title,'/journal?thread='+thread.id+'#'+entry.slug));
    entries.append(li);
  }
  const related=el('div',null,'related');
  for(const id of thread.related)related.append(link(topics[id].title+' →',route(topics[id].area,'findings',id)));
  log.append(title('Thread history'),entries,el('h3','Related questions'),related);
  main.append(log);
  layout.append(aside,main);
  return layout;
}

function literature(){
  const lit=area.literature,container=el('div');
  const intro=el('div',null,'resultCard'),counts=el('div',null,'metricRow');
  counts.append(metric('Valency searches',lit.searches.filter(q=>q.status==='recorded').length),metric('Returned hits',lit.hits),
    metric('Distinct IDs',lit.records),metric('Screened',lit.screened),metric('Included',lit.counts.included||0));
  intro.append(title('What the papers support'),el('p',lit.conclusion),counts,el('p',lit.limitations));
  const methods=details('Search protocol and exact queries');
  methods.append(el('pre',lit.protocol));
  for(const q of lit.searches){
    const panel=details(q.id+' · '+q.tool+' · '+q.ids.length+' hits');
    panel.append(el('pre',JSON.stringify(q.arguments,null,2)),el('small',q.started||q.status));
    if(q.warnings?.length)panel.append(el('p',q.warnings.join(' ')));
    methods.append(panel);
  }
  intro.append(methods);container.append(intro);
  const controls=el('div',null,'paperTools'),query=el('input'),state=el('select'),search=el('select'),total=el('small'),list=el('div');
  query.type='search';query.placeholder='Filter titles, methods or decisions';query.setAttribute('aria-label','Filter papers');
  state.setAttribute('aria-label','Screening decision');
  search.setAttribute('aria-label','Search receipt');
  for(const key of ['included','background','excluded','duplicate','unscreened','all']){
    const label=key.charAt(0).toUpperCase()+key.slice(1);
    if(key==='all'||lit.counts[key])state.add(new Option(label+' ('+(key==='all'?lit.records:lit.counts[key])+')',key));
  }
  search.add(new Option('All searches',''));
  for(const q of lit.searches)search.add(new Option(q.id,q.id));
  function render(){
    const value=query.value.toLowerCase().trim();
    const rows=lit.papers.filter(p=>(state.value==='all'||p.status===state.value)&&
      (!search.value||p.queries.includes(search.value))&&JSON.stringify(p).toLowerCase().includes(value));
    total.textContent=rows.length+' records';
    list.replaceChildren(...rows.map(p=>{
      const card=el('article',null,'resultCard paper'),head=el('div',null,'row');
      card.id='paper-'+p.id;
      head.append(el('small',p.source+' · '+p.id+' · '+p.queries.join(', ')),status(p.status));
      const h=el('h3');
      h.append(p.url?ref(p.title+' ↗',p.url):p.title);
      card.append(head,h,el('p',p.reason));
      if(p.finding)card.append(prose('Method',p.method),prose('Reported result · '+p.evidence,p.finding),prose('Transfer limits',p.limits));
      return card;
    }));
  }
  query.oninput=state.onchange=search.onchange=render;
  controls.append(query,state,search,total);
  render();container.append(controls,list);
  return container;
}

function proposals(){
  const node=el('div'),lit=area.literature;
  const plans=data.waiting_studies.filter(p=>p.area===area.id);
  for(const plan of plans){
    const card=el('article',null,'resultCard pending-plan');
    card.id='plan-'+plan.id;
    card.append(title(plan.title,'Planned'),el('p','The supervisor waits for these releases before asking for an independent admission decision.'));
    const list=el('ul');
    for(const need of plan.needs){
      const item=el('li');
      item.append(link(need.title,need.thread?route(need.area,'findings',need.thread):'/method/studies/'+need.cycle),
        document.createTextNode(' · '+(topics[need.thread]?.status||need.status)));
      list.append(item);
    }
    card.append(list,link('Evidence map','/method/maps/'+plan.evidence),document.createTextNode(' · '),
      link('Study protocol','/method/studies/'+plan.cycle));
    node.append(card);
  }
  if(!lit.proposals.length&&!plans.length){
    node.append(el('p','No open proposals in this area.','empty-proposals'));
    return node;
  }
  for(const item of lit.proposals){
    const card=el('article',null,'resultCard');
    card.append(title(item.title,'Proposed'),prose('Prediction',item.prediction),prose('Control',item.control),
      prose('Measure',item.measure),prose('Reject if',item.reject,'rejection'),prose('Incremental cost',item.cost));
    const sources=el('div',null,'paper-links');
    for(const id of item.sources){
      const paper=lit.papers.find(p=>p.id===id);
      const a=link(paper.source+' '+id+' ↗',route(area.id,'papers')+'#paper-'+id);
      a.title=paper.title;sources.append(a);
    }
    card.append(sources);node.append(card);
  }
  return node;
}

function loop(){
  const page=el('div'),flow=el('div',null,'flow');
  page.append(title('From a failure to a decision'),el('p','The research worker investigates one lever. The controller owns eligibility and costs. Numeric workers execute the agreed comparison. A new research question comes from measured results.'));
  for(const item of data.loop){
    const card=el('section',null,'resultCard');
    card.append(el('h3',item.title),el('small',item.owner),el('p',item.action),
      el('strong',item.output),el('p',item.state));
    flow.append(card);
  }
  page.append(flow,el('h3','Branches after a decision','evidence-title'));
  for(const item of data.branches)page.append(prose(item.case,item.action));
  return page;
}

async function start(){
  const response=await fetch('/api/research',{cache:'no-store'});
  data=await response.json();
  if(!response.ok)throw Error(data.error||'The research record is unavailable.');
  area=data.areas.find(a=>a.id===params.get('area'))||data.areas[0];
  topics=Object.fromEntries(data.areas.flatMap(a=>a.threads.map(t=>[t.id,t])));
  thread=area.threads.find(t=>t.id===params.get('thread'))||
    area.threads.find(t=>t.id===area.lead)||area.threads[0];
  const tabs=area.literature?[['findings','Findings',findings],['papers','Literature',literature],
    ['proposals','Proposals',proposals]]:[['findings','Findings',findings],['loop','Research loop',loop]];
  const current=tabs.find(t=>t[0]===params.get('view'))||tabs[0];
  for(const a of data.areas){
    const anchor=link(a.title,route(a.id,a.literature&&current[0]!=='loop'?current[0]:'findings'));
    anchor.append(el('small',a.threads.length+' threads'+(a.literature?' · '+a.literature.counts.included+' abstracts':' · Operations')));
    if(a.id===area.id)anchor.setAttribute('aria-current','page');
    $('areas').append(anchor);
  }
  $('question').append(el('h2',area.question));
  for(const [id,label] of tabs){
    const a=link(label,route(area.id,id,thread.id));
    if(id===current[0])a.setAttribute('aria-current','page');
    $('tabs').append(a);
  }
  $('tabs').append(link('Worklog ↗','/journal?thread='+thread.id));
  $('workspace').replaceChildren(current[2]());
  $('connection').textContent=data.entries.length+' worklog entries';
  document.title=(current[0]==='findings'?thread.title:area.title+' · '+current[1])+' · INTERPLANE';
  if(location.hash)document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
}
start().catch(error=>{
  $('connection').textContent='Record unavailable';
  $('alert').hidden=false;
  $('alert').textContent=error.message;
});
