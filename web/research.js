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
  const node=el('section',null,'resultCard'),choose=el('div',null,'fieldGrid'),description=el('div');
  node.id='fields';
  node.append(title('What changed in each image?'),el('p','Fixed comparison on the same five regions. Choose a field to see its Dice change and the pixels responsible.'));
  function show(field){
    const record=result.fields[field], d=record.delta;
    for(const b of choose.children)b.setAttribute('aria-pressed',String(b.value===field));
    const group=Object.keys(result.groups).find(g=>result.groups[g].test.includes(field));
    const summary=el('div',null,'metricRow');
    summary.append(metric('Original Dice',pct(record.parent.dice)),metric('Overlap Dice',pct(record.changed.dice)),
      metric('Precision Δ',delta(d.precision),tone(d.precision)),metric('Recall Δ',delta(d.recall),tone(d.recall)));
    description.replaceChildren(el('strong',field+' · '+group+' held out'),summary);
    const n=x=>record[x].toLocaleString();
    description.append(el('p',n('recovered')+' marked pixels recovered, '+n('lost')+' lost. Outside the drawings, '+n('new_unmarked')+' predictions appeared and '+n('removed_unmarked')+' disappeared.'));
    if(!data.images){
      description.append(el('p','Image layers require the local saved score arrays for '+result.run+'.'));
      return;
    }
    const gallery=el('div',null,'gallery'),base='/api/overlap?field='+encodeURIComponent(field)+'&layer=';
    for(const [layer,label] of [['original','W+E'],['overlap','Overlapping tiles'],['changes','Changes only']]){
      const f=el('figure'),img=el('img'),a=ref('',base+layer);
      img.alt=field+' · '+label;
      img.loading='lazy';
      img.src=base+layer;
      img.onerror=()=>{a.replaceChildren(el('span','Layer unavailable'));};
      a.append(img); f.append(a,el('figcaption',label));gallery.append(f);
    }
    const legend=el('div',null,'legend');
    for(const [colour,label] of [['#25e6a9','Marked and predicted'],['#ffa22c','Marked and missed'],
       ['#ea558a','Predicted outside drawing'],['#5896ff','Removed outside drawing']]){
      const chip=el('span',label);
      chip.style.setProperty('--chip',colour);
      legend.append(chip);
    }
    const actions=el('div',null,'row'),download=link('Download binary mask ↓',base+'mask');
    download.download=result.run+'-'+field+'-overlap.png';
    actions.append(ref('Open clean image ↗',base+'image'),download);
    description.append(gallery,legend,el('p','In the changes view, green marks recovered pixels and orange marks lost pixels. Pink and blue show additions and removals outside the drawing. Open an image for the native resolution.'),actions);
  }
  for(const [field,record] of Object.entries(result.fields)){
    const b=el('button',field);
    b.value=field;b.append(el('small',delta(record.delta.dice),tone(record.delta.dice)));
    b.onclick=()=>{
      const url=new URL(location.href);
      url.searchParams.set('field',field);url.hash='fields';
      history.replaceState({},'',url);
      show(field);
    };
    choose.append(b);
  }
  const initial=params.get('field');
  show(Object.hasOwn(result.fields,initial)?initial:Object.keys(result.fields).sort((a,b)=>result.fields[a].delta.dice-result.fields[b].delta.dice)[0]);
  node.append(choose,description);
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
  const top=thread.effects.at(-1);
  if(top&&thread.effects.length<=3){
    const points=el('div',null,'metricRow');
    points.append(metric('Parent Dice',pct(top.parent.dice)),metric('New Dice',pct(top.candidate.dice)),
      metric('Absolute',delta(top.delta.dice),tone(top.delta.dice)),metric('Relative',delta(top.relative,'%'),tone(top.relative)));
    summary.append(el('small',top.scope+' · '+top.name+' · '+top.fields+' images'),points);
  }
  main.append(summary);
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
    panel.append(title('Measured outcomes'),wrap,el('p',evidence.note),link('Inspect '+evidence.run+' →','/monitor?run='+evidence.run));
    main.append(panel);
  }
  const context=details('Interpretation and next decision');
  context.open=!thread.effects.length&&!thread.observations&&!thread.contrasts;
  context.append(el('p',thread.decision),prose('Prediction',thread.prediction),prose('Matched control',thread.control),
    prose('Next decision',thread.next));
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
  if(!lit.proposals.length){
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
  thread=area.threads.find(t=>t.id===params.get('thread'))||topics[area.lead];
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
  document.title=(current[0]==='findings'?thread.title:area.title+' · '+current[1])+' · Basement Membrane Research';
  if(location.hash)document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
}
start().catch(error=>{
  $('connection').textContent='Record unavailable';
  $('alert').hidden=false;
  $('alert').textContent=error.message;
});
