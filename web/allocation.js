'use strict';

window.allocationEvidence=function(t){
  const root=el('section',null,'resultCard instrument');
  root.id='allocationEvidence';
  root.setAttribute('aria-labelledby','allocationTitle');
  const heading=title('Does averaging recover more of the drawing?');
  heading.querySelector('h2').id='allocationTitle';
  const notice=el('small',null,'instrumentNotice');
  notice.id='allocationStatus';
  notice.setAttribute('role','status');
  root.append(heading,el('p','Exploratory comparison on reused TEM drawings. Each view selects the same number of pixels. The mean averages both score maps before ranking.'),notice);
  const d=t.registration?.design, result=t.outcome?.results;
  if(d?.operator!=='axis-budget'||!result){
    root.dataset.state='locked';
    notice.textContent='Locked until publication. The harness must seal and evaluate every field, grid and area budget before releasing images or scores.';
    return root;
  }
  const {summary,predictions,evaluations}=result;
  const fields=Object.keys(evaluations||{}).sort();
  if(!t.registration.identity||t.outcome.registration!==t.registration.identity||t.trial!==d.proposal||
     !result.barrier||!predictions||!fields.length||!summary?.grids||!summary.checks||
     d.grids.some(g=>d.settings.budgets.some(b=>typeof summary.checks[g+'/'+b]!=='boolean'||
       summary.grids[g]?.[b]?.passed!==summary.checks[g+'/'+b]))){
    root.dataset.state='unverified';
    notice.textContent='The published measurements could not be matched to this registration.';
    return root;
  }

  const names={acquired:'Acquired input',transpose:'Transpose restored',mean:'Mean of both'};
  const percent=b=>String(Math.round(Number(b)*100));
  const count=n=>n.toLocaleString();
  const nm=n=>n.toFixed(2)+' nm';
  const changeNm=n=>n&&Math.abs(n)<.005?(n>0?'+':'−')+'<0.01 nm':(n>0?'+':'')+nm(n);
  const checks=Object.values(summary.checks);
  const resultLine=el('p');
  resultLine.id='allocationDecision';
  resultLine.append(el('strong',summary.prediction_met?'Averaging passed the test. ':'Averaging failed the test. '),
    checks.filter(Boolean).length+' of '+checks.length+' grid and budget combinations passed. '+
    'This measures coverage of existing marks. It cannot establish physical boundaries.');
  root.insertBefore(resultLine,notice);
  const tools=el('div',null,'comparison-controls');
  const initial=new URLSearchParams(location.search);
  function menu(key,label,options,fallback){
    const box=el('label',label),input=el('select');
    input.id='allocation'+key;
    input.name=key.toLowerCase();
    for(const [value,text] of options)input.add(new Option(text,value));
    const requested=initial.get(input.name);
    input.value=options.some(([v])=>v===requested)?requested:fallback;
    box.append(input);
    tools.append(box);
    return input;
  }
  const field=menu('Field','Field',fields.map(f=>[f,f]),fields[0]);
  const grid=menu('Grid','Grid',d.grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),'overlap');
  const budget=menu('Budget','Area budget',d.settings.budgets.map(b=>[b,percent(b)+'% of acquired area']),'1.0');
  const body=el('div');
  root.insertBefore(tools,notice);
  root.append(body);

  function table(id,label,headers){
    const wrap=el('div',null,'scroll'),node=el('table'),heading=el('tr');
    node.id='allocation'+id;
    node.setAttribute('aria-label',label);
    for(const h of headers){
      const cell=el('th',h);
      cell.scope='col';
      heading.append(cell);
    }
    node.append(heading);
    wrap.append(node);
    return {wrap,add(name,values){
      const tr=el('tr'),th=el('th',name);
      th.scope='row';
      tr.append(th);
      for(const v of values)tr.append(v instanceof Node?v:el('td',v));
      node.append(tr);
    }};
  }
  function difference(v){
    return [el('td',delta(v.recall),tone(v.recall)),el('td',changeNm(v.omission_nm),tone(-v.omission_nm))];
  }
  function preview(f,g,b,method,record){
    const figure=el('figure'),caption=el('figcaption');
    const arm=[g,method,percent(b)].join('-');
    const url='/api/trial-image?'+new URLSearchParams({trial:t.trial,field:f,arm,policy:'deployed'});
    const image=el('img'),anchor=ref('',url);
    image.alt=[f,names[method],g,percent(b)+'% area','Open full mask against drawing'].join(' · ');
    image.dataset.arm=arm;
    image.dataset.policy='deployed';
    image.onerror=()=>anchor.replaceWith(el('small','This local mask could not be verified.','image-missing'));
    anchor.append(image);
    caption.append(el('strong',names[method]),
      el('small',pct(record.whole.recall)+' recall · '+count(record.whole.intersection)+' drawn pixels recovered'),
      el('small',nm(record.omission_nm)+' mean longest miss'),
      el('small',nm(record.longest_nm)+' single longest miss'));
    figure.append(anchor,caption);
    image.src=url+'&preview=1';
    return figure;
  }
  function render(){
    const f=field.value,g=grid.value,b=budget.value;
    const p=predictions[f]?.[g],row=evaluations[f]?.[g],block=summary.grids[g]?.[b];
    const selected=p?.budgets?.[b],measured=row?.budgets?.[b];
    Object.assign(root.dataset,{field:f,grid:g,budget:b});
    const tiesOpen=body.querySelector('#allocationTies')?.closest('details')?.open;
    const regionsOpen=body.querySelector('#allocationRegions')?.closest('details')?.open;
    body.replaceChildren();
    if(!selected||!measured||!block||!p.receipt||row.prediction!==p.receipt||
       [p,row].some(v=>v.field!==f||v.grid!==g||v.fold!==p.fold)||selected.k!==measured.k||
       d.arms.some(a=>{
         const locked=selected.arms?.[a],score=measured.arms?.[a];
         return !locked?.mask_sha256||locked.mask_sha256!==score?.mask_sha256||
           score.whole?.predicted!==selected.k||locked.above+locked.taken!==selected.k||
           !(locked.taken>=1&&locked.taken<=locked.tied)||locked.monotone!==true;
       })){
      root.dataset.state='unverified';
      notice.textContent='This selection does not match the published field, area or mask identity.';
      return;
    }
    root.dataset.state='released';
    const k=selected.k,arms=measured.arms;
    notice.textContent=f+' · '+p.fold+' excluded from training · '+grid.selectedOptions[0].text+
      ' grid · '+count(k)+' pixels per view ('+pct(k/p.valid_pixels)+' of the field).';
    const images=el('div',null,'profile-images');
    images.id='allocationImages';
    images.style.gridTemplateColumns='repeat(auto-fit,minmax(min(100%, 180px),1fr))';
    const legend=el('div',null,'legend');
    if(data.images){
      for(const a of d.arms)images.append(preview(f,g,b,a,arms[a]));
      for(const [label,color] of [['Agreement','#25e6a9'],['Missed drawing','#ffa22c'],['Outside drawing','#ea558a']]){
        const chip=el('span',label);
        chip.style.setProperty('--chip',color);
        legend.append(chip);
      }
      body.append(images,legend);
    }else{
      body.append(el('small','Mask previews require the local acquisition archive.'));
      const scores=table('Scores','Selected field coverage',['View','Recall','Marked hits','Mean longest miss','Single longest miss']);
      for(const a of d.arms){
        const v=arms[a];
        scores.add(names[a],[pct(v.whole.recall),count(v.whole.intersection),nm(v.omission_nm),nm(v.longest_nm)]);
      }
      body.append(scores.wrap);
    }
    body.append(el('small',count(arms.mean.whole.painted)+' drawn pixels · '+count(row.geometry.chains)+
      ' chains. The test averages the longest missed stretch on each chain. Shorter is better. Pixels outside the drawing have unknown anatomy.'));

    const effects=table('Changes','Mean minus each single view on '+f,
      ['Mean minus','Recall','Mean longest miss','Drawn pixels gained','Drawn pixels lost','Pixels exchanged']);
    for(const a of d.controls){
      const v=measured.changes[a];
      effects.add(names[a],[...difference(block.controls[a].fields[f]),count(v.gained),count(v.lost),count(v.exchanged)]);
    }
    body.append(el('h3','What changed on '+f+'?'),effects.wrap,
      el('small','Recall changes use percentage points. Each pixel entering the selection displaces one other pixel.'));

    const audit=details('Pixel counts and score ties');
    audit.open=!!tiesOpen;
    const ties=table('Ties','Selection at the budget boundary',
      ['Map','Last score','Above','Taken at score','Last row, column']);
    for(const a of d.arms){
      const v=selected.arms[a];
      ties.add(names[a],[v.cutoff,count(v.above),count(v.taken)+' of '+count(v.tied),v.last_tie.join(', ')]);
    }
    audit.append(el('p','The acquired cutoff of '+p.threshold+' selected '+count(p.acquired_count)+
      ' pixels. This comparison takes the top '+count(k)+' scores per map, rounded from '+percent(b)+'% of that count.'),
      ties.wrap,el('small','At a tied score, smaller row wins, then smaller column. Coordinates start at zero. Cubing the scores preserved every selection.'),
      el('small','Prediction SHA-256 · '+p.receipt,'instrumentNotice'));
    body.append(audit);

    const groups=Object.keys(block.controls.acquired.regions).sort();
    const regions=table('Regions','Mean versus each single view by excluded region',
      ['Mean minus','Region','Recall','Mean longest miss','Recall without region','Miss without region']);
    for(const a of d.controls){
      const effect=block.controls[a];
      for(const group of groups)regions.add(names[a],[group,...difference(effect.regions[group]),...difference(effect.without[group])]);
      regions.add(names[a],['All regions',...difference(effect.delta),'—','—']);
    }
    const breakdown=details('Compare regions and leave one out');
    breakdown.open=!!regionsOpen;
    breakdown.append(el('p','Fields have equal weight within each region. The last two columns exclude the named region and average the others equally.'),regions.wrap);
    const joint=block.joint_regions;
    body.append(el('h3','Across the five regions'),
      el('p',joint.length+' of '+groups.length+' regions gained recall and shortened misses against both views'+
        (joint.length?' ('+joint.join(', ')+')':'')+'. This grid and budget '+(block.passed?'passed':'failed')+' the test.'),
      el('small','At least four regions must improve on both measures. Removing any one region must preserve both mean gains against each single view. All grids and budgets must pass.'),
      breakdown);
  }
  tools.onchange=()=>{
    const url=new URL(location.href);
    for(const input of [field,grid,budget])url.searchParams.set(input.name,input.value);
    url.hash=root.id;
    history.replaceState(history.state,'',url);
    render();
  };
  render();
  return root;
};
