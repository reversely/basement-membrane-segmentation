import { volume } from './volume.js'

const $ = (selector) => document.querySelector(selector)
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)')
const chapters = [
  [
    'Introduction',
    'Tracing the basement membrane',
    'When researchers examine a basement membrane under a transmission electron microscope, they see a two-dimensional view of a three-dimensional structure.'
  ],
  [
    'TEM',
    'Basal lamina in a TEM image',
    'The drawing shows where the basal lamina runs through this section of human lung tissue. To find its edges, researchers examine changes in contrast across the band.'
  ],
  ['Segmentation', 'Segmentation challenges'],
  [
    'SBF-SEM',
    'Serial block-face electron microscopy',
    'At a different site in the lung, we can follow the basal lamina through seven successive images. We start with the drawing on face 0031 and estimate its course in the six earlier images.'
  ],
  [
    'Virtual sectioning',
    'Virtual sectioning',
    'We reconstruct a local surface from the seven contours. Tilt the cutting plane to see how the same surface appears in two dimensions at different angles.'
  ]
]
// Focus positions are fractions of the verified TEM crops.
const challenges = [
  ['bend', 'Curvature', 'A trace can cut across a bend and miss part of the membrane.', 0.45, 0.54],
  ['contrast', 'Weak contrast', 'The algorithm can lose track of the membrane as it fades.', 0.61, 0.76],
  ['adjacent', 'Nearby boundaries', 'The trace can switch to a neighbouring cell boundary.', 0.60, 0.41],
  ['gap', 'Apparent gap', 'A gap in the trace alone cannot confirm a genuine opening.', 0.62, 0.58]
]
const sections = ['introduction', 'tem', 'segmentation', 'sbf-sem', 'virtual-section']

let chapter = 0, drawn = true, single = false, value = 31
let study, renderVolume, start, request
const faces = []
const frames = new Map()
const mic = $('#tem')
const plate = mic.getContext('2d')
const buttons = chapters.map(([name], i) => {
  const button = document.createElement('button')
  button.textContent = name
  button.onclick = () => showChapter(i)
  $('nav').append(button)
  return button
})

const examples = challenges.map(([key, name, note, x, y]) => {
  const figure = document.createElement('figure')
  figure.innerHTML = `<div class="crop"><canvas></canvas><span class="field"></span><span class="scale"></span></div>
    <figcaption><strong></strong><span></span></figcaption>`
  figure.querySelector('strong').textContent = name
  figure.querySelector('figcaption span').textContent = note
  $('#examples').append(figure)
  return { key, name, x, y, figure, canvas: figure.querySelector('canvas') }
})

async function load(key) {
  const image = new Image()
  image.src = window.embeddedStudy?.images[key] ?? '/presentation/data/' + key + '.png'
  await image.decode()
  return image
}

async function prepareTEM(key) {
  const [image, drawing] = await Promise.all([load(key), load(key + '-mask')])
  const overlay = document.createElement('canvas')
  overlay.width = drawing.width
  overlay.height = drawing.height
  const mask = overlay.getContext('2d')
  mask.drawImage(drawing, 0, 0)
  const pixels = mask.getImageData(0, 0, drawing.width, drawing.height)
  for (let i = 0; i < pixels.data.length; i += 4) {
    pixels.data[i + 3] = pixels.data[i] ? 182 : 0
    pixels.data[i] = 20
    pixels.data[i + 1] = 255
    pixels.data[i + 2] = 192
  }
  mask.putImageData(pixels, 0, 0)
  frames.set(key, { image, overlay })
}

function scaleBar(element, widthNm) {
  const compact = element.parentElement.clientWidth < 320
  const nm = widthNm > (compact ? 2000 : 5000) ? 1000 : 500
  element.textContent = nm === 1000 ? '1 µm' : nm + ' nm'
  element.style.width = (nm * 100) / widthNm + '%'
}

// Fit each panel without stretching the image. Both layers and the scale bar
// use the same native-pixel window, including after a resize or full screen.
function drawExamples() {
  if (!study || chapter !== 2) return
  for (const { key, name, x, y, figure, canvas } of examples) {
    const { field, pitch } = study.tem[key]
    const { image, overlay } = frames.get(key)
    const ratio = canvas.clientWidth / canvas.clientHeight
    if (!Number.isFinite(ratio) || !ratio) continue
    const w = Math.min(image.width, Math.round(image.height * ratio))
    const h = Math.min(image.height, Math.round(image.width / ratio))
    const left = Math.round(Math.max(0, Math.min(image.width - w, image.width * x - w / 2)))
    const top = Math.round(Math.max(0, Math.min(image.height - h, image.height * y - h / 2)))
    canvas.width = w
    canvas.height = h
    const ctx = canvas.getContext('2d')
    ctx.drawImage(image, -left, -top)
    if (drawn) ctx.drawImage(overlay, -left, -top)
    canvas.setAttribute('aria-label', name + ' in TEM ' + field)
    figure.querySelector('.field').textContent = 'TEM ' + field
    scaleBar(figure.querySelector('.scale'), w * pitch)
  }
}
const resize = new ResizeObserver(drawExamples)
for (const { canvas } of examples) resize.observe(canvas)

