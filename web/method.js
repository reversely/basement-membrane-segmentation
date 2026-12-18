'use strict';

const $=id=>document.getElementById(id);
const repo='https://github.com/reversely/basement-membrane-segmentation/blob/main/';

function readerFor(data){
  const md=window.markdownit({html:false,linkify:false,typographer:false});
  const origin=new URL(data.source,repo);
  const local=new Map(Object.entries(data.pages).map(([path,file])=>[new URL(file,repo).href,path]));
  const link=md.renderer.rules.link_open;
  md.renderer.rules.link_open=(tokens,i,options,env,self)=>{
    const token=tokens[i], href=token.attrGet('href');
    if(href&&!href.startsWith('#')){
      const target=new URL(href,origin), hash=target.hash;
      target.hash='';
      if(local.has(target.href)) token.attrSet('href',local.get(target.href)+hash);
      else if(target.hostname==='127.0.0.1' && target.pathname==='/challenge')
        token.attrSet('href',target.pathname+hash);
      else token.attrSet('href',target.href+hash);
    }
    return link?link(tokens,i,options,env,self):self.renderToken(tokens,i,options);
  };
  md.inline.ruler.before('escape','equation',(state,silent)=>{
    const start=state.pos;
    if(state.src[start]!=='$')return false;
    const delimiter=state.src[start+1]==='$'?'$$':'$';
    const a=start+delimiter.length, b=state.src.indexOf(delimiter,a);
    if(b<=a||b>=state.posMax)return false;
    if(!silent){
      const token=state.push('equation','math',0);
      token.content=state.src.slice(a,b).trim();
      token.markup=delimiter;
    }
    state.pos=b+delimiter.length;
    return true;
  });
  md.renderer.rules.equation=(tokens,i)=>{
    const t=tokens[i], displayMode=t.markup==='$$';
    const math=window.katex.renderToString(t.content,{displayMode,output:'mathml',trust:false,throwOnError:true});
    return displayMode?'<span class="equation" tabindex="0">'+math+'</span>':math;
  };
  return md;
}

async function diagrams(){
  const charts=$('brief').querySelectorAll('pre code.language-mermaid');
  if(!charts.length)return;
  await new Promise((resolve,reject)=>{
    const script=document.createElement('script');
    script.onload=resolve;
    script.onerror=()=>reject(new Error('Cannot load the diagram renderer.'));
    script.src='/mermaid.min.js';
    document.head.append(script);
  });
  window.mermaid.initialize({startOnLoad:false,securityLevel:'strict',theme:'base',
    themeVariables:{fontFamily:'Instrument Sans, sans-serif',primaryColor:'#eeedf8',primaryBorderColor:'#8a82c4',
      primaryTextColor:'#152036',lineColor:'#536075',edgeLabelBackground:'#ffffff'},
    flowchart:{htmlLabels:false,curve:'basis',useMaxWidth:true}});
  for(const [i,node] of Array.from(charts).entries()){
    const {svg}=await window.mermaid.render('flow'+i,node.textContent);
    const figure=document.createElement('div');
    figure.className='diagram';
    figure.tabIndex=0;
    figure.innerHTML=svg;
    const controls=document.createElement('div');
    controls.className='diagram-controls';
    const expand=document.createElement('button');
    expand.textContent='Expand diagram';
    expand.onclick=()=>figure.requestFullscreen();
    if(document.fullscreenEnabled)controls.append(expand);
    controls.append('Scroll to follow each branch.');
    node.parentNode.replaceWith(controls,figure);
  }
}

function revealSection(){
  if(location.hash){
    const selected=document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if(selected)selected.scrollIntoView();
  }
}

function reviewedSources(reviews){
  const section=document.createElement('section');
  section.className='reviewedSources';
  const heading=document.createElement('h2');
  heading.textContent='Evidence behind the next comparison';
  section.append(heading);
  for(const review of reviews){
    const note=document.createElement('p');
    const source=document.createElement('a');
    source.href=repo+review.source;
    source.textContent='Signed review';
    note.append('Valency · '+review.screened+' screened · '+review.papers.length+' cited · ',source);
    const finding=document.createElement('p'),limits=document.createElement('p');
    finding.textContent=review.finding;
    limits.textContent=review.limitation;
    const list=document.createElement('ol');
    for(const paper of review.papers){
      const item=document.createElement('li'),link=document.createElement('a');
      link.href=paper.url;
      link.textContent=paper.title;
      link.dataset.paper=paper.id;
      item.append(link,document.createElement('br'),paper.reason);
      list.append(item);
    }
    section.append(note,finding,limits,list);
  }
  return section;
}

async function load(){
  const active=$('documents').querySelector('a[href="'+location.pathname+'"]');
  if(active)active.setAttribute('aria-current','page');
  const response=await fetch('/api'+location.pathname,{cache:'no-store'});
  if(!response.ok)throw Error('Could not open the research document.');
  const data=await response.json();
  const article=$('brief');
  $('source').href=repo+data.source;
  article.innerHTML=readerFor(data).render(data.markdown);
  if(data.reviews?.length)article.append(reviewedSources(data.reviews));
  if(data.figures){
    const figure=document.createElement('section');
    figure.className='studyFigures';
    figure.innerHTML=readerFor({...data.figures,pages:data.pages}).render(data.figures.markdown);
    const source=document.createElement('a');
    source.href=repo+data.figures.source;
    source.textContent='Figure source';
    figure.append(source);
    article.append(figure);
  }
  const title=active?.textContent||article.querySelector('h1')?.textContent||'Research map';
  document.title=title+' · INTERPLANE';
  if(!active){
    const label=document.createElement('a');
    label.href=location.pathname;
    label.setAttribute('aria-current','page');
    label.textContent=location.pathname.startsWith('/method/studies/')?'Study protocol':'Research map';
    $('documents').append(label);
  }
  for(const table of article.querySelectorAll('table')){
    const wrapper=document.createElement('div');
    wrapper.className='tableBox';
    wrapper.tabIndex=0;
    table.replaceWith(wrapper);
    wrapper.append(table);
  }
  for(const heading of article.querySelectorAll('h2,h3')){
    const title=heading.textContent;
    heading.id=title.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu,'').trim().replace(/\s+/g,'-');
    if(heading.matches('h2')||/^\d+\. /.test(title)){
      const a=document.createElement('a');
      a.href='#'+heading.id;
      a.textContent=title;
      $('sections').append(a);
    }
  }
  await diagrams();
  $('connection').textContent='Repository copy';
  await document.fonts.ready;
  revealSection();
  window.addEventListener('hashchange',revealSection);
}
load().catch(error=>{
  $('alert').hidden=false;
  $('alert').textContent=error.message;
  $('connection').textContent='Document incomplete';
});
