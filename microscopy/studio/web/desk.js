import * as views from './views.js'
import * as simulation from './simulation.js'
import * as volume from './volume.js'
const $=id=>document.getElementById(id)
const dialog=document.querySelector('dialog')
const paths={
 tools:'M3 4h7v7H3zM14 4h7v7h-7zM3 15h7v6H3zM14 18h7m-3.5-3v6',
 plus:'M12 4v16M4 12h16',left:'M15 5l-7 7 7 7',right:'M9 5l7 7-7 7',close:'M6 6l12 12M6 18L18 6',
 history:'M4 11a8 8 0 1 1 2 7M4 5v6h6M12 8v5l3 2',
 settings:'M3 7h4m5 0h9M3 17h9m5 0h4M7 5h5v4H7zM12 15h5v4h-5z',
 zoom:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5',pulse:'M2 12h5l3-8 4 16 3-8h5',
 edit:'M4 16L16 4l4 4L8 20H4zM13 7l4 4',spark:'M11 3l2.4 7L20 12l-6.6 2.2L11 21l-2.3-6.8L2 12l6.7-2.1L11 3zM19 2v5m-2.5-2.5h5',
 play:'M6 4l13 8-13 8z',send:'M3 3l18 9-18 9 4-9zM7 12h14',
 download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',focus:'M5 4h14v16L5 4zM8 9l-4 10 10-4',
 human:'M16 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 8 0 0 1 16 0'
}
const icon=k=>'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[k]+'"/></svg>'
for(const el of document.querySelectorAll('[data-icon]'))el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon))
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const time=t=>new Date(t*1000).toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit'})
let schema,run,all=[],connected=false,selected=0,follow=null,polling=false,sequence=0,busy=false,stale=false
let researcher=localStorage.studioActor||'Researcher'
let backend='local',limit=8,model,noticeTimer
const initial=$('objective').textContent
function notice(text){
 clearTimeout(noticeTimer);$('notice').hidden=false;$('notice').textContent=text
 noticeTimer=setTimeout(()=>$('notice').hidden=true,4900)
}
async function api(path,body){
 const res=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json','X-Interplane':schema.version},body:JSON.stringify(body)}:{})
 if(!res.ok){
  const data=await res.json().catch(()=>({}))
  if(res.status===409)stale=true
  throw Error(data.error||'Request failed · '+res.status)
 }
 return res.json()
}
function modal(title,html,submit,save,extra=''){
 $('modalTitle').textContent=title
 $('modalBody').innerHTML=html+'<div id="error" role="alert" class="error"></div>'
 $('modalActions').innerHTML=extra+(submit?'<button type="submit" class="primary">'+esc(submit)+'</button>':'')
 $('dialogForm').onsubmit=async e=>{
  e.preventDefault()
  if(!save||busy)return
  try{if(await save()!==false)dialog.close()}catch(err){$('error').textContent=err.message}
 }
 if(!dialog.open)dialog.showModal()
}
$('close').onclick=()=>dialog.close()
dialog.onclose=()=>{$('modalBody').replaceChildren();views.endEdit();views.render()}
function who(e){return e.actor==='local'?'Local policy':e.actor==='claude'?'Claude':e.actor==='system'?'System':e.actor}
const agentEvent=e=>['local','claude'].includes(e.actor)
function label(e){
 return schema.tools[e.op]?.title||({created:'Investigation opened',start:'Agent started',resume:'Agent resumed',paused:'Paused',turn:'Agent working',failed:'Turn failed',discarded:'Reply discarded',cancelled:'Stopped',exhausted:'Budget reached',note:'Note',guidance:'Direction updated',inherited:'Branched from #'+e.through})[e.kind]||e.kind
}
function renderFeed(){
 const filter=$('filter').value
 const rows=(run?.events||[]).filter(e=>{
  if(filter==='all'&&e.kind==='turn'&&e.seq!==run.plan.cursor)return false
  if(filter==='operations')return e.kind==='operation'
  if(filter==='agent')return agentEvent(e)
  if(filter==='human')return !agentEvent(e)&&e.actor!=='system'
  return true
 })
 if(!rows.length){
  if(!run&&!$('volume').hidden){
   $('feed').innerHTML='<div class="empty"><b>Inspect the reconstruction</b><ol><li>Rotate the stack and click a slice.</li><li>Compare the two spacings with Simulate TEM at S28.</li><li>Start the local agent to test beam curvature or connect Claude.</li></ol></div>'
   return
  }
  $('feed').innerHTML=run?'<div class="empty">No matching activity yet.</div>':'<div class="empty"><b>Ready for investigation</b><ol><li>Measure a profile or compare the masks.</li><li>Start the local policy or connect Claude.</li><li>Open any step to inspect its evidence or branch from it.</li></ol></div>'
  return
 }
 const old=$('feed').scrollTop
 $('feed').innerHTML=rows.reverse().map(e=>{
  const type=agentEvent(e)?'spark':e.actor==='system'?'system':'human'
  const context=e.args?.view||e.result?.view||e.view
  const tag=context?' · '+schema.views[context].field:''
  const args=e.args||{}
  const params=Object.entries(args).filter(([k])=>k!=='view').map(([k,v])=>k.replace('_',' ')+' '+v).join(' · ')
  return '<button class="event '+(selected===e.seq?'on ':'')+e.kind+'" data-seq="'+e.seq+'"><span class="avatar '+type+'">'+icon(type==='system'?'history':type)+'</span><span class="grow">'+
   '<span class="row">'+esc(who(e))+' · #'+e.seq+'<time>'+time(e.at)+'</time></span><strong>'+esc(label(e)+tag)+'</strong>'+(params?'<small>'+esc(params)+'</small>':'')+'<span class="text">'+esc(e.reason)+'</span>'+
   (e.result?'<span class="result">'+esc(e.result.summary)+'</span>':'')+'</span></button>'
 }).join('')
 $('feed').scrollTop=follow?0:old
}
function details(e){
 $('detail').innerHTML='<div class="row"><b>#'+e.seq+' · '+esc(label(e))+'</b><span class="sub">'+esc(who(e))+' · revision '+e.revision+
  (e.duration_ms!==undefined?' · '+e.duration_ms+' ms':'')+'</span><span class="grow"></span><button id="branch">Branch here</button></div>'+
  '<p>'+esc(e.reason)+'</p>'+(e.result?'<strong>'+esc(e.result.summary)+'</strong>':'')+
  '<pre>'+esc(JSON.stringify(e,null,2))+'</pre>'
 $('branch').onclick=()=>newRun(true)
}
function select(seq,agent=false){
 if(!agent)unfollow()
 const e=run.events[seq-1]
 if(!e)return
 selected=seq;details(e)
 views.show(e,run.events)
 if(e.op==='simulate_tem')simulation.render(e)
 else if(e.result?.view||e.kind==='note'||e.kind==='guidance')simulation.toggle(false)
 if(e.kind==='note'||e.kind==='guidance'){
  const source=run.events[e.evidence-1]
  if(source?.result)views.show(source,run.events)
  views.tab('record')
 }
 $('target').textContent='On #'+seq
 $('revision').innerHTML=' · Viewing #'+seq+' · r'+e.revision+' · <button id="latest">Return to current</button>'
 $('latest').onclick=()=>openRun(run.plan.id)
 renderFeed()
}
$('feed').onclick=e=>{const row=e.target.closest('[data-seq]');if(row)select(+row.dataset.seq)}
$('filter').onchange=renderFeed
function unfollow(){
 follow=null;$('follow').classList.remove('on');$('follow').innerHTML=icon('focus')+'Follow agent'
}
function manual(){
 unfollow()
 if(selected){
  selected=0;views.setEdits(run.plan.edits);$('target').textContent=''
  $('revision').textContent=' · Revision '+run.plan.revision
  renderFeed()
 }
}
$('follow').onclick=()=>{
 if(follow){
  const saved=follow;unfollow();manual()
  if(saved.selected)select(saved.selected)
  views.restore(saved.view)
  simulation.restore(saved.simulation)
 }else{
  follow={view:views.snapshot(),selected,simulation:simulation.snapshot()}
  $('follow').textContent='Return to my view';$('follow').classList.add('on')
  const last=run.events.findLast(e=>agentEvent(e)&&e.result)
  if(last)select(last.seq,true)
 }
}
function display(){
 volume.update(run?.plan.edits||{})
 const p=run?.plan,state=p?.status||'ready',active=['running','queued'].includes(state)
 const fresh=state==='ready',canResume=['paused','failed'].includes(state)&&p.used<p.limit
 const type=fresh?backend:p.backend
 $('identity').textContent=researcher
 $('objective').textContent=p?.objective||($('volume').hidden?initial:'Explore the seven serial planes')
 $('owner').textContent=p?'By '+p.owner:'Released crops'
 if(!selected)$('revision').textContent=p?' · Revision '+p.revision:''
 $('parent').innerHTML=p?.parent?' · <button id="up">Open parent</button>':''
 if($('up'))$('up').onclick=()=>openRun(p.parent)
 $('agentName').textContent=type==='local'?'Local policy':'Claude'
 $('status').textContent=state==='queued'?'Active':state;$('status').dataset.state=state
 $('budget').textContent=(fresh?limit+' turns available':p.used+' / '+p.limit+' turns')+
  (type==='local'?' · Deterministic · Offline': ' · '+(connected?'Key configured':'Key needed')+' · '+((p?.input_tokens||0)+(p?.output_tokens||0))+' tokens')
 $('run').hidden=active
 $('run').textContent=fresh?'Start agent':canResume?'Resume':'Branch run'
 $('pause').hidden=!active;$('cancel').hidden=!active&&!canResume
 $('export').disabled=!p;$('follow').disabled=!p
 if(!selected){
  const last=run?.events.findLast(e=>e.result)||run?.events.at(-1)
  if(last)details(last)
  else $('detail').textContent='Run a tool to see its inputs, output and revision.'
 }
 renderFeed()
}
function sync(ok){
 $('sync').textContent=ok?'Synced · local desk':'Reconnecting…'
 $('sync').classList.toggle('off',!ok)
}
async function openRun(id,focus=0){
 const version=++sequence
 const doc=id?await api('runs/'+id):null
 if(sequence!==version)return
 unfollow();selected=0;run=doc;stale=false
 $('filter').value='all';$('target').textContent=''
 $('message').value=localStorage['studioNote'+(id||'')]||''
 history.replaceState({},'',id?'?run='+id:'/')
 views.reset(doc?.plan.edits||{})
 simulation.reset(doc?.events.findLast(e=>e.op==='simulate_tem'&&e.result))
 if(doc){
  const view=doc.plan.view
  const el=$(isNaN(+view)?'tem':'face')
  el.value=view;el.onchange()
  if(focus)select(focus)
 }
 display();$('feed').scrollTop=0
}
async function poll(){
 if(polling||busy||!schema)return
 polling=true
 const v=sequence
 try{
  const index=await api('runs')
  if(v!==sequence)return
  all=index.runs
  const keyChanged=connected!==index.connected
  connected=index.connected
  const current=all.find(item=>item.id===run?.plan.id)
  if(current&&current.cursor>run.plan.cursor&&!stale){
   const updated=await api('runs/'+current.id)
   if(v!==sequence||busy)return
   if(updated.plan.revision!==run.plan.revision&&($('edit').classList.contains('on')||dialog.open)){
    stale=true;notice('Revision changed. Save a branch or reload the latest revision.')
   }else{
    const last=updated.events.findLast(e=>e.seq>run.plan.cursor&&agentEvent(e)&&e.result)
    run=updated
    if(follow&&last)select(last.seq,true)
    else if(!selected)views.setEdits(run.plan.edits)
    display()
   }
  }else if(keyChanged)display()
  sync(true)
  if(stale){$('sync').textContent='Revision changed · reload';$('sync').classList.add('off')}
 }catch{sync(false)}finally{polling=false}
}
$('sync').onclick=()=>{if(stale)openRun(run.plan.id)}
function payload(action,values){
 return {action,id:run?.plan.id,revision:run?.plan.revision,request_id:crypto.randomUUID(),actor:researcher,...values}
}
async function post(req){
 // A dropped response must not repeat a turn or contour edit.
 try{return await api('command',req)}
 catch(err){if(err instanceof TypeError)return api('command',req);throw err}
}
async function command(action,values={},focus=false){
 if(busy)throw Error('Wait for the pending operation')
 if(stale&&action!=='create')throw Error('Revision changed. Click reload in the activity panel, or branch from the earlier revision.')
 if(action==='operation'&&selected&&run.events[selected-1].revision!==run.plan.revision)
  throw Error('Viewing an earlier revision. Open Operation details and branch here, or reload the latest revision.')
 busy=true;sequence++
 try{
  if(!run&&action!=='create'){
    const sim=values.op==='simulate_tem'
    const created=await post(payload('create',{objective:sim?'Test how sparse sampling changes simulated TEM contrast':initial,view:sim?'28':views.currentView()}))
   await openRun(created.id)
  }
  const receipt=await post(payload(action,values))
  if(action==='create'){await openRun(receipt.id);return}
  run=await api('runs/'+receipt.id)
  if(focus){select(receipt.cursor);$('feed').scrollTop=0}
  else if(!selected)views.setEdits(run.plan.edits)
  display()
 }finally{busy=false}
}
function act(op,args){
 const why={inspect:'Check source calibration and intensity range.',infer:'Run native W on the requested raw region.',overlap:'Compare the released mask with the drawing.',
  profile:'Measure the selected line.',track:'Check lateral motion across all seven faces.',
  section:args.omit==='none'?'Inspect the projected contour.':'Test sensitivity to face '+String(args.omit).padStart(4,'0')+'.'}
 return command('operation',{op,args,reason:why[op]},true).catch(e=>notice(e.message))
}
function revise(args){
 const base=run?.plan.revision
 modal('Revise contour','<p>Face '+args.view.padStart(4,'0')+' · station '+args.station+' → ('+args.x+', '+args.y+') px</p><label>Reason for revision<textarea required maxlength="1000" id="why"></textarea></label><small>The original trace and earlier measurements stay available.</small>',
  'Save revision',async()=>{
   if(base!==run?.plan.revision)throw Error('Revision changed. Refresh the investigation.')
  await command('operation',{op:'revise',args,reason:$('why').value},true)
  })
}
function newRun(branch=false){
 const through=selected||run?.plan.cursor
 const view=views.currentView()
 modal(branch?'Branch from #'+through:'New investigation','<label>Question<textarea rows="3" id="question" maxlength="500" required>'+esc(branch?run.plan.objective:initial)+'</textarea></label>'+
  '<label>Starting image<select id="startView">'+Object.entries(schema.views).map(([id,f])=>'<option value="'+id+'" '+(id===view?'selected':'')+'>'+f.field+(isNaN(+id)?' · '+id:' · serial face')+'</option>').join('')+'</select></label>'+
  '<label>Researcher<input required maxlength="50" id="researcher" value="'+esc(researcher)+'"></label>'+
  '<small>'+(branch?'Copies contour revisions through this step and links the parent evidence. Choose a new agent after opening the branch.':'Choose an agent after opening the investigation. You can also work manually.')+'</small>',
  'Open investigation',async()=>{
   researcher=$('researcher').value.trim();localStorage.studioActor=researcher
   await command('create',{view:$('startView').value,objective:$('question').value,...(branch?{parent:run.plan.id,through}:{})})
  })
}
$('new').onclick=()=>newRun()
$('identity').onclick=()=>modal('Researcher name','<label>Displayed on new actions<input id="name" required maxlength="50" value="'+esc(researcher)+'"></label>','Save',()=>{
 researcher=$('name').value.trim();localStorage.studioActor=researcher;display()
})
$('library').onclick=async()=>{
 const items=(await api('runs')).runs
 modal('Investigations',items.map(p=>'<button type="button" class="item" data-id="'+p.id+'">'+esc(p.objective)+'<small>'+esc(p.owner)+' · '+p.status+' · '+new Date(p.updated*1000).toLocaleString()+'</small></button>').join('')||'<p>No investigations yet.</p>')
 for(const b of document.querySelectorAll('[data-id]'))b.onclick=()=>{dialog.close();openRun(b.dataset.id)}
}

