const $=id=>document.getElementById(id)
const form=$('exposure'), fields=form.elements
let event=null
export function toggle(on,volume=false){
 $('simulation').hidden=!on
 $('volume').hidden=!volume
 $('observations').hidden=on||volume
 const mode=volume?'reconstruction':on?'simulation':'sources'
 for(const [k,id] of Object.entries({reconstruction:'openVolume',simulation:'switchTem',sources:'openSources'})){
  $(id).setAttribute('aria-pressed',String(mode===k))
 }
 const url=new URL(location.href)
 if(volume||on)url.searchParams.set('workspace',mode)
 else url.searchParams.delete('workspace')
 history.replaceState({},'',url)
 document.querySelector('.eyebrow').textContent=volume?'NOMAD / Reconstruction inspection':on?'TEM simulation / Exploratory review':'Human lung / Exploratory review'
}
export function reset(e){
 event=e||null
 $('simOutput').hidden=!event
 $('simStudy').hidden=!!event
 if(event)render(event)
 toggle(!!event)
}
export function snapshot(){
 return {event,open:!$('simulation').hidden,volume:!$('volume').hidden,inputs:settings()}
}
export function restore(s){
 reset(s.event)
 toggle(s.open,s.volume)
 fill(s.inputs)
}
function settings(){
 return Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,fields[k].type==='number'?+v:v]))
}
function fill(args){
 for(const [k,v] of Object.entries(args))fields[k].value=v
 hint()
}
function hint(){
 const name=fields.specimen.value,nomad=name==='NOMAD'
 $('aperture').hidden=name!=='perforated'
 $('phase').hidden=nomad
 if(nomad)fields.phase_pct.value=0
 if(name!=='perforated')fields.diameter_nm.value=80
 $('simHint').textContent='70 nm slab · '+(nomad?'Compare 50 and 70 nm spacings on registered S25–S31. No paired TEM.':
 'Compare a direct exposure with seven interpolated planes. Phase shifts the feature by a fraction of one spacing.')
}
export function init(schema,command,api,notice,details){
 for(const [k,v] of Object.entries(schema.tools.simulate_tem.input_schema.properties)){
  if(v.enum)for(const name of v.enum)fields[k].add(new Option(name[0].toUpperCase()+name.slice(1),name))
 }
 fields.specimen.onchange=hint
 hint()
 $('switchTem').onclick=()=>toggle(true)
 $('openSources').onclick=()=>toggle(false)
 $('simRecord').onclick=()=>{details(event?.seq);toggle(false)}
 $('simEvidence').onclick=()=>{
  $('simStudy').hidden=false
  $('simStudy').scrollIntoView({block:'nearest'})
 }
 form.onsubmit=async e=>{
  e.preventDefault()
  const args=settings()
  $('simulate').disabled=true
  try{
   await command('operation',{op:'simulate_tem',args,reason:args.specimen==='NOMAD'?
    'Compare two spacing assumptions on the same tissue.':'Measure the effect of sparse acquisition on a simulated TEM exposure.'},true)
  }catch(err){notice(err.message)}finally{$('simulate').disabled=false}
 }
 for(const [id,text] of Object.entries({bench:'Simulated exposures',sparse:'Geometry',dense:'Dense volume',planes:'Withheld faces'})){
  const a=document.createElement('a')
  a.href='/api/validation/'+id;a.target='_blank';a.rel='noopener';a.textContent=text
  $('simLinks').append(a)
 }
 api('validation/aperture').then(report=>{
  for(const r of report.rows){
   const row=$('simHoles').insertRow(),q=r.reconstructed_quantiles
   for(const v of [r.diameter_nm+' / '+r.step_nm+' nm',pct(r.direct),pct(q[0])+'–'+pct(q[4]),r.indistinguishable_from_intact])
    row.insertCell().textContent=v
  }
 }).catch(e=>notice(e.message))
 api('validation/tilt').then(report=>{
  for(const [key,label] of Object.entries({A:'Central section',B:'Linear projection',C:'Attenuation',D:'Blur + detector',E_mean:'Helical beam',E_noise:'Helical + shot noise',nearest:'Nearest measured view',linear:'Interpolated measured views'})){
   const row=$('simScores').insertRow()
   row.insertCell().textContent=label
   for(const axis of ['BBa','BBb'])row.insertCell().textContent=report.axes[axis].mean_r[key].toFixed(3)
  }
 }).catch(e=>notice(e.message))
}
function graph(profiles,pitch){
 const c=$('simGraph'),ctx=c.getContext('2d')
 const w=Math.max(c.clientWidth,260)
 c.width=w*2;c.height=288
 ctx.scale(2,2);ctx.font='12px Instrument, sans-serif'
 const x=i=>42+i*(w-90)/100, y=v=>118-v*100
 ctx.fillStyle='#58657b'
 for(const v of [0,.5,1]){
  ctx.fillText(v*100+'%',3,y(v)+4)
  ctx.fillStyle='#dbe1ec';ctx.fillRect(42,y(v),w-90,1);ctx.fillStyle='#58657b'
 }
 ctx.textAlign='center'
 for(const i of [0,50,100])ctx.fillText((i-50)*pitch+' nm',x(i),137)
 profiles.forEach((line,i)=>{
  ctx.strokeStyle=i?'#6944b7':'#00776a';ctx.lineWidth=2;ctx.setLineDash(i?[5,3]:[]);ctx.beginPath()
  line.forEach((v,j)=>ctx.lineTo(x(j),y(v)));ctx.stroke()
 })
}
new ResizeObserver(()=>{if(event&&$('simGraph').clientWidth)graph(event.result.profiles,event.result.pitch_nm)}).observe($('simGraph'))
const pct=n=>(100*n).toFixed(2)+'%'
export function render(e){
 event=e;toggle(true);fill(e.args)
 const r=e.result
 $('simOutput').hidden=false
 $('simStudy').hidden=true
 $('simSummary').textContent='#'+e.seq+' · '+r.summary
 $('simCalibration').textContent=e.args.beam+' · '+r.pitch_nm+' nm/px'
 for(const id of ['reference','candidate'])$(id).textContent=r[id]
 $('simCentre').textContent='Centre · '+r.centre.map(pct).join(' / ')
 $('simLimit').textContent=r.interpretation+' Gaussian blur σ = 2 nm. '+(r.seeds?'Independent draws at 2,000 incident electrons per pixel.':'Expected intensity without shot noise.')
 const [a,b]=r.rasters.map(v=>Uint8Array.from(atob(v),ch=>ch.charCodeAt(0)))
 const d=a.map((v,i)=>Math.abs(v-b[i]))
 const floor=Math.min(...a,...b),ceiling=Math.max(...a,...b),high=Math.max(...d)
 $('simWindow').textContent='Shared window · '+pct(floor/255)+' to '+pct(ceiling/255)
 $('simDelta').textContent='Mean |Δ| '+pct(r.mae)+' · Color range 0–'+pct(high/255)
 document.querySelectorAll('#triptych canvas').forEach((c,k)=>{
  const ctx=c.getContext('2d'),img=ctx.createImageData(101,101)
  const raw=[a,b,d][k]
  raw.forEach((v,i)=>{
   const u=k===2?v/(high||1):(v-floor)/(ceiling-floor||1)
   img.data.set(k===2?[18+237*Math.min(1,u*2),29+194*u,52+58*u,255]:[255*u,255*u,255*u,255],4*i)
  })
  ctx.putImageData(img,0,0)
 })
 graph(r.profiles,r.pitch_nm)
}
