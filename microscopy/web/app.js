import {$, api, el, icon, metadata, notify, panel, tones, upload} from './ui.js'
import {Viewer, viewport, tileUrl} from './viewer.js'
import {profiles} from './profiles.js'

const params = new URLSearchParams(location.search)
const client = localStorage.nomadBrowser ||= crypto.randomUUID()
const mobile = matchMedia('(max-width:900px)')
let key, manifest, records, fields, planes, state, base, revision, draftKey
let viewers = [], undo = [], drawing = false, single = false, dirty = false
let draftTimer, stamp = 0, saving = false
const active = () => viewers.find(v => v.record.name === state.active)
const names = () => [...state.pair, ...(state.plane ? [state.plane] : [])]
const pitch = r => r.pitch.map(n => +n.toFixed(4)).filter((v,i,a) => !i || v !== a[0]).join(' × ')+' nm/px'
const url = path => '/api/'+key+path
const snapshot = () => api(url('?client='+client))
const pressed = (node, value) => node.setAttribute('aria-pressed',String(value))

function initial() {
  const lung = manifest.origin.startsWith('https://nomad.')
  const pair = lung ? ['T11','T17'] : fields.slice(0,2)
  const plane = lung ? '0028' : planes[0] || null
  const views = {}
  if (lung) {
    views.T11 = {...viewport(records.T11), line:[1468,781,1632,945], example:true}
    views.T17 = {...viewport(records.T17), line:[406,764,674,1032], example:true}
  }
  return {pair, plane, active:pair[0] || plane, views, overlay:false, notes:'',
          question:lung ? 'Does apparent widening persist across views?' : 'Inspect '+manifest.title}
}

function status(text) {
  $('status').textContent = text || (revision ? 'Saved · r'+revision : 'Unsaved preview')
  $('export').disabled = !revision || dirty
  $('notes').title = state.notes ? 'Edit notes' : 'Add notes'
}

function changed() {
  dirty = true
  stamp = Math.max(Date.now(), stamp+1)
  const payload = {base, state, client, stamp}
  localStorage.setItem(draftKey, JSON.stringify(payload))
  status('Local draft')
  clearTimeout(draftTimer)
  draftTimer = setTimeout(async () => {
    try {
      const result = await api(url('/draft'),payload)
      if (result.stamp === stamp && dirty) status('Draft backed up')
    } catch (error) {
      if (dirty) status('Local draft only')
    }
  },450)
  controls()
}

async function save() {
  if (saving) return
  if (!state.question.trim()) return notify('Enter an investigation question.')
  saving = true
  clearTimeout(draftTimer)
  const submitted = stamp = Math.max(Date.now(),stamp+1)
  const pendingKey = draftKey+'.pending'
  const old = JSON.parse(localStorage.getItem(pendingKey))
  const payload = {state,client,base,stamp,token:crypto.randomUUID()}
  if (old && old.base === base && JSON.stringify(old.state) === JSON.stringify(state)) payload.token = old.token
  localStorage.setItem(pendingKey,JSON.stringify(payload))
  status('Saving…')
  try {
    const response = await api(url('/save'), payload)
    base = revision = response.revision
    localStorage.removeItem(pendingKey)
    history.replaceState({},'', '/?collection='+key)
    if (submitted === stamp) {
      dirty = false
      localStorage.removeItem(draftKey)
      status()
    } else changed()
  } catch (error) {
    status('Save failed')
    if (error.message.includes('newer revision')) {
      const body = panel('Revision conflict')
      el('p','Another client saved a newer version. Your edits are still here.',body)
      el('button','Review saved versions',body).onclick = historyPanel
      const latest = (await snapshot()).history[0]
      el('button','Save both · append after r'+latest.revision,body).onclick = () => {
        base = latest.revision
        $('panel').close()
        save()
      }
    } else notify(error.message)
  } finally { saving = false }
}

async function historyPanel() {
  const body = panel('Revision history')
  const data = await snapshot()
  if (!data.history.length) el('p','Save a revision to revisit exact fields, profiles and display settings.',body)
  for (const item of data.history) {
    const row = el('details','',body)
    el('summary','r'+item.revision+' · '+new Date(item.created).toLocaleString(),row)
    el('p',item.question,row)
    const link = el('a','Open saved view',row)
    link.href = '/?collection='+key+'&revision='+item.revision
    el('button','Export JSON',row).onclick = () => location.assign(url('/revision/'+item.revision+'?export'))
    row.open = item === data.history[0]
  }
}

