// Registered S25–S31 inspection in S28 coordinates. All seven crops are in sample.
const $=id=>document.getElementById(id)
const side=161, radius=80, nm=7, cx=527, cy=722
let planes,shifts,schema,edits={},loading,x=80,y=80,az=-.62,el=.46,grab
const step=()=>+$('volumeStep').value
const level=()=>+$('volumeZ').value/step()
const clamp=(v,a=0,b=160)=>Math.max(a,Math.min(b,v))
function point(i,j){
 const [px,py]=edits[(25+i)+'/'+j]||schema.traces[i][j]
 const [dy,dx]=shifts[i]
 return [px+dx-cx+radius,py+dy-cy+radius]
}
async function load(api){
 const report=await api('validation/bench')
 shifts=report.nomad_shifts_yx_px
 planes=await Promise.all(shifts.map(async([dy,dx],i)=>{
  const img=new Image();img.src='/api/image/'+(25+i);await img.decode()
  const c=document.createElement('canvas');c.width=c.height=side
  const ctx=c.getContext('2d')
  ctx.drawImage(img,cx-radius-dx,cy-radius-dy,side,side,0,0,side,side)
  return {c,pixels:ctx.getImageData(0,0,side,side).data}
 }))
 $('volumeNote').textContent='S25–S31 · Registered on S28 · 7 nm/px · Assumed spacing · Linear intensity interpolation. The green surface joins drawing-guided traces. All seven faces contribute. Click any slice to navigate.'
 draw()
}
function stack(){
 const c=$('stack3d'),g=c.getContext('2d'),k=level()
 const scale=Math.min(.465*c.width/Math.SQRT2,.445*c.height/(Math.SQRT2*Math.sin(el)+3*step()/nm/radius*Math.cos(el)))/radius
 const a=Math.cos(az)*scale,b=Math.sin(az)*scale,h=Math.sin(el),v=Math.cos(el)*scale*step()/nm
 function project(i,u,w){
  return [c.width/2+a*(u-radius)-b*(w-radius),c.height/2+h*(b*(u-radius)+a*(w-radius))+(i-3)*v]
 }
 g.fillStyle='#111e30';g.fillRect(0,0,c.width,c.height)
 function edge(i,color,width){
  g.beginPath()
  for(const [u,w] of [[0,0],[160,0],[160,160],[0,160],[0,0]])g.lineTo(...project(i,u,w))
  g.strokeStyle=color;g.lineWidth=width;g.stroke()
 }
 for(let i=6;i>=0;i--){
  const origin=project(i,0,0)
  g.save();g.setTransform(a,b*h,-b,a*h,...origin)
  g.globalAlpha=+$('planeAlpha').value/100
  g.drawImage(planes[i].c,0,0,160,160);g.restore()
  edge(i,'#b5c8dc80',1.3)
  if($('volumeTrace').checked&&i<6){
   for(let j=1;j<schema.traces[i].length;j++){
    const points=[point(i,j-1),point(i,j),point(i+1,j),point(i+1,j-1)]
    if(points.flat().some(p=>p<0||p>160))continue
    g.beginPath()
    points.forEach((p,m)=>g.lineTo(...project(i+(m>1?1:0),...p)))
    g.closePath();g.fillStyle='rgba(31,218,180,.56)';g.fill()
    g.strokeStyle='#95f7df';g.lineWidth=1;g.stroke()
   }
  }
 }
 edge(k,'#ffc46d',3)
 g.fillStyle='#ffc46d';g.beginPath();g.arc(...project(k,x,y),7,0,Math.PI*2);g.fill()
 g.font='600 21px Instrument, sans-serif';g.fillStyle='#d1dce8'
 g.fillText('S25',20,31);g.fillText('S31',20,c.height-25)
 $('stackSize').textContent=6*step()+' nm deep'
}
function intensity(u,w,k){
 const i=Math.floor(k),t=k-i,idx=4*(side*w+u)
 return planes[i].pixels[idx]*(1-t)+planes[Math.min(6,i+1)].pixels[idx]*t
}
function slice(id,height,read,u,v){
 const c=$(id),ctx=c.getContext('2d')
 c.height=height
 const img=ctx.createImageData(322,height)
 for(let j=0;j<height;j++)for(let i=0;i<322;i++){
  const value=read(i>>1,j/(height-1)),p=(j*322+i)*4
  img.data[p]=img.data[p+1]=img.data[p+2]=value;img.data[p+3]=255
 }
 ctx.putImageData(img,0,0)
 ctx.strokeStyle='#ffbf5c';ctx.lineWidth=1.2;ctx.beginPath()
 ctx.moveTo(2*u+1,0);ctx.lineTo(2*u+1,height);ctx.moveTo(0,v*height);ctx.lineTo(322,v*height);ctx.stroke()
 if(id!=='volumeXY'){
  ctx.fillStyle='#78f4df'
  for(let i=0;i<=6;i++)ctx.fillRect(0,clamp(i*height/6,0,height-2),10,2)
 }else{
  ctx.fillStyle='white';ctx.fillRect(12,308,200/7,3);ctx.font='11px sans-serif';ctx.fillText('100 nm',12,303)
 }
}
function draw(){
 if(!planes||$('volume').hidden)return
 stack()
 const k=level(),height=Math.round(6*step()*2/nm)
 slice('volumeXY',322,(u,t)=>intensity(u,Math.round(t*160),k),x,(y+.5)/161)
 slice('volumeXZ',height,(u,t)=>intensity(u,y,t*6),x,k/6)
 slice('volumeYZ',height,(w,t)=>intensity(x,w,t*6),y,k/6)
 $('atY').textContent='Y = '+(y+cy-radius)+' px'
 $('atX').textContent='X = '+(x+cx-radius)+' px'
 $('sliceKind').textContent=Number.isInteger(k)?'Observed · S'+(25+k):'Interpolated · S'+(25+Math.floor(k))+'–S'+(25+Math.ceil(k))
 $('sliceDepth').textContent=$('volumeZ').value+' nm'
}
export function update(value){edits=value;draw()}
export function init(contract,api,open,project){
 schema=contract
 $('openVolume').onclick=()=>{
  open()
  if(!loading)loading=load(api).catch(e=>{loading=null;$('volumeNote').textContent='Unable to load stack · '+e.message})
  draw()
 }
 $('volumeReset').onclick=()=>{
  x=y=80;az=-.62;el=.46;$('volumeZ').value=step()*3;$('planeAlpha').value=24;draw()
 }
 $('volumeStep').onchange=()=>{
  const t=+$('volumeZ').value/+$('volumeZ').max
  $('volumeZ').max=6*step();$('volumeZ').value=Math.round(t*6*step());draw()
 }
 for(const id of ['planeAlpha','volumeZ','volumeTrace'])$(id).oninput=draw
 $('volumeProject').onclick=()=>project(step())
 for(const id of ['volumeXY','volumeXZ','volumeYZ'])$(id).onclick=e=>{
  const r=e.target.getBoundingClientRect()
  const u=clamp(Math.floor(161*(e.clientX-r.left)/r.width)),t=(e.clientY-r.top)/r.height
  if(id==='volumeYZ')y=u
  else x=u
  if(id==='volumeXY')y=clamp(Math.floor(161*t))
  else $('volumeZ').value=Math.round(t*6*step())
  draw()
 }
 const c=$('stack3d')
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);grab=[az,el,e.clientX,e.clientY]}
 c.onlostpointercapture=()=>{grab=null}
 c.onpointermove=e=>{
  if(!grab||!planes)return
  az=grab[0]+(e.clientX-grab[2])/130;el=clamp(grab[1]+(e.clientY-grab[3])/140,.04,1.48);stack()
 }
 c.onkeydown=e=>{
  if(!e.key.startsWith('Arrow')||!planes)return
  e.preventDefault();az+=e.key==='ArrowLeft'?-.1:e.key==='ArrowRight'?.1:0
  el=clamp(el+(e.key==='ArrowDown'?.1:e.key==='ArrowUp'?-.1:0),.04,1.48);stack()
 }
}
