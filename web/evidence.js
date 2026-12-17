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
  function serial(t){
    const {root,tools,notice}=panel('serialEvidence','Inspect the serial stack',
      'Choose a face and a frozen TEM readout. Select a location on the left to inspect the native pixels. The same coordinates on another face may show different tissue.');
    root.classList.add('serialStack');
    const r=t.outcome.results,d=t.registration.design;
    const plane=menu(tools,'Serial face',Object.keys(r.predictions).sort().map(p=>[p,p+(p===d.held?' · marked':'')]),
      params.get('plane')||d.held);
    const label=a=>a.replace(/^block-(\d+)-/,'Block $1 · ');
    const arm=menu(tools,'Frozen readout',d.arms.map(a=>[a,label(a)]),params.get('arm')||d.primary);
    const layers=[['mask','Segmentation'],['raw','Raw image'],['votes','Vote count'],
      ['marked','Against drawing'],['prior','Earlier detector'],['difference','Marked changes']];
    const mode=menu(tools,'Show',layers,params.get('show')||(plane.value===d.held?'difference':'mask'));
    const stats=el('div',null,'metricRow'),shortcuts=el('div',null,'shortcuts');
    const figures=el('div',null,'instrumentFigures'),map=el('figure'),detail=el('figure');
    const navigator=el('canvas',null,'navigator'),native=el('canvas'),overviewCaption=el('figcaption'),caption=el('figcaption');
    navigator.setAttribute('aria-label','Serial face overview and native crop location');
    native.setAttribute('aria-label','Native image crop at selected coordinates');
    map.append(navigator,overviewCaption);detail.append(native,caption);figures.append(map,detail);
    const form=el('form',null,'comparison-controls');
    function input(label,key){
      const holder=el('label',label),node=el('input');
      node.type='number';node.step=1;node.min=0;node.required=true;
      if(params.has(key))node.value=params.get(key);
      holder.append(node);form.append(holder);return node;
    }
    const x=input('Column','x'),y=input('Row','y');
    form.append(el('button','Inspect'));
    const legend=el('div'),scope=el('small'),history=details('Source, votes and prediction record');
    root.append(stats,shortcuts,form,figures,legend,scope,history);
    const overviewRead=reader(notice), detailRead=reader(notice);
    let full,crop,revision=0;
    const inks={mask:[18,184,153],hit:[37,230,169],miss:[255,162,44],extra:[234,85,138],
      recovered:[44,202,173],lost:[240,125,35],shared:[132,130,255],other:[222,92,147]};
    const labels={
      mask:[['Selected by a majority',inks.mask]],
      prior:[['Earlier detector',inks.mask]],
      marked:[['Marked and selected',inks.hit],['Missed mark',inks.miss],['Unmarked selection',inks.extra]],
      difference:[['Recovered mark',inks.recovered],['Lost mark',inks.lost],['Both found',inks.shared],['Both missed',inks.other]]
    };
    function decode(v){
      for(const [k,encoded] of Object.entries(v.layers)){
        const bytes=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
        if(bytes.length!==v.view[0]*v.view[1])throw Error('Unexpected image dimensions.');
        v.layers[k]=bytes;
      }
      return v;
    }
    function draw(canvas,view){
      const [h,w]=view.view,F=view.folds.length,layer=view.layers;
      canvas.width=w;canvas.height=h;
      const ctx=canvas.getContext('2d'),pixels=ctx.createImageData(w,h);
      for(let i=0;i<w*h;i++){
        const v=layer.image[i],votes=layer.votes[i],selected=votes*2>F,truth=layer.drawing?.[i],prior=layer.prior?.[i];
        let ink;
        switch(mode.value){
          case 'mask': if(selected)ink=inks.mask;break;
          case 'prior': if(prior)ink=inks.mask;break;
          case 'votes': if(votes)ink=[30,95+155*votes/F,255-115*votes/F];break;
          case 'marked': if(truth||selected)ink=truth?(selected?inks.hit:inks.miss):inks.extra;break;
          case 'difference': if(truth)ink=selected?(prior?inks.shared:inks.recovered):(prior?inks.lost:inks.other);break;
        }
        const offset=i*4;
        for(let k=0;k<3;k++)pixels.data[offset+k]=ink?Math.round(.8*ink[k]+.2*v):v;
        pixels.data[offset+3]=255;
      }
      ctx.putImageData(pixels,0,0);
    }
    function paint(){
      if(!full)return;
      draw(navigator,full);
      const entries=labels[mode.value]||[];
      legend.replaceChildren(key(entries.map(([text,ink])=>[text,'rgb('+ink.join(',')+')'])));
      const n=full.folds.length;
      if(mode.value==='votes'){
        legend.replaceChildren(key(full.coverage.votes.map((_,i)=>[i+' of '+n,
          i?'rgb(30,'+Math.round(95+155*i/n)+','+Math.round(255-115*i/n)+')':'#777'])));
      }
      scope.textContent=full.metrics?'Only marked pixels determine recovery and loss. Unmarked selections may include structures outside the annotation.':
        'This face has no drawing. Its selected area and votes describe agreement only.';
      if(!crop)return;
      draw(native,crop);
      const box=navigator.getContext('2d'),[left,top]=crop.origin,[h,w]=crop.view;
      for(const [size,color] of [[6,'#1c3045'],[3,'#ffc353']]){
        box.strokeStyle=color;box.lineWidth=size;
        box.strokeRect(left/full.stride,top/full.stride,w/full.stride,h/full.stride);
      }
      caption.textContent='Columns '+left+'–'+(left+w-1)+' · Rows '+top+'–'+(top+h-1)+' · '+
        (w*crop.pitch_nm[0]/1000).toFixed(2)+' × '+(h*crop.pitch_nm[1]/1000).toFixed(2)+' µm';
      native.dataset.face=full.face;native.dataset.arm=full.arm;native.dataset.show=mode.value;
    }
    function query(){return {trial:t.id,plane:plane.value,arm:arm.value}}
    function save(){persist({plane:plane.value,arm:arm.value,show:mode.value,x:x.value,y:y.value},root.id)}
    function locate(a,b,persistView=true){
      if(!full)return;
      x.value=a;y.value=b;
      if(!form.reportValidity())return;
      if(persistView)save();
      const ticket=revision;
      crop=null;native.width=0;delete native.dataset.face;
      caption.textContent='Loading native pixels…';
      detailRead('/api/serial-face',{...query(),x:a,y:b},v=>{
        if(ticket!==revision)return;
        if(v.seal!==full.seal||v.arm!==full.arm||v.face!==full.face||v.stride!==1)throw Error('The two views have different sources.');
        crop=decode(v);paint();
      });
    }
    form.onsubmit=e=>{e.preventDefault();locate(x.valueAsNumber,y.valueAsNumber)};
    navigator.onclick=e=>{
      if(!full)return;
      const box=navigator.getBoundingClientRect();
      locate(Math.min(full.shape[1]-1,Math.floor((e.clientX-box.left)/box.width*full.shape[1])),
             Math.min(full.shape[0]-1,Math.floor((e.clientY-box.top)/box.height*full.shape[0])));
    };
    function refresh(updateURL=true){
      revision++;
      const marked=plane.value===d.held;
      for(const option of mode.options)option.disabled=!marked&&['marked','prior','difference'].includes(option.value);
      if(mode.selectedOptions[0].disabled)mode.value='mask';
      if(updateURL)save();
      full=crop=null;native.width=navigator.width=0;delete native.dataset.face;
      stats.replaceChildren();shortcuts.replaceChildren();legend.replaceChildren();caption.textContent=overviewCaption.textContent=scope.textContent='';
      history.replaceChildren(history.firstElementChild);
      overviewRead('/api/serial-face',query(),v=>{
        full=decode(v);
        if(full.face!==plane.value||full.arm!==arm.value||full.seal!==r.seal)throw Error('The requested face is not in this publication.');
        const [h,w]=full.shape,n=full.folds.length;
        x.max=w-1;y.max=h-1;
        const c=full.coverage;
        stats.append(metric('Selected pixels',c.selected.toLocaleString()),metric('Majority',Math.floor(n/2)+1+' of '+n));
        if(full.metrics){
          const m=full.metrics[full.arm];
          stats.append(metric('Dice',pct(m.dice)),metric('Recall',pct(m.recall)));
        }else stats.append(metric('Drawing','Unavailable'));
        const area=(100*c.selected/c.pixels).toLocaleString(undefined,{maximumSignificantDigits:4});
        overviewCaption.textContent='Face '+full.face+' · '+w.toLocaleString()+' × '+h.toLocaleString()+' px · '+full.pitch_nm[0]+' nm/px · '+area+'% selected';
        const names={recovered:'Recovered',lost:'Lost',missed:'Both missed'};
        if(full.focus){
          const jump=el('button','Inspect selection');
          jump.type='button';
          jump.onclick=()=>{mode.value='mask';locate(full.focus.x,full.focus.y)};
          shortcuts.append(jump);
        }
        for(const [k,a] of Object.entries(full.examples)){
          const jump=el('button',names[k]+' · '+a.pixels.toLocaleString()+' px');
          jump.type='button';
          jump.onclick=()=>{mode.value='difference';locate(a.x,a.y)};
          shortcuts.append(jump);
        }
        if(shortcuts.childElementCount)shortcuts.append(el('small','Each shortcut opens the middle pixel in row order for that category.'));
        history.append(el('p','Vote counts for the entire native image. Each frozen TEM fold casts one vote. The count does not measure biological probability.'),
          el('p',c.votes.map((num,i)=>i+' votes · '+num.toLocaleString()+' px').join('  /  ')),
          el('small','Source '+full.source),el('small','Mask '+full.mask),el('small','Prediction seal '+full.seal));
        paint();
        const difference=full.examples.lost||full.examples.recovered||full.examples.missed;
        const focus=(mode.value==='difference'&&difference)||full.focus||difference;
        const chosen=x.value&&y.value&&form.checkValidity();
        locate(chosen?x.valueAsNumber:focus?.x??Math.floor(w/2),
          chosen?y.valueAsNumber:focus?.y??Math.floor(h/2),updateURL);
      });
    }
    mode.onchange=()=>{save();paint()};
    plane.onchange=arm.onchange=()=>refresh();
    refresh(false);
    return root;
  }
  function gaps(t){
    const {root,tools}=panel('gapEvidence','Where did the predicted course change?',
      'Compare the same field at its training cutoffs. Open either image to see the original pixels. The table separates internal misses from chain ends and completely missed chains.');
    const d=t.registration.design,r=t.outcome.results,names={late:'Frozen average',directional:'Opposing tips',intensity:'Intensity only'};
    const cards=data.native_images?.[t.trial]||{};
    const field=menu(tools,'Field',Object.keys(r.evaluations).sort().map(f=>[f,f]),params.get('field')||d.target);
    const grid=menu(tools,'Grid',d.grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),params.get('grid')||'overlap');
    const rival=menu(tools,'Compare with',d.controls.map(a=>[a,names[a]]),params.get('control')||'late');
    const images=el('div',null,'profile-images'),legend=key([['Agreement','#25e6a9'],['Missed drawing','#ffa22c'],['Outside drawing','#ea558a']]);
    const wrap=el('div',null,'scroll'),note=el('p'),metrics=el('div',null,'metricRow');
    root.append(metrics,images,legend,note,wrap,el('small',
      'Counts refer to unique marked chain pixels. Requires a higher score counts gains that the changed cutoff alone would miss. The deployment images always use the original training calibration for that method.'));
    const title={internal:'Internal',terminal:'End',whole:'Whole chain',coincident:'Coincident',ambiguous:'Shared type',
                 originally_recovered:'Previously reached',all:'All traced'};
    function render(){
      const f=field.value,g=grid.value,c=rival.value,a=d.primary,row=r.evaluations[f][g];
      const cardsForField=cards[f]?.arms,changes=row.sites.deployed[a+'-minus-'+c];
      const deltaOmission=row.extra[g+'-'+a]-row.extra[g+'-'+c];
      const deltaDice=row.scores[g+'-'+a].whole.dice-row.scores[g+'-'+c].whole.dice;
      metrics.replaceChildren(metric('Dice change',(deltaDice>0?'+':'')+(100*deltaDice).toFixed(5)+' pp',tone(deltaDice)),
        metric('Longest miss',(deltaOmission>0?'+':'')+nm(deltaOmission),tone(-deltaOmission)),
        metric('Gained pixels',changes.all.gained.toLocaleString()),metric('Lost pixels',changes.all.lost.toLocaleString()));
      images.replaceChildren();
      for(const method of [c,a]){
        const figure=el('figure'),label=g+'-'+method;
        const score=row.scores[label].whole,card=cardsForField?.[label];
        if(card&&card.threshold===row.thresholds[label]&&card.dice===score.dice){
          const url='/api/trial-image?'+new URLSearchParams({trial:t.trial,field:f,arm:label});
          const anchor=ref('',url),image=el('img');
          image.alt=f+' · '+names[method]+' · '+g;
          image.src=url+'&preview=1';image.dataset.arm=label;
          image.onerror=()=>anchor.replaceWith(el('span','Local prediction could not be verified.'));
          anchor.append(image);figure.append(anchor);
        }else figure.append(el('small','Local image unavailable'));
        const caption=el('figcaption');
        caption.append(el('strong',names[method]+' · '+pct(score.dice)+' Dice'),
          el('small','Precision '+pct(score.precision)+' · Recall '+pct(score.recall)),
          el('small','Longest miss '+nm(row.extra[label])+' · Cutoff '+row.thresholds[label].toFixed(5)));
        figure.append(caption);images.append(figure);
      }
      legend.hidden=!cardsForField;
      const selected=r.proposals[f][g];
      const decision=selected.status==='abstain'?'Both corrections abstained · '+selected.reason+'. ':
        'Each correction selected '+selected.counts.directional.toLocaleString()+' pixels. '+
        selected.shared_pixels.toLocaleString()+' were shared. ';
      note.textContent=decision+'The original prediction had '+row.inventory.distinct_bounded_spans.toLocaleString()+
        ' distinct bounded misses. Before matching the pixel budget, opposing tips offered '+
        selected.available.directional.toLocaleString()+' pixels and intensity offered '+
        selected.available.intensity.toLocaleString()+'.';
      const table=el('table'),head=el('tr');
      head.append(...['Original status','Sites','Gained','Lost','Requires a higher score'].map(s=>el('th',s)));
      table.append(head);
      for(const [k,name] of Object.entries(title)){
        const v=changes[k],tr=el('tr');
        tr.append(el('th',name),...[v.sites,v.gained,v.lost,v.gain_requires_raise].map(x=>el('td',x.toLocaleString())));
        table.append(tr);
      }
      wrap.replaceChildren(table);
    }
    field.onchange=grid.onchange=rival.onchange=()=>{
      persist({field:field.value,grid:grid.value,control:rival.value},root.id);render();
    };
    render();return root;
  }
  function orientation(t){
    const {root,tools,notice}=panel('orientationEvidence','What did the second view change?',
      'Compare the mean with one view of exactly the same tissue. Switch to the acquired cutoff to isolate the effect of recalibration. Open an image to inspect its native pixels.');
    const d=t.registration.design,r=t.outcome.results;
    const labels={acquired:'Acquired',transpose:'Transposed',mean:'Two-view mean'};
    const fields=Object.keys(r.fields).sort();
    const field=menu(tools,'Field',fields.map(f=>[f,f]),params.get('field')||fields[0]);
    const grid=menu(tools,'Grid',d.grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),params.get('grid')||'overlap');
    const compare=menu(tools,'Compare with',d.controls.map(a=>[a,labels[a]]),params.get('control')||d.controls[0]);
    const policy=menu(tools,'Cutoff',[['deployed','Each view’s own'],['shared','Acquired for all']],params.get('policy')||'deployed');
    const totals=el('div',null,'metricRow'),images=el('div',null,'profile-images'),wrap=el('div',null,'scroll');
    const legend=key([['Agreement','#25e6a9'],['Missed drawing','#ffa22c'],['Outside drawing','#ea558a']]);
    const note=el('p');
    root.append(totals,images,legend,wrap,note,el('small',
      'The rows count every native pixel once. Differences between the views measure sensitivity to exchanging axes. The reference is a drawing with variable brush width.'));
    function render(){
      const f=field.value,g=grid.value,c=compare.value,p=policy.value,a=d.primary;
      const row=r.fields[f],membership=row.membership[g][p],change=membership.changes[c];
      function reading(arm){
        if(p==='shared')return row.shared[g][arm];
        const label=g+'-'+arm;
        return {whole:row.metrics[label].whole,omission_nm:row.extra[label],threshold:row.thresholds[label]};
      }
      const primary=reading(a),before=reading(c),dice=primary.whole.dice-before.whole.dice;
      const missed=primary.omission_nm-before.omission_nm;
      totals.replaceChildren(metric('Field Dice change',delta(dice),tone(dice)),
        metric('Omission change',(missed>0?'+':'')+nm(missed),tone(-missed)),
        metric('Marks recovered',change.recovered.toLocaleString()),metric('Marks lost',change.lost.toLocaleString()));
      notice.textContent='';
      images.replaceChildren();
      for(const arm of [c,a]){
        const v=reading(arm),summary=v.whole,fig=el('figure'),caption=el('figcaption');
        const url='/api/trial-image?'+new URLSearchParams({trial:t.trial,field:f,arm:g+'-'+arm,policy:p});
        const link=ref('',url),img=el('img');
        img.alt=f+' · '+labels[arm]+' · '+grid.selectedOptions[0].text+' · '+policy.selectedOptions[0].text;
        img.src=url+'&preview=1';
        img.onerror=()=>link.replaceWith(el('small','This local score map could not be verified.'));
        link.append(img);
        caption.append(el('strong',labels[arm]+' · '+pct(summary.dice)+' Dice'),
          el('small','Precision '+pct(summary.precision)+' · Recall '+pct(summary.recall)),
          el('small','Longest miss '+nm(v.omission_nm)+' · Cutoff '+v.threshold.toFixed(5)));
        fig.append(link,caption);images.append(fig);
      }
      const table=el('table'),head=el('tr');
      head.append(...['Views selecting pixel','Pixels','Marked','Selected by mean','Marked and selected'].map(k=>el('th',k)));
      table.append(head);
      for(const [name,text] of [['both','Both'],['acquired_only','Acquired only'],['transpose_only','Transposed only'],['neither','Neither']]){
        const x=membership.patterns[name],tr=el('tr');
        tr.append(el('th',text),...[x.pixels,x.marked,x.mean_selected,x.mean_hits].map(v=>el('td',v.toLocaleString())));
        table.append(tr);
      }
      wrap.replaceChildren(table);
      const disagreement=membership.disagreement[a];
      const units=v=>v.absolute===null?'unavailable':v.absolute.toFixed(4);
      note.textContent='Mean absolute logit difference at marks missed by the mean · '+units(disagreement.missed)+
        '. At marks it covered · '+units(disagreement.covered)+'. The mean selected '+change.added.toLocaleString()+
        ' additional pixels and removed '+change.removed.toLocaleString()+' relative to '+labels[c].toLowerCase()+'.';
    }
    field.onchange=grid.onchange=compare.onchange=policy.onchange=()=>{
      persist({field:field.value,grid:grid.value,control:compare.value,policy:policy.value},root.id);render();
    };
    render();return root;
  }
  function readout(t){
    const d=t.registration.design,r=t.outcome?.results,spatial=d.operator==='spatial-head';
    const {root,tools,notice}=panel('readoutEvidence',
      spatial?'What did the neighboring responses contribute?':'Did the cutoff travel between fields?',
      spatial?'Compare the learned spatial correction against the same two center scores, fixed filters or the original average. A second cutoff matches training recall to the original average.':
        'The three transformations keep the score ordering within a field, apart from ties at storage precision. Inspect the selected area and the marked pixels that change at the new cutoff.');
    if(!r){
      notice.textContent='The harness will release these comparisons after all nine fields are sealed and evaluated.';
      return root;
    }
    const names={late:'Frozen average',pointwise:'Center only',spatial:'Learned spatial',uniform:'Five-point average',
      gaussian50:'Gaussian · 50 nm',gaussian100:'Gaussian · 100 nm',centered:'Subtract median',
      opposite:'Add median',midrank:'Within-field rank'};
    const fields=Object.keys(r.fields).sort();
    const field=menu(tools,'Field',fields.map(f=>[f,f]),params.get('field')||fields[0]);
    const grid=menu(tools,'Grid',d.grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),params.get('grid')||'overlap');
    const compare=menu(tools,'Compare with',d.controls.map(a=>[a,names[a]]),params.get('control')||d.controls[0]);
    const policy=spatial?menu(tools,'Cutoff',[['deployed','Training Dice'],['matched','Matched training recall']],
      params.get('policy')||'deployed'):null;
    const totals=el('div',null,'metricRow'),images=el('div',null,'profile-images'),wrap=el('div',null,'scroll');
    const legend=key([['Agreement','#25e6a9'],['Missed drawing','#ffa22c'],['Outside drawing','#ea558a']]);
    const note=el('p'),info=el('p');
    root.append(totals,images,legend,note,wrap,info);
    function render(){
      const f=field.value,g=grid.value,c=compare.value,a=d.primary,p=policy?.value||'deployed';
      const row=r.fields[f],evaluation=r.evaluations[f][g];
      const moves=spatial?row.transitions[g][p]:row.transitions[g];
      const change=moves.vs_controls[c];
      const read=arm=>{
        if(p==='matched')return row.matched[g][arm];
        const label=g+'-'+arm;
        return {whole:row.metrics[label].whole,threshold:row.thresholds[label],omission_nm:row.extra[label]};
      };
      const primary=read(a),before=read(c);
      const dice=primary.whole.dice-before.whole.dice,missed=primary.omission_nm-before.omission_nm;
      totals.replaceChildren(metric('Field Dice change',delta(dice),tone(dice)),
        metric('Longest miss change',(missed>0?'+':'')+nm(missed),tone(-missed)),
        metric('Marks recovered',change.recovered.toLocaleString()),metric('Marks lost',change.lost.toLocaleString()));
      notice.textContent='Region '+evaluation.fold+' excluded · '+(p==='matched'?'Cutoffs matched on training fields':'Cutoffs set by training Dice');
      images.replaceChildren();
      if(data.images)for(const arm of [c,a]){
        const v=read(arm),fig=el('figure'),caption=el('figcaption');
        const url='/api/trial-image?'+new URLSearchParams({trial:t.trial,field:f,arm:g+'-'+arm,policy:p});
        const link=ref('',url),img=el('img');
        img.alt=f+' · '+names[arm]+' · '+grid.selectedOptions[0].text+' · '+p;
        img.dataset.arm=g+'-'+arm;
        img.onerror=()=>link.replaceWith(el('small','This local prediction could not be verified.'));
        img.src=url+'&preview=1';
        link.append(img);
        caption.append(el('strong',names[arm]+' · '+pct(v.whole.dice)+' Dice'),
          el('small','Precision '+pct(v.whole.precision)+' · Recall '+pct(v.whole.recall)),
          el('small','Longest miss '+nm(v.omission_nm)+' · Cutoff '+v.threshold.toFixed(5)));
        fig.append(link,caption);images.append(fig);
      }
      legend.hidden=!data.images;
      note.textContent='Compared with '+names[c].toLowerCase()+', the candidate selected '+
        change.new_unmarked.toLocaleString()+' new unmarked pixels and removed '+
        change.removed_unmarked.toLocaleString()+'. The drawings have variable brush widths.';
      const table=el('table'),head=el('tr');
      const labels=['Method','Training recall','Held recall','Dice','Longest miss','Selected / marked'];
      if(!spatial)labels.push('Rounding changes','Merged levels');
      head.append(...labels.map(k=>el('th',k)));table.append(head);
      for(const arm of d.arms){
        const v=read(arm),tr=el('tr'),cut=row.policies[g][arm];
        const training=p==='matched'?cut.matched.actual:cut.training;
        const values=[pct(training.recall),pct(v.whole.recall),pct(v.whole.dice),nm(v.omission_nm),
          (v.whole.predicted/v.whole.painted).toFixed(3)+'×'];
        if(!spatial){
          const audit=row.audit[g][arm];
          values.push(audit.rounding.changed.toLocaleString(),audit.ties.merged_levels.toLocaleString());
        }
        tr.append(el('th',names[arm]),...values.map(x=>el('td',x)));table.append(tr);
      }
      wrap.replaceChildren(table);
      if(spatial){
        const radius=r.predictions[f].spacing;
        const source=evaluation.fold===d.fold?'the timed training fold':'the four remaining folds';
        info.textContent='Neighbor distance '+nm(radius.actual_nm)+' · '+radius.radius+' native pixels. This calibration comes from '+source+
          '. Matching training recall does not force equal recall on the held field.';
      }else{
        const audit=row.audit[g][a];
        const areas=Object.entries(audit.areas).map(([level,x])=>pct(Number(level))+' area · '+delta(x.delta_R));
        info.textContent='Median '+audit.median.toFixed(5)+' · Effective raw cutoff '+audit.rounding.effective_raw.toFixed(5)+
          '. Change in skeleton recovery after centering at fixed area compared with the frozen average. '+areas.join(' / ')+'.';
      }
    }
    for(const item of [field,grid,compare,policy].filter(Boolean))item.onchange=()=>{
      persist({field:field.value,grid:grid.value,control:compare.value,policy:policy?.value||'deployed'},root.id);
      render();
    };
    render();return root;
  }
  return {profiles,references,serial,gaps,orientation,readout};
})();