function controls() {
  const selected = active()
  if (!selected) return
  for (const viewer of viewers) {
    viewer.canvas.closest('.pane').classList.toggle('active',viewer === selected)
    viewer.canvas.classList.toggle('draw',drawing)
    viewer.raw = state.raw
    viewer.overlay = state.overlay && !state.raw
    viewer.canvas.closest('.pane').querySelector('footer span').textContent =
      viewer.record.width+' × '+viewer.record.height+' px'+
      (viewer.raw ? ' · Raw' : viewer.overlay && viewer.record.drawing ? ' · Drawing' :
        viewer.view.contrast !== 1 || viewer.view.brightness !== 1 ? ' · Adjusted' : '')
    viewer.invalidate()
  }
  for (const button of $('tabs').children) pressed(button, button.dataset.name === state.active)
  for (const button of $('layouts').children) pressed(button, single === (button.dataset.mode === 'single'))
  pressed($('pan'), !drawing)
  pressed($('line'),drawing)
  pressed($('raw'),Boolean(state.raw))
  pressed($('drawing'),state.overlay && !state.raw)
  $('drawing').disabled = !names().some(name => records[name].drawing)
  $('zoom').textContent = +(selected.view.zoom*devicePixelRatio*100).toFixed(1)+'%'
  $('undo').disabled = !undo.length
  $('clear').disabled = !selected.view.line
  $('instruction').textContent = drawing ? 'Drag a line or move an endpoint' : 'Drag to pan · Scroll to zoom'
}

function refreshProfiles() {
  profiles(key,viewers, viewers.some(v => v.view.example))
}

function setLine(name, line, remember = true) {
  const view = state.views[name]
  if (remember) undo.push({name,line:view.line,example:view.example})
  if (line) view.line = line
  else delete view.line
  delete view.example
  changed()
  refreshProfiles()
}

function activate(name) {
  if (state.active === name) return
  state.active = name
  if (single || mobile.matches) layout()
  changed()
}

function choose(old, name) {
  if (planes.includes(name)) {
    const prior = state.views[state.plane]
    if (!state.views[name] && prior) {
      const {x,y,zoom,contrast,brightness,initialized} = prior
      state.views[name] = {x,y,zoom,contrast,brightness,initialized}
    }
    state.plane = name
  } else {
    const index = state.pair.indexOf(old)
    const other = state.pair.indexOf(name)
    if (other >= 0) state.pair[other] = old
    state.pair[index] = name
  }
  state.active = name
  layout()
  changed()
}

function expand(name) {
  state.active = name
  single = !single
  layout()
  changed()
}

function pane(name, index) {
  const r = records[name]
  const serial = r.kind === 'SBF-SEM'
  const tone = tones[serial ? 2 : index]
  const tab = el('button', r.kind+' '+name, $('tabs'))
  tab.dataset.name = name
  tab.onclick = () => activate(name)
  const node = el('article','',$('viewers'))
  node.className = 'pane'
  node.style.setProperty('--tone',tone)
  node.hidden = (single || mobile.matches) && state.active !== name
  const header = el('div','',node)
  header.className = 'row'
  el('strong',r.kind,header)
  const select = el('select','',header)
  select.setAttribute('aria-label',serial ? 'Serial plane' : 'Field '+(index+1))
  for (const option of serial ? planes : fields) select.add(new Option(option,option))
  select.value = name
  select.onchange = () => choose(name,select.value)
  el('span',pitch(r),header)
  const full = el('button','',header)
  full.title = single ? 'Return to comparison' : 'Expand field'
  icon(full,'expand')
  full.onclick = () => expand(name)
  const stage = el('div','',node)
  stage.className = 'stage'
  const canvas = el('canvas','',stage)
  canvas.setAttribute('aria-label',r.kind+' '+name+' native image')
  el('span','',stage).className = 'warn'
  const footer = el('footer','',node)
  el('span',r.width+' × '+r.height+' px', footer)
  const position = el('span',serial ? 'Independent stack' : 'Acquired', footer)
  const view = state.views[name] ||= viewport(r)
  const viewer = new Viewer(canvas,key,r,view,tone,{
    activate:() => activate(name), expand:() => expand(name), changed,
    coordinate:(x,y) => position.textContent = x>=0 && y>=0 && x<r.width && y<r.height ? `x ${x}  y ${y}` : 'Outside',
    profile:line => setLine(name,line)
  })
  canvas.onpointerleave = () => position.textContent = serial ? 'Independent stack' : 'Acquired'
  header.onclick = event => {
    if (!event.target.closest('button,select')) activate(name)
  }
  return viewer
}