function configure(start=false){
 const fromVolume=!$('volume').hidden&&(!run||run.plan.status==='ready')&&!run?.events.some(e=>e.op==='simulate_tem')
 const locked=start&&run&&run.plan.status!=='ready'
 const next=!start&&run&&run.plan.status!=='ready'
 const chosen=locked?run.plan.backend:backend
 const readonly=locked?'disabled':''
 modal(start?'Start autonomous review':'Agent settings',
  '<label>Agent<select id="provider" '+readonly+'><option value="local">Local policy</option><option value="claude">Claude API</option></select></label>'+
  '<label>Turn limit<input id="limit" type="number" min="1" max="30" required value="'+(locked?run.plan.limit:limit)+'" '+readonly+'></label>'+
  '<p id="offline" class="sub">'+(fromVolume?'Starting here records a simulated TEM exposure at S28. The local agent then tests both spacings and straight rays.':'Run a TEM simulation first to test both spacings and straight rays. Otherwise the local policy checks appearance, gradients, trace motion and contour sensitivity.')+' It follows fixed rules and ignores free text.</p>'+
  '<div id="cloud"><label>Model ID<input id="model" value="'+esc(locked?run.plan.model:model)+'" '+readonly+'></label><br>'+
  '<label>Anthropic API key<input type="password" autocomplete="off" placeholder="'+(connected?'Key configured · leave blank to keep':'Paste API key')+'" id="apiKey"></label>'+
  '<p class="sub">Held in this local server’s memory. Other users of this desk can run the connected agent. API usage may incur charges.</p>'+
  (connected?'<button type="button" id="forget">Disconnect key</button>':'')+
  (start?'<br><br><label><input type="checkbox" id="consent"> Send the objective, recent activity, contour edits and image previews to Anthropic for this run.</label>':'')+'</div>'+
  (locked?'<small>Agent and budget are fixed for this run. Branch to change them.</small>':next?'<small>Settings apply to your next investigation or branch in this tab. The key is shared by this server.</small>':''),
  start?(locked?'Resume agent':'Start agent'):'Save settings',async()=>{
   const provider=$('provider').value
   if(provider==='claude'){
    if(!/^claude-[a-zA-Z0-9.-]{2,80}$/.test($('model').value.trim()))throw Error('Enter a Claude model ID.')
    if($('apiKey').value){
     await api('connection',{key:$('apiKey').value.trim()});connected=true;$('apiKey').value=''
    }
    if(!connected)throw Error('Enter a key or set ANTHROPIC_API_KEY on the server.')
    if(start&&!$('consent').checked)throw Error('Confirm what will be sent before starting.')
   }
   backend=provider;limit=+$('limit').value
   if(backend==='claude')model=$('model').value.trim()
   if(start&&fromVolume&&backend==='local')await projectVolume($('volumeStep').value)
   if(start&&fromVolume&&backend==='claude'&&!run)await command('create',{objective:'Compare S25–S31 TEM simulations at 50 and 70 nm spacing and test sensitivity to beam curvature.',view:'28'})
   if(start)await command(locked?'resume':'start',{backend,limit,model,consent:backend==='claude'})
   display()
   if(next)notice('Saved for the next investigation. Open New investigation or Branch run.')
  })
 $('provider').value=chosen
 $('provider').onchange=()=>{
  $('cloud').hidden=$('provider').value!=='claude';$('offline').hidden=!$('cloud').hidden
 }
 $('provider').onchange()
 if($('forget'))$('forget').onclick=async()=>{await api('connection',{key:''});connected=false;dialog.close();display();notice('Key removed from this server session.')}
}
$('settings').onclick=$('configure').onclick=()=>configure()
$('run').onclick=()=>{
 const p=run?.plan
 if(p&&p.status!=='ready'&&(!['failed','paused'].includes(p.status)||p.used>=p.limit))return newRun(true)
 if(p?.backend==='local'&&p.status!=='ready')return command('resume').catch(e=>notice(e.message))
 configure(true)
}
$('pause').onclick=()=>command('pause').catch(e=>notice(e.message))
$('cancel').onclick=()=>modal('Stop this run?','<p>Pending replies will be discarded. You can branch from any recorded step later.</p>','Stop agent',()=>command('cancel'))
$('message').oninput=()=>{localStorage['studioNote'+(run?.plan.id||'')]=$('message').value}
$('noteKind').onchange=()=>$('message').placeholder=$('noteKind').value==='note'?'Share an observation or flag a concern…':'Direct Claude’s next turn. Local policy ignores text.'
$('send').onclick=async()=>{
 const reason=$('message').value.trim()
 if(!reason)return notice('Enter a note or direction.')
 const key='studioNote'+(run?.plan.id||'')
 try{
  await command($('noteKind').value,{reason,evidence:selected||run?.plan.cursor||1})
  $('message').value='';localStorage.removeItem(key);$('feed').scrollTop=0
 }catch(e){notice(e.message)}
}
$('export').onclick=()=>{
 const id=run.plan.id
 modal('Investigation record','<p>Download source hashes, decisions, measurements, simulated images and revision history. Keys and raw crop previews are excluded.</p>'+
  '<a href="/api/runs/'+id+'?download=1">Download JSON</a><button type="button" id="verify">Replay operations</button><small id="check"></small>')
 $('verify').onclick=async()=>{
  try{
   const a=await api('runs/'+id+'/verify')
   $('check').textContent=a.operations+' operations verified · '+a.head.slice(0,16)+' · No API calls'
  }catch(e){$('check').textContent=e.message}
 }
}
$('source').onclick=()=>modal('Sources & operation contract',
 '<p>NOMAD 1.12 · human lung · Os80_IIb. Four native TEM crops with archived overlap01 predictions and drawings. Seven serial crops with traces propagated from the drawing on 0031. These are independent examples.</p>'+
 '<p>Click a TEM image to place a line. Click near the serial contour to select a station, then use Edit and click its new position. Changes are local to this investigation.</p>'+
 '<p>Both clients use the same validated tools. Only researchers can move a contour. Measurements are exploratory.</p>'+
 '<a href="/api/contract" target="_blank" rel="noopener">Open machine-readable contract</a>'+
 Object.values(schema.tools).map(t=>'<div><b>'+esc(t.title)+'</b><p class="sub">'+esc(t.description)+'</p></div>').join(''))