function drawImage() {
  if (!study) return
  if (chapter === 2) return drawExamples()
  if (!single && chapter !== 1) return
  const index = 31 - value
  const { field, pitch } = study.tem.field
  const { image, overlay } = frames.get('field')
  const source = single ? faces[index] : image
  mic.width = source.width
  mic.height = source.height
  let label = 'TEM ' + field
  if (single) {
    label = 'SBF-SEM 00' + value
    if (drawn) label += index ? ' (estimated contour)' : ' (drawing centre)'
  }
  $('#field').textContent = label
  mic.setAttribute('aria-label', label)
  scaleBar($('#scale'), mic.width * (single ? 7 : pitch))
  plate.drawImage(source, 0, 0)
  if (!drawn) return
  if (!single) return plate.drawImage(overlay, 0, 0)
  plate.beginPath()
  for (const [x, y] of study.traces[index]) plate.lineTo(x, y)
  plate.strokeStyle = '#55ffcf'
  plate.lineWidth = 6
  plate.stroke()
}

function toggleDrawing() {
  drawn = !drawn
  updateDrawing()
}
function updateDrawing() {
  const action = drawn ? 'Hide ' : 'Show '
  $('#annotation').textContent = action + (single ? 'contour' : 'drawing')
  $('#drawings').textContent = action + 'drawings'
  drawImage()
}

function slider(n) {
  value = n
  $('#slider input').value = n
  $('#slider output').textContent = chapter === 3 ? '00' + n : n + '°'
  if (chapter === 3) $('#lamina').textContent = n === 31 ? 'Drawn contour' : 'Estimated contour'
  if (single) drawImage()
}

function mode(useFace) {
  single = useFace
  const flat = single || chapter === 1
  $('#micrograph').hidden = $('#annotation').hidden = !flat
  $('#scene').hidden = $('#rotate').hidden = flat || chapter === 2
  $('#plate').classList.toggle('serial', single)
  $('#modes').hidden = chapter !== 3
  $('#modes button:first-child').setAttribute('aria-pressed', !single)
  $('#modes button:last-child').setAttribute('aria-pressed', single)
  updateDrawing()
  invalidate()
}

function showChapter(index) {
  chapter = index
  const hash = '#' + sections[index]
  if (location.hash !== hash && (index || location.hash)) history.replaceState(null, '', hash)
  const [, title, copy] = chapters[index]
  const grid = index === 2
  $('main').classList.toggle('comparison', grid)
  $('h1').textContent = title
  $('#description').hidden = grid
  $('#description').textContent = copy ?? ''
  $('#examples').hidden = $('#drawings').hidden = !grid
  $('#visual').hidden = grid
  buttons.forEach((button, i) => {
    if (i === chapter) button.setAttribute('aria-current', 'step')
    else button.removeAttribute('aria-current')
  })
  $('#prev').disabled = index === 0
  $('#forward').disabled = index === chapters.length - 1
  $('#profile').hidden = index !== 4
  $('#lamina').hidden = $('#stack').hidden = index === 4
  $('#leaders').toggleAttribute('hidden', index === 4)
  $('#stack').textContent = index === 3 ? 'Expanded depth' : 'SBF-SEM stack'
  $('#slider').hidden = index < 3
  if (index === 0) $('#lamina').textContent = 'Basal lamina'
  drawn = true
  mode(false)
  if (index >= 3) {
    const input = $('#slider input')
    $('#slider span').textContent = index === 3 ? 'Block face' : 'Section angle'
    input.min = index === 3 ? 25 : -40
    input.max = index === 3 ? 31 : 40
    slider(index === 3 ? 31 : 20)
  }
  start = performance.now()
}

// Only animate the model as the section opens. Navigation stays manual.
function draw(now) {
  const t = reduceMotion.matches ? 4 : Math.min(4, (now - start) / 1000)
  if (!$('#scene').hidden) renderVolume(chapter, value, t)
  request = t < 4 && !$('#scene').hidden ? requestAnimationFrame(draw) : null
}
function invalidate() {
  if (renderVolume && !request && !$('#scene').hidden) request = requestAnimationFrame(draw)
}

$('#prev').onclick = () => showChapter(chapter - 1)
$('#forward').onclick = () => showChapter(chapter + 1)
$('#slider input').oninput = (e) => {
  slider(Number(e.target.value))
  invalidate()
}
$('#modes button:first-child').onclick = () => mode(false)
$('#modes button:last-child').onclick = () => mode(true)
$('#annotation').onclick = $('#drawings').onclick = toggleDrawing
$('#source').onclick = () => $('dialog').showModal()
$('#dismiss').onclick = () => $('dialog').close()
$('#fullscreen').hidden = !document.fullscreenEnabled
$('#fullscreen').onclick = () =>
  document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
document.onfullscreenchange = () => {
  $('#fullscreen').textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'
}
document.onkeydown = (e) => {
  if ($('dialog').open || e.target.matches('input') || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.key === 'ArrowRight') $('#forward').click()
  if (e.key === 'ArrowLeft') $('#prev').click()
  if (e.key === 'f') $('#fullscreen').click()
}

function openSection() {
  showChapter(Math.max(0, sections.indexOf(location.hash.slice(1))))
}
window.addEventListener('hashchange', openSection)

async function init() {
  openSection()
  const data = window.embeddedStudy?.data ?? (await (await fetch('/presentation/data/study.json')).json())
  await Promise.all([
    ...data.traces.map(async (_, i) => { faces[i] = await load(31 - i) }),
    ...Object.keys(data.tem).map(prepareTEM)
  ])
  study = data
  drawImage()
  try {
    renderVolume = volume(data.traces, faces, invalidate)
    $('#message').hidden = true
    start = performance.now()
    invalidate()
  } catch (error) {
    console.error(error)
    $('#scene').append($('#message'))
    $('#message').textContent = 'The 3D view needs WebGL 2. TEM images and single faces remain available.'
  }
}
init().catch((error) => {
  $('#message').textContent = 'Could not load the reference images. Reload to try again.'
  console.error(error)
})
