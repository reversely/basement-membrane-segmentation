'use strict';

window.flankEvidence=function(t){
  const root=el('section',null,'resultCard instrument serialStack');
  root.id='flankEvidence';
  const heading=title('Do opposing flanks line up?');
  heading.querySelector('h2').id='flankTitle';
  root.setAttribute('aria-labelledby','flankTitle');
  const notice=el('small',null,'instrumentNotice');
  notice.id='flankStatus';
  notice.setAttribute('role','status');
  root.append(heading,notice);

  const d=t.registration?.design, result=t.outcome?.results;
  if(t.superseded_by){
    notice.textContent='Stopped before the first prediction was saved. No drawing was evaluated.';
    const replacement=topics[t.superseded_by];
    if(replacement)root.append(link('Open the corrected comparison →',
      route(replacement.area,'findings',replacement.id)));
    return root;
  }
  if(d?.operator!=='flank-alignment'||!result){
    notice.textContent='Locked until publication. The harness seals every field and every shift before opening the drawings.';
    return root;
  }
  const parent=topics[d.source_trial];
  if(!parent?.outcome?.results||parent.registration?.identity!==d.panel||
     parent.outcome.result_digest!==d.outcome||t.outcome.registration!==t.registration.identity){
    notice.textContent='The released profiles could not be matched to the original window study.';
    return root;
  }
  const {predictions,evaluations,summary}=result;
  const {samples}=parent.outcome.results;
  const fields=Object.keys(predictions).sort();
  const undrawn=fields.filter(f=>!samples[f]);
  const initial=new URLSearchParams(location.search);
  const tools=el('div',null,'comparison-controls');
  function control(id,label){
    const box=el('label',label), input=el('select');
    input.id='flank'+id;
    box.append(input);
    tools.append(box);
    return input;
  }
  function options(input,choices,requested){
    input.replaceChildren(...choices.map(([id,label])=>new Option(label,id)));
    if(choices.some(([id])=>String(id)===requested))input.value=requested;
  }
  const field=control('Field','Field'), offset=control('Offset','Shift lower flank');
  const pick=control('Window','Window by aligned rank');
  const scored=fields.filter(f=>evaluations[f]);
  const sensitive=scored.toSorted((a,b)=>Math.abs(summary.fields[b].delta.value)-
    Math.abs(summary.fields[a].delta.value))[0];
  options(field,fields.map(f=>[f,f+(samples[f]?' · Scored':' · No drawing')]),initial.get('field')||sensitive);
  function block(id,cls){
    const n=el('div',null,cls);
    n.id='flank'+id;
    return n;
  }
  const totals=block('Totals','metricRow'), paired=block('Paired'), slots=block('Slots','scroll');
  const profiles=block('Profiles','traceImages'), selected=block('Selected'), evidence=block('Source');
  selected.setAttribute('aria-live','polite');
  selected.setAttribute('aria-atomic','true');
  const legend=el('div',null,'legend');
  const colors={upper:'#243b67',lower:'#087c6b',rolled:'#a54d14'};
  for(const [text,color] of [['Upper flank',colors.upper],['Lower flank',colors.lower],
      ['Shifted lower flank',colors.rolled]]){
    const item=el('span',text);
    item.style.setProperty('--chip',color);
    legend.append(item);
  }
  const intro=el('p','The model saw only surrounding tissue. Each profile averages the final layer’s sigmoid scores in one visible strip. These scores are uncalibrated. Shifting the lower profile wraps its values around the window. The same shift applies to every candidate in the field.');
  root.insertBefore(intro,notice);
  const moved=scored.filter(f=>summary.fields[f].delta.numerator!==0);
  const difference=el('p',moved.length+' of '+scored.length+' drawn fields changed hit rate against the mean shift. '+
    'The largest absolute change was in '+sensitive+' ('+delta(summary.fields[sensitive].delta.value)+'). '+
    'This field opens first unless a field is specified in the link.');
  root.insertBefore(difference,notice);
  root.insertBefore(tools,notice);
  root.append(totals,paired,selected,profiles,legend,slots,evidence,
    el('small','Fields without drawings ('+undrawn.join(', ')+') have no hit scores. A hit means at least one painted pixel in the hidden target. These reused drawings cannot establish anatomical continuity.'));

  function persist(){
    const url=new URL(location.href);
    url.searchParams.set('field',field.value);
    url.searchParams.set('offset',offset.value);
    url.searchParams.set('window',pick.value);
    url.hash=root.id;
    history.replaceState(history.state,'',url);
  }
  function fmt(v){
    return Number(v.toPrecision(5)).toString();
  }
  function chart(upper,lower,geo,site,k){
    const fig=el('figure'), ns='http://www.w3.org/2000/svg';
    const svg=document.createElementNS(ns,'svg');
    const caption=k?'Lower flank shifted by '+k+' px':'Aligned native columns';
    svg.setAttribute('viewBox','0 0 400 220');
    svg.setAttribute('role','img');
    svg.setAttribute('aria-label',caption+' · Mean response by native image column');
    svg.dataset.offset=String(k);
    function draw(tag,props,text){
      const node=document.createElementNS(ns,tag);
      for(const [key,value] of Object.entries(props))node.setAttribute(key,value);
      if(text!=null)node.textContent=text;
      svg.append(node);
    }
    // Both views use the same data limits. A constant probability uses the full probability axis.
    let lo=Math.min(...upper,...lower),hi=Math.max(...upper,...lower);
    if(lo===hi){lo=0;hi=1}
    const X=i=>82+300*i/(geo.length-1),Y=value=>167-132*(value-lo)/(hi-lo);
    const [left,right]=site.columns;
    draw('text',{x:82,y:17},'Mean response');
    for(const v of [lo,hi]){
      draw('line',{x1:X(0),x2:X(geo.length-1),y1:Y(v),y2:Y(v),stroke:'#cbd3e2'});
      draw('text',{x:75,y:Y(v)+4,'text-anchor':'end'},fmt(v));
    }
    for(const col of [left,site.origin[0],right]){
      const x=X(col-left);
      draw('line',{x1:x,x2:x,y1:Y(hi),y2:Y(lo),stroke:'#dce1eb'});
      draw('text',{x,y:186,'text-anchor':'middle'},col);
    }
    draw('text',{x:231,y:211,'text-anchor':'middle'},'Native column');
    function line(values,start,end,color,dashed=false){
      if(start===end)return;
      if(start+1===end){
        draw('circle',{cx:X(start),cy:Y(values[start]),r:3,fill:color});
        return;
      }
      const points=values.slice(start,end).map((v,i)=>X(i+start)+','+Y(v)).join(' ');
      draw('polyline',{points,stroke:color,fill:'none','stroke-width':2.4,'stroke-linejoin':'round',
        'stroke-dasharray':dashed?'6 3':'none'});
    }
    line(upper,0,geo.length,colors.upper);
    if(k){
      // Preserve the wrap seam. No interpolated connection crosses the image boundary.
      const x=X(k-.5);
      draw('line',{x1:x,x2:x,y1:Y(hi),y2:Y(lo),stroke:'#94654a','stroke-dasharray':'3 3'});
      line(lower,0,k,colors.rolled,true);
      line(lower,k,geo.length,colors.rolled,true);
    }else line(lower,0,geo.length,colors.lower,true);
    fig.append(el('strong',caption),svg,el('figcaption',k?
      'The vertical dashed line marks the wrap point.':'Both panels share the same response scale.'));
    return fig;
  }
  function table(label,columns){
    const node=el('table'), header=el('tr');
    node.setAttribute('aria-label',label);
    for(const text of columns){
      const th=el('th',text);
      th.scope='col';header.append(th);
    }
    node.append(header);
    return node;
  }
  function inspect(){
    const f=field.value,id=pick.value,p=predictions[f];
    const shift=p.shifts.find(r=>String(r.offset)===offset.value);
    const {geometry:g}=p, site=g.sites[id];
    const {upper,lower}=p.profiles[id],k=shift.offset;
    // Display the released lower probabilities in the operator's np.roll(+k) order.
    const displaced=lower.slice(-k).concat(lower.slice(0,-k));
    const sample=samples[f]?.[id];
    const target=sample?sample.marked+' of '+sample.pixels+' target pixels painted':'No drawing · Unscored';
    root.dataset.window=id;
    const describe=rank=>'#'+(rank.order.indexOf(id)+1)+(rank.selected.includes(id)?' selected':' outside');
    selected.replaceChildren(el('h3','Window '+id+' · '+target),
      el('p','Aligned '+describe(p.aligned)+' · Shifted '+describe(shift)+' · Original final '+describe(p.final)),
      el('small','Mean pointwise product · Aligned '+fmt(p.aligned.scores[id].strength)+
        ' · Shifted '+fmt(shift.scores[id].strength)));
    profiles.replaceChildren(chart(upper,lower,g,site,0),chart(upper,displaced,g,site,k));
    for(const button of slots.querySelectorAll('button')){
      const active=button.dataset.window===id;
      button.setAttribute('aria-pressed',String(active));
      button.style.backgroundColor=active?'var(--accent)':'';
      button.style.color=active?'white':'';
    }
    const bounds=details('Native sampling and profile values');
    const [x,y]=site.origin;
    bounds.append(el('p','Centre at column '+x+', row '+y+'. Native pitch '+fmt(g.pitch_nm)+' nm/px. '+
      'Upper rows '+site.upper.join(', ')+'. Lower rows '+site.lower.join(', ')+'. Hidden target rows '+site.rows.join(', ')+'.'));
    const query=new URL(route(parent.area,'findings',parent.id),location.origin);
    query.searchParams.set('field',f);
    query.searchParams.set('arm','final');
    query.searchParams.set('window',id);
    query.hash='selectionEvidence';
    bounds.append(link('Inspect this native crop in the original study →',query.pathname+query.search+query.hash));
    const scroll=el('div',null,'scroll');
    const values=table('Profile responses by column',['Column','Upper','Lower','Shifted lower']);
    for(let i=0;i<g.length;i++){
      const row=el('tr');
      row.append(el('td',site.columns[0]+i),el('td',fmt(upper[i])),
        el('td',fmt(lower[i])),el('td',fmt(displaced[i])));
      values.append(row);
    }
    scroll.append(values);bounds.append(scroll);
    evidence.replaceChildren(bounds);
  }
  function renderSlots(p,shift){
    const rows=table('Review slots in rank order',['Rank','Aligned','Shifted','Original final']);
    for(let i=0;i<p.geometry.slots;i++){
      const row=el('tr'), pos=el('th',i+1);
      pos.scope='row';row.append(pos);
      for(const rank of [p.aligned,shift,p.final]){
        const id=rank.selected[i],cell=el('td'), button=el('button',id);
        const sample=samples[p.field]?.[id];
        button.dataset.window=id;button.type='button';
        button.setAttribute('aria-controls',profiles.id);
        button.onclick=()=>{
          pick.value=id;
          inspect();persist();
          const label=selected.querySelector('h3');
          label.tabIndex=-1;
          label.focus({preventScroll:true});
          label.scrollIntoView({block:'nearest'});
        };
        const wrap=el('div',null,'shortcuts');
        wrap.append(button);
        cell.append(wrap,el('small',!sample?'Unscored':sample.hit?'Hit':'No mark',sample?.hit?'positive':''));
        row.append(cell);
      }
      rows.append(row);
    }
    slots.replaceChildren(el('h3','Selected review slots'),rows,
      el('small','Choose a window to compare its profiles. IDs give row and column. The original final ranking is a descriptive reference.'));
  }
  function render(){
    const f=field.value, p=predictions[f];
    const shift=p.shifts.find(r=>String(r.offset)===offset.value);
    const stats=summary.fields[f], row=evaluations[f];
    root.dataset.field=f;
    root.dataset.offset=offset.value;
    root.dataset.scored=String(!!row);
    notice.textContent='Region '+p.fold+' excluded · '+p.geometry.length+' columns · '+
      p.geometry.rows_per_flank+' visible rows per side · '+p.geometry.slots+' review slots';
    totals.replaceChildren();paired.replaceChildren();
    if(row){
      const match=row.shifts.find(r=>r.offset===shift.offset);
      const average=metric('Mean hits · all '+stats.offsets+' shifts',fmt(stats.shifted_hits.value));
      average.id='flankMean';
      average.title=stats.shifted_hits.numerator+' / '+stats.shifted_hits.denominator+' hits';
      totals.append(metric('Aligned hits',stats.aligned_hits),metric('Hits · +'+shift.offset+' px',match.hits),
        average,metric('Aligned vs mean',delta(stats.delta.value),tone(stats.delta.value)));
      const list=ids=>ids.length?ids.join(', '):'none';
      paired.append(el('strong','Alignment vs the selected shift'),
        el('p','Marked windows gained · '+list(match.gained)+'. Lost · '+list(match.lost)+
          '. Retained · '+match.retained_count+'.'),
        el('small','Across all shifts, '+stats.identical+' selected the same windows as alignment. '+
          'The field mean uses every nonzero shift once.'));
      if(row.aligned.cutoff_tie||match.cutoff_tie){
        paired.append(el('p','Selection cutoff tie · Possible aligned hits '+row.aligned.low+'–'+row.aligned.high+
          ' · Shifted hits '+match.low+'–'+match.high+'. Equal strengths are ordered by row, then column.'));
      }
    }else{
      paired.append(el('p','No drawing for '+f+'. Profiles and review slots are available. Hit counts, gains and losses are unscored.'));
    }
    renderSlots(p,shift);
    inspect();
  }
  function configure(preferredShift,preferredWindow){
    const p=predictions[field.value];
    options(offset,p.shifts.map(s=>[s.offset,'+'+s.offset+' px · '+fmt(s.offset*p.geometry.pitch_nm)+' nm']),preferredShift);
    options(pick,p.aligned.order.map((id,i)=>[id,'#'+(i+1)+' · '+id]),preferredWindow);
    render();
  }
  field.onchange=()=>{configure(offset.value,null);persist()};
  offset.onchange=()=>{render();persist()};
  pick.onchange=()=>{inspect();persist()};
  configure(initial.get('offset'),initial.get('window'));
  return root;
};