async function projectVolume(step){
 await command('operation',{op:'simulate_tem',args:{specimen:'NOMAD',spacing:String(step),beam:'helical',tilt:0,diameter_nm:80,phase_pct:0},
   reason:'Compare registered S25–S31 spacings through the fixed S28 centre.'},true)
}
async function boot(){
 const url=new URL(location.href)
 schema=await api('contract');model=schema.model
 views.init(schema,act,manual,revise)
 simulation.init(schema,command,api,notice,seq=>{if(seq)select(seq);views.tab('record')})
 volume.init(schema,api,()=>{simulation.toggle(false,true);display()},async step=>{
  $('volumeProject').disabled=true
  try{await projectVolume(step)}catch(e){notice(e.message)}finally{$('volumeProject').disabled=false}
 })
 const index=await api('runs')
 all=index.runs;connected=index.connected
 const id=url.searchParams.get('run'),workspace=url.searchParams.get('workspace')
 await openRun(id||(workspace?null:all[0]?.id))
 if(workspace==='reconstruction')$('openVolume').click()
 if(workspace==='simulation')$('switchTem').click()
 sync(true)
 setInterval(poll,1000)
}
boot().catch(e=>notice(e.message))

$('palette').onclick=()=>{
 modal('Operations','<p class="sub">Both clients use these tools on the current revision. Only researchers can commit edits. A manual finding leaves the agent running.</p>'+
  '<label>Operation<select id="operation">'+Object.entries(schema.tools).map(([k,v])=>'<option value="'+k+'">'+esc(v.title)+' · '+k+'</option>').join('')+'</select></label>'+
  '<div id="params"></div><label>Purpose or finding<textarea required maxlength="1000" id="purpose" rows="2"></textarea></label>'+
  '<a href="/api/contract" target="_blank" rel="noopener">View contract</a>','Run operation',async()=>{
   const op=$('operation').value
   const args={}
   for(const input of $('params').querySelectorAll('[name]'))args[input.name]=input.type==='number'?+input.value:input.value
   await command('operation',{op,args,reason:$('purpose').value},true)
  })
 $('operation').onchange=()=>{
  const op=$('operation').value,spec=schema.tools[op]
  const defaults={...views.location(),size:+$('size').value,station:views.trackPoint(),...views.cutParams(),verdict:'Unresolved',diameter_nm:40,tilt:0,phase_pct:0}
  $('params').innerHTML='<small>'+(schema.agent_tools.includes(op)?'Researcher + agent':'Researcher only')+'</small><p>'+esc(spec.description)+'</p>'+
   Object.entries(spec.input_schema.properties).map(([key,v])=>{
    const field=v.enum?'<select name="'+key+'">'+v.enum.map(n=>'<option '+(defaults[key]===n?'selected':'')+' value="'+n+'">'+esc(schema.views[n]?.field||n)+'</option>').join('')+'</select>':
     '<input required type="number" name="'+key+'" min="'+v.minimum+'" max="'+v.maximum+'" value="'+defaults[key]+'">'
    return '<label>'+esc(key.replace('_',' '))+field+'</label>'
   }).join('')
  $('purpose').value=['finish','revise'].includes(op)?'':spec.description
 }
 $('operation').onchange()
}
