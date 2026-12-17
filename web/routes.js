'use strict';

window.routeEvidence=function(thread){
  const root=el('section',null,'resultCard instrument'), heading=title('Where do the two bends differ?');
  root.id='routeEvidence';
  heading.querySelector('h2').id='routeTitle';
  root.setAttribute('aria-labelledby','routeTitle');
  const notice=el('div',null,'instrumentNotice');
  notice.setAttribute('role','status');
  root.append(heading,notice);
  const design=thread.registration?.design, result=thread.outcome?.results;
  if(design?.operator!=='route-census'||!result){
    notice.textContent='The routes and drawings stay sealed until the complete census is published.';
    return root;
  }
  const initial=new URLSearchParams(location.search);
  const controls=el('div',null,'comparison-controls'), stats=el('div',null,'routeStats');
  const panel=el('div'), tools=el('div',null,'routeTools'), panes=el('div',null,'routePanes');
  const finding=el('p',null,'routeFinding'), readout=el('output'), geometry=el('p',null,'routeDimensions');
  const evidence=details('Native coordinates and verification');
  readout.id='routeReadout';
  panel.id='routeDetail';
  const intro=el('p','Each pair connects the same two predicted tips with equal length and added area. A contact is a proposed pixel on a missed part of a marked line between two covered sites. The frozen mask stays unchanged.');
  root.insertBefore(intro,notice);
  root.insertBefore(controls,notice);
  root.append(stats,panel,evidence);
  panel.append(finding,tools,panes,readout,geometry);
  const button=(id,name,action)=>{
    const b=el('button',name);
    b.id='route'+id;b.type='button';b.onclick=action;
    return b;
  };
  function menu(parent,id,name,items,preferred){
    const label=el('label',name), select=el('select');
    select.id='route'+id;
    for(const [value,text] of items)select.add(new Option(text,value));
    if(items.some(([key])=>key===preferred))select.value=preferred;
    label.append(select);parent.append(label);
    return select;
  }
  const fields=Object.keys(result.evaluations).sort();
  const grids=design.grids;
  const firstGrid=grids.includes(initial.get('grid'))?initial.get('grid'):'overlap';
  const firstField=fields.find(f=>result.evaluations[f][firstGrid].differential_sites)||
    fields.find(f=>result.evaluations[f][firstGrid].competing)||fields[0];
  const field=menu(controls,'Field','Field',fields.map(f=>[f,f]),initial.get('field')||firstField);
  const grid=menu(controls,'Grid','Grid',grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),firstGrid);
  const choice=menu(controls,'Choice','Route pair',[]);
  choice.parentNode.className='routePicker';
  const previous=button('Previous','Previous',()=>load(current.selected.id-1));
  const next=button('Next','Next',()=>load(current.selected.id+1));
  controls.append(previous,next);
  const palette={mask:'#2869e9',drawing:'#bb6fff',internal:'#ffc134',path:'#00efd9',contact:'#ff385b',tip:'#ffffff'};
  const toggles={};
  function chip(text,colour){
    const tag=el('span',text,'routeKey');
    tag.style.setProperty('--chip',palette[colour]);
    return tag;
  }
  for(const [key,text,shown] of [['mask','Frozen mask',true],['drawing','Drawing',false],
      ['internal','Missed sites',true],['paths','Proposed path',true]]){
    const label=el('label'), box=el('input');
    box.id='route'+key[0].toUpperCase()+key.slice(1);
    box.type='checkbox';box.checked=shown;box.onchange=paint;
    label.append(box,chip(text,key==='paths'?'path':key));tools.append(label);
    toggles[key]=box;
  }
  const overlay=button('Raw','Raw image',()=>{
    const show=!Object.values(toggles).some(box=>box.checked);
    for(const [key,box] of Object.entries(toggles))box.checked=show&&key!=='drawing';
    paint();
  });
  tools.append(overlay);
  const zoom=menu(tools,'Zoom','Zoom',[['1','Fit'],['2','2×'],['4','4×']],'1');
  const legend=el('div',null,'routeLegend');
  legend.append(chip('Path over a missed site','contact'),chip('Predicted tips','tip'));
  tools.after(legend);
  let current,request,views=[],layers;

  function paint(){
    if(!current?.selected)return;
    const {width:w,height:h,left,top}=current.crop;
    const paths=toggles.paths.checked, misses=toggles.internal.checked;
    overlay.textContent=Object.values(toggles).some(box=>box.checked)?'Raw image':'Show overlays';
    legend.hidden=!paths;
    legend.firstChild.hidden=!misses;
    for(const [i,{canvas}] of views.entries()){
      const ctx=canvas.getContext('2d');
      const image=ctx.createImageData(w,h);
      for(let k=0;k<layers.image.length;k++){
        image.data.fill(layers.image[k],4*k,4*k+3);
        image.data[4*k+3]=255;
      }
      ctx.putImageData(image,0,0);
      function tint(key,opacity){
        if(!toggles[key].checked)return;
        ctx.fillStyle=palette[key];ctx.globalAlpha=opacity;
        layers[key].forEach((v,k)=>{if(v)ctx.fillRect(k%w,Math.floor(k/w),1,1)});
      }
      tint('mask',.44);tint('drawing',.42);tint('internal',1);
      ctx.globalAlpha=1;
      if(!paths)continue;
      for(const [x,y] of current.selected.paths[i]){
        const k=(y-top)*w+x-left;
        ctx.fillStyle=misses&&layers.internal[k]?palette.contact:palette.path;
        ctx.fillRect(x-left,y-top,1,1);
      }
      for(const [x,y] of current.selected.tips){
        ctx.fillStyle=palette.tip;
        ctx.fillRect(x-left,y-top,1,1);
      }
    }
  }

  function magnify(){
    for(const {frame,stage} of views){
      stage.style.width=100*Number(zoom.value)+'%';
      frame.scrollLeft=(frame.scrollWidth-frame.clientWidth)/2;
      frame.scrollTop=(frame.scrollHeight-frame.clientHeight)/2;
    }
  }
  zoom.onchange=magnify;
  function inspect(x,y){
    const {width,height,left,top}=current.crop;
    const k=y*width+x;
    for(const {cursor} of views){
      cursor.hidden=false;
      cursor.style.left=x*100/width+'%';cursor.style.top=y*100/height+'%';
    }
    readout.textContent=['Column '+(x+left)+', row '+(y+top),'Intensity '+layers.image[k],
      layers.mask[k]?'Inside mask':'Outside mask',layers.drawing[k]?'Marked':'Unmarked',
      ...(layers.internal[k]?['Internal miss']:[])].join(' · ');
  }
  function pane(index){
    const name=index?'B':'A', n=current.selected.hits[index];
    const fig=el('figure'), head=el('figcaption'), frame=el('div',null,'routeFrame');
    const stage=el('div',null,'routeStage'), cursor=el('i'), canvas=el('canvas');
    const {width,height}=current.crop;
    canvas.id='route'+name;canvas.width=width;canvas.height=height;
    frame.style.aspectRatio=width+' / '+height;
    canvas.setAttribute('role','img');
    const caption=n+' possible contact'+(n===1?'':'s');
    head.append(el('strong','Bend '+name),el('span',caption));
    canvas.setAttribute('aria-label',current.field+' · Bend '+name+' · '+caption);
    cursor.hidden=true;
    stage.append(canvas,cursor);frame.append(stage);fig.append(head,frame);panes.append(fig);
    frame.onscroll=()=>{
      const other=views[1-index]?.frame;
      if(other&&other.scrollLeft!==frame.scrollLeft)other.scrollLeft=frame.scrollLeft;
      if(other&&other.scrollTop!==frame.scrollTop)other.scrollTop=frame.scrollTop;
    };
    function locate(event){
      const r=canvas.getBoundingClientRect();
      const x=Math.floor((event.clientX-r.left)*width/r.width);
      const y=Math.floor((event.clientY-r.top)*height/r.height);
      if(x>=0&&x<width&&y>=0&&y<height)inspect(x,y);
    }
    canvas.onpointermove=canvas.onclick=locate;
    return {canvas,cursor,stage,frame};
  }

  function decode(r){
    const {width,height}=r.crop;
    const pixels={};
    for(const key of ['image','drawing','internal','mask']){
      pixels[key]=Uint8Array.from(atob(r.layers[key]),c=>c.charCodeAt(0));
      if(pixels[key].length!==width*height)throw Error();
    }
    return pixels;
  }
  function persist(r){
    const url=new URL(location.href);
    url.searchParams.set('field',r.field);
    url.searchParams.set('grid',r.grid);
    if(r.selected)url.searchParams.set('choice',r.selected.id);
    else url.searchParams.delete('choice');
    if(!url.hash)url.hash=root.id;
    history.replaceState(history.state,'',url);
  }
  function render(r){
    const s=r.summary, pair=r.selected;
    stats.replaceChildren(metric('Matched pairs',s.competing.toLocaleString()),
      metric('Missed spans reached',s.reached_spans+' of '+s.spans),
      metric('Missed sites reached',s.reached_sites+' of '+s.internal_sites),
      metric('Sites distinguishing a pair',s.differential_sites.toLocaleString()));
    evidence.replaceChildren(evidence.firstChild);
    evidence.append(el('p','Region '+r.fold+' held out · Late cutoff '+r.threshold+' · '+r.pitch_nm.toFixed(3)+' nm/px.'));
    const href='/api/route-choices?'+new URLSearchParams({trial:r.trial,field:r.field,grid:r.grid,
      ...(pair?{choice:pair.id}:{})});
    const download=link('Download verified evidence',href);
    download.download=r.trial+'-'+r.field+'-'+r.grid+'.json';
    evidence.append(download,el('small','Prediction barrier '+r.proof.barrier),
      el('small','Geometry SHA-256 '+r.proof.geometry),el('small','Evaluation SHA-256 '+r.proof.evaluation));
    root.dataset.field=r.field;root.dataset.grid=r.grid;
    evidence.hidden=false;
    if(!pair){
      notice.textContent='No pair met the geometry and equal-area criteria on this field and grid.';
      choice.add(new Option('No matching pairs',''));
      return;
    }
    layers=decode(r);
    root.dataset.choice=pair.id;
    for(const c of r.choices){
      const text='#'+(c.id+1)+' · A '+c.hits[0]+' / B '+c.hits[1]+' · '+c.different+' unique to one';
      choice.add(new Option(text,c.id));
    }
    choice.value=String(pair.id);
    choice.disabled=false;
    previous.disabled=pair.id===0;next.disabled=pair.id===r.choices.length-1;
    const unique=pair.different;
    finding.textContent=unique===0?'Both bends reach the same set of missed sites.':
      unique===1?'One missed site lies on just one of these bends.':
      unique+' missed sites lie on just one of these bends.';
    if(!pair.hits.some(Boolean))finding.textContent='Neither bend reaches a missed site in this pair.';
    geometry.textContent='Each bend · '+pair.length_nm.toFixed(1)+' nm long · '+pair.added_pixels+
      ' proposed pixels ('+pair.area_nm2.toFixed(1)+' nm²) · '+pair.shared+' shared pixels';
    const {width,height,left,top}=r.crop;
    evidence.insertBefore(el('p','Top-left pixel ('+left+', '+top+') · '+width+' × '+height+
      ' native pixels · Tips '+pair.tips.map(p=>'('+p.join(', ')+')').join(' and ')+
      ' · Chord '+pair.chord_nm.toFixed(1)+' nm · Bend offset '+
      (pair.sag_pixels*r.pitch_nm).toFixed(1)+' nm.'),download);
    readout.textContent='Point or tap to inspect the same native pixel in both views · '+r.pitch_nm.toFixed(2)+' nm/px';
    panel.hidden=false;
    views=[pane(0),pane(1)];
    paint();magnify();
    notice.textContent='';
  }
  async function load(id){
    request?.abort();
    const owner=request=new AbortController();
    current=null;views=[];
    for(const key of ['field','grid','choice'])delete root.dataset[key];
    stats.replaceChildren();choice.replaceChildren();panes.replaceChildren();
    panel.hidden=evidence.hidden=choice.disabled=previous.disabled=next.disabled=true;
    notice.textContent='Checking the frozen mask, route pairs and marked sites…';
    const query=new URLSearchParams({trial:thread.trial,field:field.value,grid:grid.value});
    if(id!=null)query.set('choice',id);
    try{
      const response=await fetch('/api/route-choices?'+query,{cache:'no-store',signal:owner.signal});
      if(!response.ok)throw Error();
      const r=await response.json();
      if(request!==owner)return;
      const expected=result.evaluations[field.value][grid.value];
      if(r.trial!==thread.trial||r.field!==field.value||r.grid!==grid.value||
          r.proof.registration!==thread.registration.identity||r.proof.result!==thread.outcome.result_digest||
          r.proof.barrier!==result.barrier||r.summary.receipt!==expected.receipt||
          r.proof.geometry!==result.predictions[field.value][grid.value].sha256||
          r.proof.evaluation!==expected.sha256||r.choices.length!==expected.competing||
          (!!r.selected)!==!!r.choices.length||(id!=null&&String(r.selected.id)!==String(id)))throw Error();
      current=r;
      render(r);persist(r);
    }catch{
      if(request!==owner)return;
      current=null;
      panel.hidden=evidence.hidden=choice.disabled=previous.disabled=next.disabled=true;
      notice.textContent='Could not verify this pair against the published native records. ';
      notice.append(button('Retry','Retry',()=>load(id)));
      if(id!=null)notice.append(' ',button('Reset','Open default pair',()=>load(null)));
    }
  }
  field.onchange=grid.onchange=()=>load(null);
  choice.onchange=()=>load(choice.value);
  load(initial.get('choice'));
  return root;
};
