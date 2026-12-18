'use strict';
const $=id=>document.getElementById(id);

function link(label,href){
  const a=document.createElement('a');
  a.textContent=label;
  a.href=href;
  return a;
}

function renderBrief(data){
  const reader=window.markdownit({html:false,linkify:false,typographer:false});
  reader.renderer.rules.image=(tokens,i)=>{
    if(tokens[i].attrGet('src')!==data.source.figure.remote)throw Error('Unexpected figure reference.');
    const img=document.createElement('img');
    img.alt=tokens[i].content;
    img.src='/figure.jpg';
    return img.outerHTML;
  };
  const brief=$('brief');
  brief.innerHTML=reader.render(data.markdown);
  const heading=brief.querySelector('h1');
  document.title=heading.textContent+' · Challenge · INTERPLANE';
  for(const h of brief.querySelectorAll('h2')){
    h.id=h.textContent.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');
    $('sections').append(link(h.textContent,'#'+h.id));
  }
  for(const table of brief.querySelectorAll('table')){
    const box=document.createElement('div');
    box.className='tableBox';
    box.tabIndex=0;
    table.replaceWith(box);
    box.append(table);
  }
  const image=brief.querySelector('img');
  if(image){
    const parent=image.closest('p'), caption=parent.nextElementSibling;
    const figure=document.createElement('figure'), description=document.createElement('figcaption');
    parent.replaceWith(figure);
    description.append(...caption.childNodes);
    caption.remove();
    figure.append(image,description);
  }
  $('sections').append(link('Study inputs','#study'));
  $('connection').textContent='Verified local copy';
}

function showStudy(study){
  const fields=study.fields;
  const marked=fields.filter(x=>x.marked);
  const groups=new Set(marked.map(x=>x.region));
  const [height,width]=study.shape;
  $('scope').textContent='The organizer table describes example acquisitions. Our audited TEM subset has '+
    fields.length+' fields of '+width.toLocaleString()+' × '+height.toLocaleString()+' pixels. '+
    marked.length+' have drawings in '+groups.size+' exclusion groups. Measurements use the two NeXus axes for each field.';
  const sizes=new Map();
  for(const row of fields){
    const size=row.pitch_x===row.pitch_y?row.pitch_x.toFixed(3):row.pitch_x.toFixed(3)+' × '+row.pitch_y.toFixed(3);
    if(!sizes.has(size))sizes.set(size,[]);
    sizes.get(size).push(row);
  }
  for(const [pitch,items] of [...sizes].sort((a,b)=>parseFloat(a[0])-parseFloat(b[0]))){
    const row=document.createElement('div'), label=document.createElement('strong');
    label.textContent=pitch+' nm/px';
    row.append(label);
    for(const item of items){
      const tag=item.marked?link(item.field,'/?'+new URLSearchParams({field:item.field})+'#images-heading'):
          document.createElement('span');
      tag.textContent=item.field;
      tag.title=item.marked?'Compare masks · '+item.region+' excluded':'Repeat view without a drawing';
      row.append(tag);
    }
    $('calibrations').append(row);
  }
  $('study').hidden=false;
}

async function openChallenge(){
  const response=await fetch('/api/challenge',{cache:'no-store'});
  const data=await response.json();
  if(data.source){
    $('sourceLinks').append(link('Open original brief ↗',data.source.page),link('Project files ↗',data.source.files));
  }
  if(!response.ok)throw Error(data.error||'The challenge brief is unavailable.');
  renderBrief(data);
  showStudy(data.study);
  if(location.hash){
    const image=$('brief').querySelector('img');
    if(image)await image.decode();
    $(location.hash.slice(1))?.scrollIntoView();
  }
}
openChallenge().catch(e=>{
  $('connection').textContent='Brief unavailable';
  $('alert').textContent=e.message;
  $('alert').hidden=false;
});