function layout() {
  viewers.forEach(v => v.destroy())
  $('tabs').replaceChildren()
  $('viewers').replaceChildren()
  $('viewers').classList.toggle('single',single || names().length === 1)
  viewers = names().map(pane)
  for (const viewer of viewers) {
    const {view, canvas, record} = viewer
    if (!canvas.clientWidth || view.initialized) continue
    viewer.fit(true)
    if (view.example) {
      view.zoom *= 1.34
      view.x = record.name === 'T11' ? 1330 : 795
      view.y = record.name === 'T11' ? 920 : 930
    }
    view.initialized = true
  }
  state.single = single
  $('series').hidden = !planes.length
  $('layouts').hidden = names().length === 1
  $('strip').replaceChildren()
  if (planes.length) {
    for (const name of planes) {
      const btn = el('button','',$('strip'))
      const img = el('img','',btn)
      img.alt = ''
      img.src = tileUrl(key, records[name])
      el('span',name,btn)
      btn.setAttribute('aria-current',String(name === state.plane))
      btn.onclick = () => choose(state.plane,name)
    }
    const i = planes.indexOf(state.plane)
    const thumbnail = $('strip').children[i]
    $('strip').scrollLeft = thumbnail.offsetLeft - $('strip').offsetLeft - $('strip').clientWidth/2 + thumbnail.clientWidth/2
    $('prev').disabled = i === 0
    $('next').disabled = i === planes.length-1
    $('serialCount').textContent = (i+1)+' of '+planes.length
    $('spacing').textContent = 'Raw planes · '+pitch(records[state.plane])
    $('depth').textContent = manifest.step_nm ? 'Step '+manifest.step_nm+' nm · supplied' : 'Z step unverified'
  }
  const pair = state.pair.join(' ↔ ')
  $('relation').lastChild.textContent = pair === 'T11 ↔ T17' && manifest.origin.startsWith('https:')
    ? 'T11 ↔ T17 · Candidate overlap · SBF-SEM unpaired'
    : repeat() ? pair+' · Repeat translation' : 'Independent views · No spatial link'
  controls()
  refreshProfiles()
}

function repeat() {
  return manifest.repeats.find(t => state.pair.includes(t.source) && state.pair.includes(t.target))
}

function validation() {
  const body = panel('Technical validation')
  el('h3',manifest.title,body)
  el('p',fields.length+' fields · '+planes.length+' serial planes · Native arrays stored by SHA-256',body)
  const verify = el('button','Verify stored pixels',body)
  verify.className = 'primary'
  const result = el('p','',body)
  verify.onclick = async () => {
    verify.disabled = true
    result.textContent = 'Checking native hashes and display dimensions…'
    try {
      const data = await api(url('/verify'),{})
      result.textContent = data.count+' acquisitions passed native hash and pyramid dimension checks.'
    } catch (error) {
      result.className = 'error'
      result.textContent = error.message
    } finally { verify.disabled = false }
  }
  if (planes.length) el('p',manifest.depth_note+' · Serial planes shown in file order, without drift correction.',body)
  if (manifest.origin.startsWith('https:')) {
    el('p','T11 and T17 share a candidate footprint. Local edge correspondence is unverified. TEM and SBF-SEM have no established spatial mapping.',body)
    const link = el('a','NOMAD release',body)
    link.href = manifest.origin+'README.md'
    link.target = '_blank'
  }
  el('p','Profile distances use pixel centres and both axis pitches. Samples use nearest native pixels. A sampling line measures its own span. Anatomical edges require independent review.',body)
  el('p','Drawings are separate reference layers. Display settings affect the preview only. 16-bit previews show the high byte.',body)
  for (const name of new Set([state.active,...names(),...Object.keys(records)])) {
    const r = records[name]
    const row = el('details','',body)
    row.open = name === state.active
    el('summary',r.kind+' '+name+' · '+pitch(r),row)
    metadata(row,{'Source':r.source,'Frame':r.frame || 'NeXus event1','Native':r.width+' × '+r.height+' · '+r.bits+' bit',
      'Calibration':r.calibration,'X, Y nm/px':r.pitch.join(', '),'File SHA-256':r.file_sha256,
      'Array SHA-256':r.array.split('-')[0], 'Drawing':r.drawing_source || 'Unavailable',
      'Line x,y → x,y':state.views[name]?.line?.join(', ') || 'None'})
  }
}

