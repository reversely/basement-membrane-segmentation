'use strict';

window.selectionEvidence=function(t){
  const root=el('section',null,'resultCard instrument');
  root.id='selectionEvidence';
  const heading=title('Which windows reached review?');
  heading.querySelector('h2').id='selectionTitle';
  root.setAttribute('aria-labelledby','selectionTitle');
  const notice=el('small',null,'instrumentNotice');
  notice.setAttribute('role','status');
  root.append(heading,notice);
  const design=t.registration?.design, result=t.outcome?.results;
  if(design?.operator!=='censored-ranking'||!result){
    notice.textContent='The native windows stay sealed until the complete comparison is published.';
    return root;
  }
  const names={w:'W',middle:'Middle',final:'Final',late:'Late average'};
  const initial=new URLSearchParams(location.search);
  const controls=el('div',null,'comparison-controls');
  const info=el('p'), gallery=el('div'), detail=el('div');
  gallery.id='selectionGallery';
  gallery.setAttribute('role','group');
  gallery.setAttribute('aria-label','Review windows in rank order');
  detail.id='selectionDetail';
  function menu(id,text,choices,selected){
    const label=el('label',text), select=el('select');
    select.id='selection'+id;
    for(const [key,name] of choices)select.add(new Option(name,key));
    if(choices.some(([key])=>key===selected))select.value=selected;
    label.append(select);controls.append(label);
    return select;
  }
  const fields=Object.keys(result.predictions).sort();
  const field=menu('Field','Field',fields.map(f=>[f,f+(result.samples[f]?' · Scored':' · No drawing')]),
    initial.get('field')||fields.find(f=>result.samples[f]));
  const arm=menu('Arm','Rank by',design.arms.map(a=>[a,names[a]]),initial.get('arm')||design.primary);
  const layer=menu('Layer','Native detail',[['context','Sampling geometry'],['raw','Raw image'],
    ['drawing','Drawing and target']],'context');
  const intro=el('p','Each method ranked the same W candidates with the central bands hidden. These crops show the original image after release. A hit means the sampled target contained at least one painted pixel.');
  root.insertBefore(intro,notice);
  root.insertBefore(controls,notice);
  root.append(info,gallery,detail);
  let data,selected,request;
  const visible='#ffc353',hidden='#b794ff',target='#43ecff',marked='#fa487e';
  function image(w,mode){
    const canvas=el('canvas');
    const h=canvas.height=w.pixels.length,b=canvas.width=w.pixels[0].length;
    const ctx=canvas.getContext('2d'), raster=ctx.createImageData(b,h);
    w.pixels.forEach((line,y)=>line.forEach((v,x)=>{
      const i=4*(y*b+x);
      raster.data[i]=raster.data[i+1]=raster.data[i+2]=v;
      raster.data[i+3]=255;
    }));
    ctx.putImageData(raster,0,0);
    if(mode==='raw')return canvas;
    const [left,top]=w.crop_origin,[lo,hi]=w.target.columns;
    if(mode==='context'){
      ctx.fillStyle=hidden;
      ctx.globalAlpha=.45;
      for(const row of w.withheld)ctx.fillRect(0,row-top,b,1);
      ctx.globalAlpha=.8;
      ctx.fillStyle=visible;
      for(const row of w.visible)ctx.fillRect(0,row-top,b,1);
    }else{
      ctx.fillStyle=marked;
      ctx.globalAlpha=.85;
      w.marks.forEach((line,y)=>line.forEach((v,x)=>{if(v)ctx.fillRect(x,y,1,1)}));
    }
    ctx.fillStyle=target;
    ctx.globalAlpha=.28;
    for(const row of w.target.rows)ctx.fillRect(lo-left,row-top,hi-lo+1,1);
    ctx.globalAlpha=1;
    for(const row of w.target.rows){
      ctx.fillRect(lo-left,row-top,1,1);
      ctx.fillRect(hi-left,row-top,1,1);
    }
    return canvas;
  }
  function persist(){
    const url=new URL(location.href);
    url.searchParams.set('field',field.value);
    url.searchParams.set('arm',arm.value);
    url.searchParams.set('window',selected.id);
    url.hash=root.id;
    history.replaceState(history.state,'',url);
  }
  function inspect(){
    const w=selected, current=w.arms[arm.value];
    root.dataset.window=w.id;
    for(const tile of gallery.children)tile.setAttribute('aria-pressed',String(tile.dataset.window===w.id));
    const [x,y]=w.origin;
    const score=w.sample?w.sample.marked+' of '+w.sample.pixels+' target pixels painted':'No drawing · Unscored';
    const description=data.field+' · Rank '+current.rank+' · '+score;
    const canvas=image(w,layer.value), fig=el('figure'), legend=el('div',null,'legend');
    canvas.setAttribute('role','img');
    canvas.setAttribute('aria-label',description+' · '+layer.selectedOptions[0].text);
    const keys=layer.value==='context'?[['Visible support',visible],['Hidden rows',hidden],['Target rows',target]]:
      layer.value==='drawing'?[['Drawing',marked],['Scored area',target]]:[];
    for(const [label,color] of keys){
      const tag=el('span',label);
      tag.style.setProperty('--chip',color);
      legend.append(tag);
    }
    fig.append(canvas,el('figcaption','Column '+x+' · Row '+y+' · '+data.pitch_nm[0].toFixed(2)+' nm/px'));
    const scroll=el('div',null,'scroll'), table=el('table'), header=el('tr');
    table.setAttribute('aria-label','Same window under each ranking');
    for(const label of ['Method','Rank','Selected','Strength','Upper flank','Lower flank']){
      const th=el('th',label);th.scope='col';header.append(th);
    }
    table.append(header);
    for(const a of design.arms){
      const row=el('tr'), p=w.arms[a];
      if(a===arm.value)row.className='chosenRank';
      const th=el('th',names[a]);th.scope='row';row.append(th);
      row.append(el('td',p.rank+(p.tie.length?' · Tied':'')),el('td',p.selected?'Yes':'No'));
      for(const n of [p.strength,...p.flanks])row.append(el('td',n.toPrecision(5)));
      table.append(row);
    }
    scroll.append(table);
    const proof=details('Sampling bounds and ranking evidence');
    proof.append(el('p','Absolute target columns '+w.target.columns.join('–')+' inclusive. Target rows '+
      w.target.rows.join(', ')+'. Visible rows '+w.visible.join(', ')+'. Hidden rows '+w.withheld.join(', ')+'.'),
      el('p','Cutoff '+data.rankings[arm.value].cutoff+'. Equal scores are ordered by row, then column.'),
      el('small','Prediction seal '+data.seal));
    const download=link('Download field evidence','/api/ranking-windows?'+new URLSearchParams({trial:t.trial,field:data.field}));
    download.download=data.field+'-ranking.json';proof.append(download);
    detail.replaceChildren(el('h3',description),fig,legend,scroll,proof);
    notice.textContent='';
    detail.querySelector('h3').setAttribute('aria-live','polite');
  }
  function render(){
    if(!data)return;
    root.dataset.field=data.field;
    root.dataset.arm=arm.value;
    const a=arm.value, rank=data.rankings[a], totals=data.summary?.arms[a];
    const stats=totals?totals.hits+' hits in '+totals.slots+' selections · '+data.summary.available+
      ' of '+data.windows.length+' windows contain marks':'No drawing · All windows are descriptive only';
    const tie=rank.at.length+rank.above.length>rank.selected.length;
    info.textContent='Region '+data.group+' excluded · '+stats+
      (tie?' · Cutoff tie'+(totals?' ('+totals.low+'–'+totals.high+' possible hits)':''):'');
    gallery.replaceChildren();
    for(const id of rank.order){
      const w=data.windows.find(v=>v.id===id), position=w.arms[a];
      const tile=el('button'), line=el('span'), raw=image(w,'raw');
      tile.type='button';tile.dataset.window=id;
      tile.setAttribute('aria-controls',detail.id);
      raw.setAttribute('aria-hidden','true');
      const status=!w.sample?'Unscored':w.sample.hit?'Hit':'No mark';
      line.append(el('strong','#'+position.rank),el('small',position.selected?'Selected':'Outside'));
      tile.append(line,raw,el('small',status+(position.tie.length?' · Tied':''),w.sample?.hit?'positive':''));
      tile.onclick=()=>{selected=w;inspect();persist()};
      gallery.append(tile);
    }
    inspect();
  }
  async function load(preferred,save){
    request?.abort();
    const owner=request=new AbortController();
    data=null;
    for(const key of ['field','arm','window'])delete root.dataset[key];
    info.replaceChildren();gallery.replaceChildren();detail.replaceChildren();
    notice.textContent='Checking the released field, rankings and native pixels…';
    arm.disabled=layer.disabled=true;
    try{
      const query=new URLSearchParams({trial:t.trial,field:field.value});
      const response=await fetch('/api/ranking-windows?'+query,{cache:'no-store',signal:owner.signal});
      if(!response.ok)throw Error();
      const r=await response.json();
      if(owner!==request)return;
      if(r.field!==field.value||r.trial!==t.trial||r.registration!==t.registration.identity||
        r.result!==t.outcome.result_digest||r.seal!==result.seal)throw Error();
      data=r;
      selected=r.windows.find(w=>w.id===preferred)||r.windows.find(w=>w.id===r.rankings[arm.value].order[0]);
      layer.options[2].disabled=!r.scored;
      if(!r.scored&&layer.value==='drawing')layer.value='context';
      arm.disabled=layer.disabled=false;
      render();
      if(save)persist();
    }catch{
      if(owner!==request)return;
      notice.textContent='The released windows could not be verified on this workstation.';
      const retry=el('button','Retry');
      retry.type='button';retry.onclick=()=>load(preferred,save);notice.append(' ',retry);
    }
  }
  field.onchange=()=>load(null,true);
  arm.onchange=()=>{render();persist()};
  layer.onchange=inspect;
  load(initial.get('window'),false);
  return root;
};
