const $=id=>document.getElementById(id)
const cache=new Map()
let schema, edits={}, generation=0, station=142, editing=false, draft, section, recorded, inference
const initial={bend:[491,377],gap:[516,441],adjacent:[481,326],contrast:[449,311]}
export const currentView=()=>$('sampleView').value==='tem'?$('tem').value:$('face').value
export const location=()=>({view:currentView(),x:+$('x').value,y:+$('y').value})
export const trackPoint=()=>station
export const cutParams=()=>({angle:+$('angle').value,step_nm:+$('step').value,omit:$('omit').value})
export function tab(name){
 for(const id of ['measure','infer','cut','record']){
  $(id+'Tab').classList.toggle('on',name===id)
  $(id+'Panel').hidden=name!==id
 }
 if(name==='measure')drawProfile()
 if(name==='infer')render()
}
function pixels(name){
 if(!cache.has(name)){
  const img=new Image()
  img.src='/api/image/'+name
  cache.set(name,img.decode().then(()=>{
   const c=document.createElement('canvas')
   c.width=img.width;c.height=img.height
   const ctx=c.getContext('2d',{willReadFrequently:true})
   ctx.drawImage(img,0,0)
   if(name.includes('-')){
    const a=ctx.getImageData(0,0,c.width,c.height)
    const color=name.endsWith('mask')?[255,173,46]:[34,229,195]
    for(let i=0;i<a.data.length;i+=4){
     a.data[i+3]=a.data[i] ? 157 : 0
     a.data.set(color,i)
    }
    ctx.putImageData(a,0,0)
   }
   return c
  }))
 }
 return cache.get(name)
}
function points(view){
 return schema.traces[Number(view)-25].map((p,i)=>edits[view+'/'+i]||p)
}
function line(ctx,points,color,width){
 ctx.beginPath()
 let pen=false
 for(const xy of points){
  if(!xy){pen=false;continue}
  if(pen)ctx.lineTo(...xy)
  else ctx.moveTo(...xy)
  pen=true
 }
 ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke()
}
function dot(ctx,x,y,r,color){
 ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2)
 ctx.fillStyle=color;ctx.fill();ctx.strokeStyle='#182439';ctx.lineWidth=3;ctx.stroke()
}
export async function render(){
 const seq=++generation
 const tem=$('tem').value,face=$('face').value
 const [raw,pred,mark,serial]=await Promise.all([tem,tem+'-prediction',tem+'-mask',face].map(pixels))
 if(seq!==generation)return
 const a=$('temImage').getContext('2d'),b=$('serialImage').getContext('2d')
 a.drawImage(raw,0,0)
 if($('mask').checked)a.drawImage(pred,0,0)
 if($('drawing').checked)a.drawImage(mark,0,0)
 b.drawImage(serial,0,0)
 const pts=points(face)
 if($('trace').checked||editing){
  line(b,pts,'#13203dcc',9);line(b,pts,'#58f8ce',5)
  dot(b,...pts[station],10,'#ffc454')
 }
 if(section){
  line(b,section.control,'#ffd071',11)
  line(b,section.path,'#a691ff',6)
 }
 if(draft)dot(b,draft.x,draft.y,10,'#f58bac')
 const {view,x,y}=location()
 const ctx=view===tem?a:b
 if(!$('inferPanel').hidden){
  const size=+$('size').value,left=x-Math.floor(size/2),top=y-Math.floor(size/2)
  $('inputView').textContent=schema.views[view].field+' · ('+x+', '+y+')'
  const show=inference&&inference.view===view&&inference.width_px===size&&inference.crop_xy[0]===left&&inference.crop_xy[1]===top
  if(show){
   ctx.fillStyle='#bb84ffdf'
   inference.mask_runs.forEach((row,j)=>{
    for(let i=0;i<row.length;i+=2)ctx.fillRect(left+row[i],top+j,row[i+1]-row[i],1)
   })
  }
  ctx.strokeStyle='#f9cd5b';ctx.lineWidth=4;ctx.strokeRect(left,top,size,size)
  $('inference').textContent=show?inference.summary+'. Violet shows fresh inference. '+(inference.edge_reflection?'Context reflects at the crop boundary.':'Full native context available.'):'Click an image to centre the square. Run the fitted W model on raw pixels. Serial faces use exploratory transfer.'
 }else if(!$('measurePanel').hidden){
  line(ctx,[[x-50,y],[x+50,y]],'#0f192d',8)
  line(ctx,[[x-50,y],[x+50,y]],'#fff',4)
  dot(ctx,x,y,7,'#ffb650')
 }
 $('temScale').textContent=schema.views[tem].pitch.toFixed(2)+' nm/px'
 $('serialScale').textContent=editing?'Click a new position · station '+station:'7 nm/px · station '+station
 $('prev').disabled=face==='25';$('next').disabled=face==='31'
 drawProfile()
}
async function drawProfile(){
 const canvas=$('plot')
 if(!canvas.clientWidth)return
 const {view,x,y}=location()
 const raw=await pixels(view)
 const w=canvas.clientWidth,h=canvas.clientHeight
 if(!w)return
 canvas.width=w*2;canvas.height=h*2
 const ctx=canvas.getContext('2d')
 ctx.scale(2,2)
 if(x<50||x>raw.width-51||y<0||y>=raw.height||!Number.isInteger(x)||!Number.isInteger(y)){
  $('plotNote').textContent='Select a profile fully inside the crop.';return
 }
 const gray=raw.getContext('2d').getImageData(x-50,y,101,1).data
 const pitch=schema.views[view].pitch
 const values=recorded?.values||Array.from({length:101},(_,i)=>gray[i*4])
 const X=i=>33+(w-60)*i/100,Y=v=>h-26-v/255*(h-37)
 ctx.font='11px Instrument, sans-serif';ctx.fillStyle='#596981';ctx.textAlign='right'
 for(const v of [0,128,255]){
  line(ctx,[[X(0),Y(v)],[X(100),Y(v)]],'#dfe4ed',1)
  ctx.fillText(v,25,Y(v)+4)
 }
 ctx.textAlign='center'
 for(const i of [0,25,50,75,100])ctx.fillText(Math.round((i-50)*pitch)+' nm',X(i),h-6)
 for(const i of recorded?.edges||[])line(ctx,[[X(i),9],[X(i),Y(0)]],'#d48322',2)
 line(ctx,values.map((v,i)=>[X(i),Y(v)]),'#5243aa',2)
 $('plotNote').textContent=(recorded?recorded.summary+' · ':'Preview · ')+schema.views[view].field+' · native grayscale · click the image to move the line'
}
function selectPoint(view,xy){
 const [,,w,h]=schema.views[view].crop
 $('x').max=w-51;$('y').max=h-1
 $('x').value=Math.max(50,Math.min(w-51,Math.round(xy[0])))
 $('y').value=Math.max(0,Math.min(h-1,Math.round(xy[1])))
 recorded=null
}
function coord(canvas,event){
 const {left,top,width,height}=canvas.getBoundingClientRect()
 const scale=Math.min(width/canvas.width,height/canvas.height)
 const x=Math.round((event.clientX-left-width/2)/scale+canvas.width/2)
 const y=Math.round((event.clientY-top-height/2)/scale+canvas.height/2)
 return x>=0&&x<canvas.width&&y>=0&&y<canvas.height?[x,y]:null
}
export function setEdits(value){edits=value;render()}
export function reset(value){
 endEdit()
 edits=value;section=null;recorded=null;station=142;inference=null
 $('tem').value='bend';$('face').value='28';$('sampleView').value='tem'
 $('mask').checked=true;$('drawing').checked=false;$('trace').checked=true
 $('cutResult').textContent='Cut through 0028 using an assumed depth increment. Omit a face to test contour support.'
 $('angle').value=10;$('step').value=70;$('omit').value='none'
 selectPoint('bend',initial.bend);tab('measure');render()
}
export function endEdit(){
 editing=false;draft=null;$('edit').textContent='Edit';$('edit').classList.remove('on')
}
export function snapshot(){
 return {tem:$('tem').value,face:$('face').value,station,section,recorded,inference,size:$('size').value,point:location(),cutText:$('cutResult').textContent,
  mask:$('mask').checked,drawing:$('drawing').checked,trace:$('trace').checked,cut:cutParams(),
  panel:['measure','infer','cut','record'].find(n=>!$(n+'Panel').hidden)}
}
export function restore(v){
 endEdit();station=v.station;section=v.section
 inference=v.inference;$('size').value=v.size
 $('tem').value=v.tem;$('face').value=v.face
 for(const k of ['mask','drawing','trace'])$(k).checked=v[k]
 $('sampleView').value=v.point.view===v.tem?'tem':'serial'
 selectPoint(v.point.view,[v.point.x,v.point.y]);recorded=v.recorded
 $('angle').value=v.cut.angle;$('step').value=v.cut.step_nm;$('omit').value=v.cut.omit
 $('cutResult').textContent=v.cutText
 tab(v.panel);render()
}
export function show(e,history){
 endEdit()
 section=null
 const r=e.result||{}, a=e.args||{}, v=r.view||e.view
 edits={}
 for(const row of history){
  if(row.seq>e.seq)break
  if(row.kind==='operation'&&row.op==='revise')edits[row.result.key]=row.result.point
 }
 if(v){
  $('temCard').hidden=false;$('serialCard').hidden=false
  document.querySelector('.views').classList.remove('expanded')
  const tem=v in initial
  $(tem?'tem':'face').value=v
  $('sampleView').value=tem?'tem':'serial'
  if(a.station!==undefined)station=a.station
  selectPoint(v,tem?initial[v]:points(v)[station])
  if(tem){$('mask').checked=e.op!=='inspect';$('drawing').checked=e.op==='overlap'}
  else $('trace').checked=e.op!=='inspect'
 }
 if(e.op==='infer'&&r.mask_runs){
  selectPoint(v,[a.x,a.y]);$('size').value=a.size;inference=r
  if(v in initial)$('mask').checked=false
  else $('trace').checked=false
  tab('infer')
 }else if(e.op==='profile'&&r.values){
  selectPoint(v,[a.x,a.y]);recorded=r;tab('measure')
 }else if(e.op==='section'&&r.path){
  section=r
  $('angle').value=a.angle;$('step').value=a.step_nm;$('omit').value=a.omit
  $('cutResult').textContent=r.summary+'. Violet shows the projected cut over the gold control on 0028. The depth increment is assumed.'
  tab('cut')
 }else tab('record')
 render()
}
export function init(contract,act,manual,revise){
 schema=contract
 for(const [k,v] of Object.entries(schema.views)){
  if(k in initial)$('tem').add(new Option(v.field+' · '+k,k))
  else for(const id of ['face','omit'])$(id).add(new Option(v.field,k))
 }
 $('tem').value='bend';$('face').value='28'
 for(const n of ['measure','infer','cut','record'])$(n+'Tab').onclick=()=>{tab(n);render()}
 $('size').oninput=()=>{manual();render()}
 $('infer').onclick=()=>act('infer',{...location(),size:+$('size').value})
 for(const k of ['mask','drawing','trace','x','y'])$(k).oninput=()=>{manual();recorded=null;render()}
 $('tem').onchange=()=>{manual();$('sampleView').value='tem';selectPoint(currentView(),initial[currentView()]);tab('measure');render()}
 $('face').onchange=()=>{
  manual();endEdit();section=null;$('sampleView').value='serial'
  selectPoint(currentView(),points(currentView())[station]);tab('measure');render()
 }
 $('prev').onclick=()=>{$('face').selectedIndex--;$('face').onchange()}
 $('next').onclick=()=>{$('face').selectedIndex++;$('face').onchange()}
 $('sampleView').onchange=()=>$($('sampleView').value==='tem'?'tem':'face').onchange()
 $('temImage').onclick=event=>{
  const xy=coord($('temImage'),event)
  if(!xy)return
  manual();$('sampleView').value='tem';selectPoint(currentView(),xy);if($('inferPanel').hidden)tab('measure');render()
 }
 $('serialImage').onclick=event=>{
  const xy=coord($('serialImage'),event)
  if(!xy)return
  manual()
  const view=$('face').value
  if(editing){
   draft={view,station,x:xy[0],y:xy[1]}
   render();revise(draft);return
  }
  const dist=points(view).map(([x,y])=>Math.hypot(x-xy[0],y-xy[1]))
  station=dist.indexOf(Math.min(...dist))
  $('sampleView').value='serial';selectPoint(view,xy);if($('inferPanel').hidden)tab('measure');render()
 }
 $('edit').onclick=()=>{
  manual()
  if(editing)endEdit()
  else{editing=true;$('edit').textContent='Cancel edit';$('edit').classList.add('on')}
  render()
 }
 for(const name of ['tem','serial'])$(name+'Zoom').onclick=()=>{
  const other=$(name==='tem'?'serialCard':'temCard')
  other.hidden=!other.hidden
  document.querySelector('.views').classList.toggle('expanded',other.hidden)
 }
 $('inspect').onclick=()=>act('inspect',{view:currentView()})
 $('sample').onclick=()=>act('profile',location())
 $('compare').onclick=()=>act('overlap',{view:$('tem').value})
 $('track').onclick=()=>act('track',{station})
 $('cut').onclick=()=>act('section',cutParams())
 new ResizeObserver(drawProfile).observe($('plot'))
 tab('measure');render()
}