function relationship() {
  const body = panel('View correspondence')
  const match = repeat()
  if (manifest.origin.startsWith('https:') && state.pair.includes('T11') && state.pair.includes('T17')) {
    el('h3','Estimated T17 footprint on T11',body)
    const field = records.T11
    const ratio = records.T17.pitch[0] / field.pitch[0]
    // Exploratory raw-image correlation of the pinned lung fields, in T11 pixels.
    const left = 1220, top = 312
    const width = records.T17.width * ratio
    const fraction = (field.width-left) / width
    const figure = el('div','',body)
    figure.className = 'footprint'
    const img = el('img','',figure)
    img.alt = 'Raw T11 with the approximate common area outlined'
    img.src = tileUrl(key,field)
    const outline = el('span','T17',figure)
    Object.assign(outline.style,{left:left/field.width*100+'%', top:top/field.height*100+'%',
      height:width/field.height*100+'%'})
    el('p','About '+Math.round(100*fraction)+'% of T17 falls inside T11 under a rough scale and translation fit. Local boundary agreement is unverified. Linked navigation is disabled.',body)
    metadata(body,{'T17 origin':'x 1220, y 312 in T11 pixels','Scale':ratio.toFixed(5),
      'Method':'Exploratory correlation of band-pass filtered raw images'})
  } else if (match) {
    const from = records[match.source], to = records[match.target]
    const view = state.views[from.name]
    const x = view.x + match.add_col_px, y = view.y + match.add_row_px
    const inside = x >= 0 && x < to.width && y >= 0 && y < to.height
    el('p',from.name+' → '+to.name+' · Fixed repeat translation from the NOMAD manifest. Use for navigation.',body)
    metadata(body,{'Source centre':[view.x,view.y].map(Math.round).join(', '),
      'Offset x, y':[match.add_col_px,match.add_row_px].join(', '),
      'Target centre':inside ? [x,y].map(Math.round).join(', ') : 'Outside overlap'})
    if (inside) el('button','Open corresponding centre',body).onclick = () => {
      Object.assign(state.views[to.name],{x,y,zoom:view.zoom,initialized:true})
      state.active = to.name
      layout()
      changed()
      $('panel').close()
    }
  } else {
    el('p','The displayed views have independent native coordinates. A missing registration prevents linked navigation.',body)
  }
  if (manifest.repeats.length) {
    el('h3','Open a same-scale repeat',body)
    for (const t of manifest.repeats) {
      el('button',t.source+' ↔ '+t.target,body).onclick = () => {
        state.pair = [t.source,t.target]
        state.active = t.source
        layout()
        changed()
        $('panel').close()
      }
    }
  }
  el('p','Serial neighbours show different planes. A shared sample label cannot establish a TEM–SEM location.',body)
  el('button','Inspect calibration and sources',body).onclick = validation
}

function display() {
  const viewer = active()
  const body = panel('Display · '+viewer.record.name)
  const inputs = []
  for (const property of ['brightness','contrast']) {
    const label = el('label',property[0].toUpperCase()+property.slice(1)+' ',body)
    const value = el('output','',label)
    const input = el('input','',label)
    Object.assign(input,{type:'range',min:25,max:property === 'contrast'?400:300,value:viewer.view[property]*100})
    value.textContent = input.value+'%'
    input.oninput = () => {
      value.textContent = input.value+'%'
      state.raw = false
      viewer.view[property] = input.value/100
      changed()
    }
    inputs.push(input)
  }
  el('button','Reset display',body).onclick = () => inputs.forEach(input => {
    input.value = 100
    input.oninput()
  })
  el('p','Raw pixels and profiles stay at native intensity.',body)
}

function step(delta) {
  const name = planes[planes.indexOf(state.plane)+delta]
  if (name) choose(state.plane,name)
}

