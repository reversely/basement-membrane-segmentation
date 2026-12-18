'use strict';

window.pairingEvidence=function(t){
  const root=el('section',null,'resultCard instrument');
  root.id='pairingEvidence';
  const heading=title('Compare depth and training schedule');
  heading.querySelector('h2').id='pairingTitle';
  root.setAttribute('aria-labelledby','pairingTitle');
  const notice=el('small',null,'instrumentNotice');
  notice.id='pairingStatus';
  notice.setAttribute('role','status');
  root.append(heading,notice);
  const design=t.registration?.design, r=t.outcome?.results;
  if(design?.operator!=='depth-pairing'||!r){
    notice.textContent='Locked until publication. Every schedule, field and grid must be sealed and evaluated before results appear.';
    return root;
  }
  if(t.outcome.registration!==t.registration.identity){
    notice.textContent='The published scores could not be matched to this registration.';
    return root;
  }

  const names={
    ma:'M-A · Middle',mb:'M-B · Middle',fa:'F-A · Final',fb:'F-B · Final',
    u:'U · M-A + M-B',v:'V · F-A + F-B',
    'cross-ab':'Independent · M-A + F-B','cross-ba':'Independent · M-B + F-A',
    'shared-a':'Shared · M-A + F-A','shared-b':'Shared · M-B + F-B'
  };
  const intro=el('p','M and F use middle and final encoder features. A and B set the initialization and training order. Each two-head map averages logits before calibration.');
  const query=new URLSearchParams(location.search);
  const controls=el('div',null,'comparison-controls');
  function menu(id,label,options,fallback){
    const wrapper=el('label',label), input=el('select');
    input.id='pairing'+id;
    input.name=id.toLowerCase();
    const requested=query.get(input.name);
    for(const [key,value] of options)input.add(new Option(value,key));
    input.value=options.some(([key])=>key===requested)?requested:fallback;
    wrapper.append(input);controls.append(wrapper);
    return input;
  }
  const pairs=Object.keys(r.summary.pairs).sort();
  const pair=menu('Pair','Schedule pair',pairs.map(p=>[p,p.toUpperCase()]),pairs[0]);
  const grids=Object.keys(r.summary.grids);
  const grid=menu('Grid','Grid',grids.map(g=>[g,g==='overlap'?'Overlap':'Original']),r.summary.attribution.grid);
  const fields=Object.keys(r.observations[pair.value]).sort();
  const field=menu('Field','Field',fields.map(f=>[f,f+' · '+r.observations[pair.value][f][grid.value].fold+' excluded']),fields[0]);
  const policy=menu('Policy','Cutoff',[['deployed','Training Dice'],['matched','Matched training recall']],'deployed');
  const arms=design.arms.map(a=>[a,names[a]]);
  const control=menu('Control','Control',arms,'u');
  const candidate=menu('Candidate','Candidate',arms,'cross-ab');
  if(candidate.value===control.value)candidate.value=control.value==='cross-ab'?'cross-ba':'cross-ab';
  root.insertBefore(intro,notice);
  root.insertBefore(controls,notice);
  function block(id,cls){
    const n=el('div',null,cls);
    n.id='pairing'+id;
    return n;
  }
  const changes=block('Deltas','metricRow'), images=block('Images','profile-images');
  const scores=block('Scores','scroll'), legend=el('div',null,'legend');
  const note=el('p'), attribution=block('Attribution','scroll');
  const comparison=el('p'), audit=details('Cutoffs, pixel counts and prediction identities');
  const breakdown=details('Compare all fields in this schedule pair');
  for(const [label,color] of [['Agreement','#25e6a9'],['Missed drawing','#ffa22c'],['Outside drawing','#ea558a']]){
    const chip=el('span',label);
    chip.style.setProperty('--chip',color);
    legend.append(chip);
  }
  root.append(changes,images,legend,note,scores,
    el('small','Longest miss averages the longest missed stretch on each marked chain. Shorter is better. Missing denominators are shown as unavailable.'),
    audit,el('h3','Independent and shared schedules'),comparison,attribution,breakdown);

  const nm=v=>v==null?'Unavailable':v.toFixed(2)+' nm';
  const signedNm=v=>v==null?'Unavailable':(v>0?'+':'')+nm(v);
  const diff=(a,b)=>a==null||b==null?null:a-b;
  const amount=n=>n==null?'Unavailable':n.toLocaleString();
  function table(label,headers){
    const node=el('table'),header=el('tr');
    node.setAttribute('aria-label',label);
    for(const name of headers){
      const th=el('th',name);
      th.scope='col';header.append(th);
    }
    node.append(header);
    return node;
  }
  function add(node,label,values){
    const tr=el('tr'),th=el('th',label);
    th.scope='row';tr.append(th);
    for(const value of values)tr.append(el('td',value));
    node.append(tr);
  }
  function preview(role,arm,row,point){
    const figure=el('figure'), caption=el('figcaption');
    const label=[row.pair,row.grid,arm].join('-');
    const url='/api/trial-image?'+new URLSearchParams({
      trial:t.trial,field:row.field,arm:label,policy:policy.value
    });
    const anchor=ref('',url),image=el('img');
    image.alt=[role,names[arm],row.field,row.pair,row.grid,policy.selectedOptions[0].text].join(' · ');
    image.dataset.arm=label;
    image.dataset.policy=policy.value;
    image.onerror=()=>{
      anchor.replaceWith(el('small','The local mask could not be verified.','image-missing'));
    };
    anchor.append(image);
    caption.append(el('strong',role+' · '+names[arm]),
      el('small',pct(point.whole.dice)+' Dice · '+nm(point.omission_nm)+' longest miss'),
      el('small','Cutoff '+point.threshold));
    figure.append(anchor,caption);
    image.src=url+'&preview=1';
    return figure;
  }
  function render(){
    const p=pair.value,f=field.value,g=grid.value,matched=policy.value==='matched';
    const a=candidate.value,b=control.value;
    const row=r.observations[p][f][g], estimate=r.summary.pairs[p][g];
    if(row.pair!==p||row.field!==f||row.grid!==g||row.prediction!==r.predictions[p][f]){
      notice.textContent='This field does not match the released prediction lock.';
      for(const node of [changes,images,note,scores,comparison,attribution])node.replaceChildren();
      audit.hidden=breakdown.hidden=legend.hidden=true;
      return;
    }
    const read=k=>matched?row.arms[k].matched:row.arms[k];
    const left=read(b),right=read(a);
    const rate=k=>diff(right.whole[k],left.whole[k]);
    const missed=diff(right.omission_nm,left.omission_nm);
    const seeds='Schedule A · '+row.seeds.a+'   /   B · '+row.seeds.b;
    notice.textContent=p.toUpperCase()+' · '+seeds+' · '+row.fold+' excluded from training';
    changes.replaceChildren(metric('Dice change',delta(rate('dice')),tone(rate('dice'))),
      metric('Precision change',delta(rate('precision')),tone(rate('precision'))),
      metric('Recall change',delta(rate('recall')),tone(rate('recall'))),
      metric('Longest miss change',signedNm(missed),missed==null?'':tone(-missed)));
    if(data.images)images.replaceChildren(preview('Control',b,row,left),preview('Candidate',a,row,right));
    else images.replaceChildren(el('small','Mask previews require the local acquisition archive.'));
    legend.hidden=!data.images;
    audit.hidden=breakdown.hidden=false;
    note.textContent='Candidate minus control on '+f+'. '+(matched?
      'Each training cutoff targets U’s deployed training recall of '+pct(left.target)+'. Held recall can differ.':
      'Each map uses its own cutoff chosen by training Dice.');
    const metrics=table('Held field and training calibration',[
      'Map','Training recall',...(matched?['Residual vs U']:[]),'Held recall','Precision','Dice','Longest miss']);
    const counts=table('Exact calibrated cutoffs and native pixels',[
      'Map','Cutoff','Selected','Painted','Intersection']);
    const proof=el('div');
    for(const [role,k] of [['Control',b],['Candidate',a]]){
      const raw=row.arms[k],point=read(k),whole=point.whole;
      const training=matched?point.actual:raw.training;
      add(metrics,role,[pct(training.recall),...(matched?[delta(point.residual)]:[]),
        pct(whole.recall),pct(whole.precision),pct(whole.dice),nm(point.omission_nm)]);
      add(counts,role,[point.threshold,amount(whole.predicted),amount(whole.painted),amount(whole.intersection)]);
      proof.append(el('small',role+' · '+names[k]+' · Matched training recall target '+raw.matched.target+
        ' · Actual '+raw.matched.actual.recall+' · Residual '+raw.matched.residual),
        el('small','Map SHA-256 '+raw.map),
        el('small','Fitted state '+raw.fitted_state_hash));
    }
    add(metrics,'Change',[delta(diff((matched?right.actual:right.training).recall,
      (matched?left.actual:left.training).recall)),...(matched?[delta(diff(right.residual,left.residual))]:[]),
      delta(rate('recall')),delta(rate('precision')),delta(rate('dice')),signedNm(missed)]);
    scores.replaceChildren(metrics);
    const countWrap=el('div',null,'scroll');
    countWrap.append(counts);
    audit.replaceChildren(audit.querySelector('summary'),countWrap,proof,
      el('small','Calibration '+row.calibration),el('small','Prediction '+row.prediction),
      el('small','Panel seal '+r.seal));

    // These are released scores of the two maps in each cell. Only individual
    // trained maps and their registered logit blends have corresponding masks.
    const key=k=>matched?'matched_'+k:k;
    const cell=estimate.fields[f];
    const cells=table('Mean scores for this field and schedule pair',
      ['Score average','Dice','Precision','Recall','Longest miss']);
    for(const [name,label] of [['c','C · Independent'],['shared','Shared'],['balanced','Balanced · U and V']]){
      const v=cell.arms[name];
      add(cells,label,[pct(v[key('dice')]),pct(v[key('precision')]),pct(v[key('recall')]),nm(v[key('omission_nm')])]);
    }
    for(const [name,label] of [['c-minus-shared','C minus shared'],[design.primary,'C minus balanced']]){
      const v=cell.comparisons[name];
      add(cells,label,[delta(v[key('dice')]),delta(v[key('precision')]),delta(v[key('recall')]),
        signedNm(v[key('omission_nm')])]);
    }
    comparison.textContent=f+' · '+p.toUpperCase()+' · '+grid.selectedOptions[0].text+' · '+
      policy.selectedOptions[0].text+'. C averages the scores of M-A + F-B and M-B + F-A. Shared pairs use the same schedule at both depths. Balanced averages U and V. Each map is scored separately.'+
      (matched?' Matching training recall is a diagnostic. The primary comparison uses training Dice cutoffs.':'');
    attribution.replaceChildren(cells);
    const all=table('Independent minus balanced by field, region and schedule pair',
      ['Region or field','C Dice','Balanced Dice','Dice change','C vs shared','Miss change vs U']);
    function effect(label,v){
      add(all,label,[pct(v.arms.c[key('dice')]),pct(v.arms.balanced[key('dice')]),
        delta(v.comparisons[design.primary][key('dice')]),delta(v.comparisons['c-minus-shared'][key('dice')]),
        signedNm(v.comparisons['c-minus-u'][key('omission_nm')])]);
    }
    for(const group of Object.keys(estimate.regions).sort()){
      for(const name of fields)if(r.observations[p][name][g].fold===group)effect(group+' · '+name,estimate.fields[name]);
      effect(group+' mean',estimate.regions[group]);
    }
    effect(p.toUpperCase()+' · Equal regions',estimate);
    effect('All pairs',r.summary.grids[g]);
    const wrap=el('div',null,'scroll');
    wrap.append(all);
    breakdown.replaceChildren(breakdown.querySelector('summary'),
      el('p','Dice change compares C with balanced. C vs shared is a Dice difference. Miss change compares C with two middle heads. The same drawings are reused across schedules.'),wrap);
    for(const selector of controls.querySelectorAll('select'))root.dataset[selector.name]=selector.value;
  }
  controls.onchange=event=>{
    // Choosing the other displayed arm swaps the two, retaining a paired comparison.
    if(control.value===candidate.value){
      if(event.target===control)candidate.value=root.dataset.control;
      else control.value=root.dataset.candidate;
    }
    const url=new URL(location.href);
    for(const input of controls.querySelectorAll('select'))url.searchParams.set(input.name,input.value);
    url.hash=root.id;
    history.replaceState(history.state,'',url);
    render();
  };
  render();
  return root;
};
