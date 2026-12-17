'use strict';

const evidenceViews=(()=>{
  const palette={raw:'#1c3045',model:'#7154db',edge:'#18b899',context:'#ffc353',target:'#b794ff'};
  const nm=value=>value==null?'—':value.toFixed(1)+' nm';
  const fmt=v=>(v>0?'+':'')+v.toFixed(5);
  function menu(node,text,choices,selected){
    const label=el('label',text), control=el('select');
    control.setAttribute('aria-label',text);
    for(const [id,name] of choices)control.add(new Option(name,id));
    if(choices.some(([id])=>id===selected))control.value=selected;
    label.append(control);node.append(label);return control;
  }
  function persist(opts,anchor){
    const url=new URL(location.href);
    for(const [k,v] of Object.entries(opts))url.searchParams.set(k,v);
    url.hash=anchor;
    history.replaceState({},'',url);
  }
  function panel(id,heading,copy){
    const root=el('section',null,'resultCard instrument');
    root.id=id;
    const tools=el('div',null,'comparison-controls'), notice=el('small',null,'instrumentNotice');
    notice.setAttribute('role','status');
    root.append(title(heading),el('p',copy),tools,notice);
    return {root,tools,notice};
  }
  function key(labels){
    const row=el('div',null,'legend');
    for(const [name,color] of labels){
      const tag=el('span',name);
      tag.style.setProperty('--chip',color);
      row.append(tag);
    }
    return row;
  }
  function reader(notice){
    let latest;
    return async function load(path,query,render){
      latest?.abort();
      const request=latest=new AbortController();
      notice.textContent='Verifying the published evidence…';
      try{
        const response=await fetch(path+'?'+new URLSearchParams(query),{signal:request.signal,cache:'no-store'});
        if(!response.ok)throw Error('The original local evidence could not be verified.');
        const record=await response.json();
        if(request!==latest)return;
        notice.textContent='';
        render(record);
      }catch(e){
        if(request===latest)notice.textContent=e.message;
      }
    };
  }
  function nativeImage(record,model){
    const frame=el('figure'),canvas=el('canvas');
    const [left,top]=record.crop_origin,[cx,cy]=record.origin;
    const h=record.pixels.length,w=record.pixels[0].length;
    const native=el('canvas');
    native.width=w;native.height=h;
    const n=native.getContext('2d'),image=n.createImageData(w,h);
    record.pixels.forEach((line,y)=>line.forEach((v,x)=>image.data.set([v,v,v,255],4*(y*w+x))));
    n.putImageData(image,0,0);
    const scale=Math.max(1,Math.ceil(680/w));
    canvas.width=w*scale;canvas.height=h*scale;
    const ctx=canvas.getContext('2d');
    ctx.scale(scale,scale);ctx.imageSmoothingEnabled=false;
    ctx.drawImage(native,0,0);ctx.lineWidth=1.8/scale;
    for(const p of record.flanks){
      ctx.strokeStyle=palette.context;
      const y=p.row-top+.5;
      ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();
    }
    ctx.strokeStyle=palette.target;
    ctx.beginPath();ctx.moveTo(0,cy-top+.5);ctx.lineTo(w,cy-top+.5);ctx.stroke();
    if(model.available&&model.edges_nm){
      ctx.lineWidth=4/scale;ctx.strokeStyle=palette.edge;
      for(const edge of model.edges_nm){
        const x=cx-left+.5+edge/record.pitch_nm[0];
        ctx.beginPath();ctx.moveTo(x,cy-top+.5-14/scale);ctx.lineTo(x,cy-top+.5+14/scale);ctx.stroke();
      }
    }
    canvas.setAttribute('aria-label',record.site+' native pixels and measured rows');
    frame.append(canvas,el('figcaption',record.field+' · Column '+cx+' · Row '+cy+' · '+record.pitch_nm[0].toFixed(2)+' nm/px'));
    return frame;
  }
  function graph(record,arm){
    const figure=el('figure'),model=record.prediction.arms[arm];
    const ns='http://www.w3.org/2000/svg';
    const svg=document.createElementNS(ns,'svg');
    svg.setAttribute('viewBox','0 0 520 284');
    svg.setAttribute('role','img');
    svg.setAttribute('aria-label','Observed and predicted grey levels across the reserved profile');
    function node(type,attrs,text){
      const item=document.createElementNS(ns,type);
      for(const [k,v] of Object.entries(attrs))item.setAttribute(k,v);
      if(text!=null)item.textContent=text;
      svg.append(item);
    }
    const positions=record.x_nm,extent=positions.at(-1);
    const X=v=>46+454*(v+extent)/(2*extent);
    const traces=[record.levels,...record.flanks.map(r=>r.levels),record.curves[arm]||[]];
    const all=traces.flat(),lo=Math.min(0,...all),hi=Math.max(255,...all);
    const Y=v=>235-202*(v-lo)/(hi-lo);
    node('rect',{x:X(-200),y:27,width:X(200)-X(-200),height:208,fill:'#f3f0ff'});
    for(const level of [0,64,128,192,255]){
      node('line',{x1:46,x2:500,y1:Y(level),y2:Y(level),stroke:'#d7deea'});
      node('text',{x:37,y:Y(level)+5,'text-anchor':'end'},level);
    }
    for(const offset of [-400,-200,0,200,400]){
      node('text',{x:X(offset),y:256,'text-anchor':'middle'},offset);
    }
    node('text',{x:46,y:17},'Grey level');
    node('text',{x:273,y:279,'text-anchor':'middle'},'Distance from axis (nm)');
    function curve(values,color,width,opacity){
      if(!values.length)return;
      const points=values.map((v,i)=>X(positions[i])+','+Y(v)).join(' ');
      node('polyline',{points,stroke:color,'stroke-width':width,opacity,fill:'none','stroke-linejoin':'round'});
    }
    for(const f of record.flanks)curve(f.levels,'#ac740d',1,.58);
    curve(record.levels,palette.raw,1.8,1);
    curve(record.curves[arm]||[],palette.model,2.7,1);
    if(model.available&&model.edges_nm)for(const edge of model.edges_nm)
      node('line',{x1:X(edge),x2:X(edge),y1:27,y2:235,stroke:palette.edge,'stroke-width':2,'stroke-dasharray':'5 3'});
    figure.append(svg,el('figcaption','Shading marks the assessed interval, 200 nm on each side.'));
    return figure;
  }
  function profiles(t){
    const {root,tools,notice}=panel('nativeProfiles','Inspect a reserved profile',
      'Two acquired rows supplied the prediction. The middle row was opened after every field was sealed.');
    const result=t.outcome.results,design=t.registration.design;
    const all=Object.entries(result.outcomes).flatMap(([field,row])=>
      Object.values(row.sites).map(p=>({field,site:p.id,common:p.common})));
    const pick=menu(tools,'Station',all.map(r=>[r.site,r.site+(r.common?' · All methods':' · Partial')]),
      params.get('site')||t.focus);
    const labels={flat:'Flat band',sloping:'Sloping band',gradient:'Original gradient',no_band:'Line only'};
    const method=menu(tools,'Estimator',design.arms.map(k=>[k,labels[k]]),params.get('estimator')||design.primary);
    const body=el('div');root.append(body);
    const fetchRecord=reader(notice);
    let current;
    function draw(){
      if(!current)return;
      const r=current,k=method.value,observed=r.observation.arms[k],model=r.prediction.arms[k];
      const outputs=el('div',null,'metricRow');
      outputs.append(metric('Mean absolute error',observed.available?observed.mae.toFixed(2):'—'),
        metric('Apparent width',nm(observed.width_nm)),
        metric('Entry / exit',observed.transitions?observed.transitions.map(x=>(x.delta>0?'+':'')+x.delta).join(' / '):'—'),
        metric('Both signs',observed.joint==null?'—':observed.joint?'Yes':'No'));
      const figures=el('div',null,'instrumentFigures');
      figures.append(nativeImage(r,model),graph(r,k));
      body.replaceChildren(outputs,figures,key([['Flanks',palette.context],['Target row',palette.target],
        ['Predicted edges',palette.edge],['Measured',palette.raw],['Predicted',palette.model]]));
      if(!observed.available)body.prepend(prose('Abstention',observed.reason,'rejection'));
      const label=r.observation.common?'All methods produced a prediction.':'Excluded from common-site error.';
      const evidence=details('Prediction record and sampled values');
      evidence.append(el('p','Context rows '+r.flanks.map(f=>f.row).join(' and ')+'. Centre row '+r.origin[1]+'. '+label),
        el('small','Prediction seal '+r.seal));
      const download=link('Download station data','/api/native-profile?'+new URLSearchParams({trial:t.id,field:r.field,site:r.site}));
      download.download=r.site+'-native-profile.json';
      evidence.append(download);
      body.append(el('small',label+' Horizontal width is an apparent intercept.'),evidence);
      body.dataset.site=r.site;
      body.dataset.estimator=k;
    }
    function update(){
      const p=all.find(row=>row.site===pick.value);
      current=null;
      body.replaceChildren();delete body.dataset.site;
      fetchRecord('/api/native-profile',{trial:t.id,field:p.field,site:p.site},r=>{current=r;draw()});
    }
    function save(){persist({site:pick.value,estimator:method.value},root.id)}
    pick.onchange=()=>{save();update()};
    method.onchange=()=>{save();draw()};
    update();
    return root;
  }
  function references(t){
    const {root,tools,notice}=panel('trainingReferences','Trace a prediction to its training examples',
      'Select a native pixel. Compare the two decisions, then inspect the painted and unmarked samples behind the nearest-reference score.');
    const r=t.outcome.results,d=t.registration.design;
    const fields=Object.keys(r.queries).sort();
    const field=menu(tools,'Query field',fields.map(f=>[f,f+' · '+r.queries[f].fold+' held out']),params.get('field'));
    const names={local:'Local fusion',nearest:'Nearest only',mean:'Mean fusion',shift:'Shifted control',paired:'Two classifiers',rank:'Rank alone'};
    const layer=menu(tools,'Layer',[...d.arms.map(a=>[a,names[a]||a]),['image','Raw TEM'],['reference','Drawing']],params.get('layer')||d.primary);
    const view=el('div',null,'traceImages'),target=el('figure'),box=el('div',null,'traceTarget');
    const img=el('img'),cross=el('i'),caption=el('figcaption'),support=el('div');
    box.append(img,cross);target.append(box,caption);view.append(target,support);
    const form=el('form',null,'comparison-controls');
    function numeric(label,key){
      const node=el('label',label),input=el('input');
      input.type='number';input.required=true;input.min=0;input.step=1;
      if(params.has(key))input.value=params.get(key);
      node.append(input);form.append(node);return input;
    }
    const x=numeric('Column','x'),y=numeric('Row','y'),go=el('button','Inspect pixel');
    go.type='submit';form.append(go);
    const body=el('div');
    root.append(form,view,key([['Drawing and mask','#25e6a9'],['Missed marking','#ffa22c'],['Unmarked prediction','#ea558a']]),body);
    const fetchRecord=reader(notice);
    let source;
    function save(){
      persist({field:field.value,layer:layer.value,x:x.value,y:y.value},root.id);
    }
    function selectSource(record){
      const totals=Object.values(record.totals).sort((a,b)=>Math.abs(b.contribution)-Math.abs(a.contribution));
      support.replaceChildren();
      const controls=el('div',null,'comparison-controls');
      const f=menu(controls,'Reference field',totals.map(v=>[v.field,v.field+' · '+fmt(v.contribution)]),source);
      const side=menu(controls,'Samples',[['painted','Painted'],['unmarked','Unmarked']]);
      const fig=el('figure'),canvas=el('canvas'),note=el('figcaption');
      fig.append(canvas,note);support.append(controls,fig);
      let choices;
      function draw(){
        source=f.value;
        const rows=record.contributions.filter(a=>a.field===source&&a.class===side.value);
        const groups=new Map();
        for(const a of rows){
          if(!groups.has(a.prototype))groups.set(a.prototype,{...a,total:0});
          groups.get(a.prototype).total+=a.contribution;
        }
        const refs=[...groups.values()].sort((a,b)=>Math.abs(b.total)-Math.abs(a.total));
        choices?.parentNode.remove();
        choices=menu(controls,'Source core',refs.map((v,i)=>[String(i),v.core.slice().reverse().join(', ')+' · '+fmt(v.total)]));
        const picture=new Image();
        function render(){
          const current=refs[Number(choices.value)], [top,left]=current.core;
          const h=Math.min(record.core_size,picture.naturalHeight-top),w=Math.min(record.core_size,picture.naturalWidth-left);
          canvas.width=2*w;canvas.height=2*h;
          const ctx=canvas.getContext('2d');ctx.scale(2,2);ctx.imageSmoothingEnabled=false;
          ctx.drawImage(picture,left,top,w,h,0,0,w,h);
          ctx.fillStyle=side.value==='painted'?palette.edge:'#f8b53b';
          ctx.strokeStyle='#131e31';ctx.lineWidth=.7;
          for(const [iy,ix] of current.coordinates){
            ctx.beginPath();ctx.arc(ix-left+.5,iy-top+.5,2.1,0,Math.PI*2);ctx.fill();ctx.stroke();
          }
          canvas.setAttribute('aria-label','Sample locations in '+current.field+' at '+left+', '+top);
          note.textContent=current.group+' · '+current.coordinates.length+' '+side.value+' samples · '+
            current.pitch_nm.toFixed(2)+' nm/px · '+nm(current.token_pitch_nm)+' per token';
          canvas.dataset.source=current.field;
        }
        const picker=choices;
        choices.onchange=()=>{if(picture.naturalWidth)render()};
        delete canvas.dataset.source;
        canvas.width=canvas.width;
        note.textContent='Opening the original source…';
        picture.onload=()=>{if(picker===choices)render()};
        picture.onerror=()=>{if(picker===choices)note.textContent='Source image unavailable.'};
        picture.src='/api/overlap?'+new URLSearchParams({field:source,layer:'image'});
      }
      f.onchange=side.onchange=draw;
      draw();
    }
    function show(record){
      if(record.field!==field.value||record.x!==Number(x.value)||record.y!==Number(y.value))return;
      const scores=el('div',null,'metricRow');
      for(const arm of ['overlap-local','overlap-nearest']){
        const v=record.arms[arm];
        const item=metric(names[arm.slice(8)],v.selected?'Selected':'Outside');
        item.append(el('small','Score '+fmt(v.score)+' · Cutoff '+fmt(v.cutoff)));scores.append(item);
      }
      const table=el('table'),head=el('tr'),wrap=el('div',null,'scroll');
      for(const label of ['Field','Group','nm/px','Painted','Unmarked','Net','Terms'])head.append(el('th',label));
      table.append(head);
      for(const v of Object.values(record.totals)){
        const row=el('tr');
        for(const value of [v.field,v.group,v.pitch_nm.toFixed(2),fmt(v.painted),fmt(v.unmarked),fmt(v.contribution),v.records])row.append(el('td',value));
        table.append(row);
      }
      const download=link('Download the full signed trace','/api/reference-pixel?'+new URLSearchParams({
        trial:t.id,field:record.field,x:record.x,y:record.y}));
      download.download=record.field+'-'+record.x+'-'+record.y+'-reference-trace.json';
      wrap.append(table);
      const pitch=r.queries[record.field].matched_pitch;
      body.replaceChildren(scores,el('p','The signed terms sum to '+fmt(record.nearest_sum)+
        ' for the nearest score. Local fusion averages its within-image rank with the classifier rank.'),
        el('p',pitch.length?'Sources at the same pitch · '+pitch.join(', '):'No training field has the same pixel pitch.'),
        wrap,download);
      selectSource(record);
      body.dataset.pixel=[record.field,record.x,record.y].join('-');
    }
    function inspect(){
      if(!img.naturalWidth||!form.reportValidity())return;
      const px=Number(x.value),py=Number(y.value);
      cross.hidden=false;
      cross.style.left=((px+.5)*100/img.naturalWidth)+'%';
      cross.style.top=((py+.5)*100/img.naturalHeight)+'%';
      delete body.dataset.pixel;body.replaceChildren();support.replaceChildren();
      fetchRecord('/api/reference-pixel',{trial:t.id,field:field.value,x:px,y:py},show);
    }
    form.onsubmit=e=>{e.preventDefault();save();inspect()};
    img.onclick=e=>{
      const bounds=img.getBoundingClientRect();
      x.value=Math.floor((e.clientX-bounds.left)*img.naturalWidth/bounds.width);
      y.value=Math.floor((e.clientY-bounds.top)*img.naturalHeight/bounds.height);
      save();inspect();
    };
    function change(){
      const f=field.value,l=layer.value;
      img.alt='Select a pixel in '+f;
      cross.hidden=true;delete body.dataset.pixel;body.replaceChildren();support.replaceChildren();
      caption.textContent=f+' · '+r.queries[f].query_pitch_nm.toFixed(2)+' nm/px';
      img.onload=()=>{
        x.max=img.naturalWidth-1;y.max=img.naturalHeight-1;
        if(!x.value||!x.checkValidity())x.value=Math.floor(img.naturalWidth/2);
        if(!y.value||!y.checkValidity())y.value=Math.floor(img.naturalHeight/2);
        inspect();
      };
      img.onerror=()=>{notice.textContent='Verified field image unavailable.'};
      img.src=d.arms.includes(l)?'/api/trial-image?'+new URLSearchParams({trial:t.id,field:f,arm:'overlap-'+l}):
        '/api/overlap?'+new URLSearchParams({field:f,layer:l});
    }
    field.onchange=layer.onchange=()=>{save();change()};
    change();return root;
  }
  return {profiles,references};
})();