$('prev').onclick = () => step(-1)
$('next').onclick = () => step(1)
$('validate').onclick = validation
$('relation').onclick = relationship
$('history').onclick = historyPanel
$('import').onclick = $('start').onclick = upload
$('display').onclick = display
$('edit').onclick = () => $('question').select()
$('question').oninput = event => { state.question = event.target.value; changed() }
$('notes').onclick = () => {
  const body = panel('Investigation notes')
  const area = el('textarea','',body)
  Object.assign(area,{value:state.notes,rows:9,maxLength:4000,placeholder:'Record observations and unresolved questions'})
  area.oninput = () => { state.notes = area.value; changed() }
  area.focus()
  el('p','Notes are included in the next saved revision.',body)
}
$('save').onclick = save
$('export').onclick = () => location.assign(url('/revision/'+revision+'?export'))
$('raw').onclick = () => {
  state.raw = !state.raw
  if (state.raw) drawing = false
  changed()
}
$('drawing').onclick = () => {
  state.overlay = state.raw || !state.overlay
  state.raw = false
  changed()
  if (state.overlay) notify('Reference drawings · '+names().filter(n => records[n].drawing).join(', '))
}
$('fit').onclick = () => { active().fit(); changed() }
$('native').onclick = () => active().zoom(1/devicePixelRatio)
$('in').onclick = () => active().zoom(active().view.zoom*1.4)
$('out').onclick = () => active().zoom(active().view.zoom/1.4)
$('pan').onclick = () => { drawing = false; controls() }
$('line').onclick = () => {
  drawing = true
  if (state.raw) $('raw').click()
  controls()
}
$('clear').onclick = () => setLine(state.active,null)
$('undo').onclick = () => {
  const item = undo.pop()
  setLine(item.name,item.line,false)
  if (item.example) {
    state.views[item.name].example = true
    changed()
    refreshProfiles()
  }
}
for (const button of $('layouts').children) button.onclick = () => {
  single = button.dataset.mode === 'single'
  layout()
  changed()
}
mobile.onchange = () => { if (state) layout() }
window.addEventListener('keydown', event => {
  if (!state || $('panel').open || event.ctrlKey || event.metaKey || event.altKey ||
      event.target.matches('input,textarea,select')) return
  const id = {ArrowLeft:'prev',ArrowRight:'next',v:'pan',l:'line',d:'drawing',r:'raw',f:'fit','+':'in','-':'out'}[event.key]
  if (id) { event.preventDefault(); $(id).click() }
})

async function open() {
  const collections = await api('/api/collections')
  $('empty').hidden = !!collections.length
  $('history').disabled = $('validate').disabled = !collections.length
  if (!collections.length) return
  key = params.get('collection') || localStorage.nomadCollection || collections[0].id
  if (!collections.some(c => c.id === key)) {
    if (params.has('collection')) throw Error('Collection unavailable. Open the workspace home page to choose another collection.')
    key = collections[0].id
  }
  localStorage.nomadCollection = key
  for (const c of collections) $('collections').add(new Option(c.title,c.id))
  $('collections').value = key
  $('collections').onchange = () => location.assign('/?collection='+$('collections').value)
  const data = await snapshot()
  manifest = data.manifest
  records = Object.fromEntries(manifest.records.map(r => [r.name,r]))
  planes = manifest.records.filter(r => r.kind === 'SBF-SEM').map(r => r.name)
  fields = manifest.records.filter(r => r.kind !== 'SBF-SEM').map(r => r.name)
  base = data.history[0]?.revision || 0
  revision = Number(params.get('revision')) || base
  draftKey = 'nomad.draft.'+key
  const local = JSON.parse(localStorage.getItem(draftKey))
  const draft = local && (!data.draft || local.stamp >= data.draft.stamp) ? local : data.draft
  if (draft && !params.has('revision')) {
    state = draft.state
    base = draft.base
    stamp = draft.stamp
    dirty = true
  } else if (revision) {
    state = (await api(url('/revision/'+revision))).state
  } else state = initial()
  single = Boolean(state.single)
  $('question').value = state.question
  $('relation').append(document.createTextNode(''))
  $('empty').hidden = true
  document.querySelector('main').hidden = false
  layout()
  status(dirty ? 'Draft restored' : '')
}
open().catch(error => {
  $('message').hidden = false
  $('message').textContent = error.message
})
