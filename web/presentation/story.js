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
    'At a different site in the lung, we start with the drawing on face 0031 and estimate the contour in six earlier images. Move the slider to compare each face with its position in the stack.'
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

let chapter = 0, drawn = true, value = 31
let study, renderVolume, start, request, traceStart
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

// Reveal supplied pixels in connected order. A first flood finds an end
// of each stroke, a second orders its pixels without crossing unmarked gaps.
function drawingSteps(data, width, height) {
  const stride = width + 2
  const marked = new Uint8Array(stride * (height + 2))
  const offsets = [-stride-1, -stride, 1-stride, -1, 1, stride-1, stride, stride+1]
  let count = 0
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (data[4 * (y * width + x)]) {
        marked[(y + 1) * stride + x + 1] = 1
        count++
      }
    }
  }
  const queue = new Uint32Array(count)
  function walk(seed, from, to) {
    let end = 1
    queue[0] = seed
    marked[seed] = to
    for (let i = 0; i < end; i++) {
      for (const offset of offsets) {
        const p = queue[i] + offset
        if (marked[p] !== from) continue
        marked[p] = to
        queue[end++] = p
      }
    }
    return end
  }
  const steps = Array.from({ length: 96 }, () => [])
  for (let p = 0; p < marked.length; p++) {
    if (marked[p] !== 1) continue
    const tip = queue[walk(p, 1, 2) - 1]
    const length = walk(tip, 2, 0)
    for (let i = 0; i < length; i++) {
      const y = Math.floor(queue[i] / stride) - 1
      const x = queue[i] % stride - 1
      steps[Math.floor(i * steps.length / length)].push(4 * (y * width + x))
    }
  }
  return steps
}

async function prepareTEM(key) {
  const [image, drawing] = await Promise.all([load(key), load(key + '-mask')])
  const overlay = document.createElement('canvas')
  overlay.width = drawing.width
  overlay.height = drawing.height
  const mask = overlay.getContext('2d')
  mask.drawImage(drawing, 0, 0)
  const pixels = mask.getImageData(0, 0, drawing.width, drawing.height)
  const steps = drawingSteps(pixels.data, drawing.width, drawing.height)
  let painted = -1
  function reveal(progress) {
    const end = Math.ceil(steps.length * progress)
    if (painted === end) return
    if (painted < 0 || end < painted) {
      pixels.data.fill(0)
      painted = 0
    }
    while (painted < end) {
      for (const i of steps[painted++]) {
        pixels.data[i] = 20
        pixels.data[i + 1] = 255
        pixels.data[i + 2] = 192
        pixels.data[i + 3] = 182
      }
    }
    mask.putImageData(pixels, 0, 0)
  }
  frames.set(key, { image, overlay, reveal })
}

function scaleBar(element, widthNm) {
  const compact = element.parentElement.clientWidth < 320
  const nm = widthNm > (compact ? 2000 : 5000) ? 1000 : 500
  element.textContent = nm === 1000 ? '1 µm' : nm + ' nm'
  element.style.width = (nm * 100) / widthNm + '%'
}

// Fit each panel without stretching the image. Both layers and the scale bar
// use the same native-pixel window, including after a resize or full screen.
function drawExamples(progress) {
  if (!study || chapter !== 2) return
  for (const { key, name, x, y, figure, canvas } of examples) {
    const { field, pitch } = study.tem[key]
    const { image, overlay, reveal } = frames.get(key)
    const ratio = canvas.clientWidth / canvas.clientHeight
    if (!Number.isFinite(ratio) || !ratio) continue
    const w = Math.min(image.width, Math.round(image.height * ratio))
    const h = Math.min(image.height, Math.round(image.width / ratio))
    const left = Math.round(Math.max(0, Math.min(image.width - w, image.width * x - w / 2)))
    const top = Math.round(Math.max(0, Math.min(image.height - h, image.height * y - h / 2)))
    if (canvas.width !== w) canvas.width = w
    if (canvas.height !== h) canvas.height = h
    const ctx = canvas.getContext('2d')
    ctx.drawImage(image, -left, -top)
    if (drawn) {
      reveal(progress)
      ctx.drawImage(overlay, -left, -top)
    }
    canvas.setAttribute('aria-label', name + ' in TEM ' + field)
    figure.querySelector('.field').textContent = 'TEM ' + field
    scaleBar(figure.querySelector('.scale'), w * pitch)
  }
}
const resize = new ResizeObserver(() => { if (chapter === 2) invalidate() })
for (const { canvas } of examples) resize.observe(canvas)

function drawImage(progress) {
  if (!study) return
  if (chapter === 2) return drawExamples(progress)
  const single = chapter === 3
  if (!single && chapter !== 1) return
  const index = 31 - value
  const { field, pitch } = study.tem.field
  const { image, overlay, reveal } = frames.get('field')
  const source = single ? faces[index] : image
  if (mic.width !== source.width) mic.width = source.width
  if (mic.height !== source.height) mic.height = source.height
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
  if (!single) {
    reveal(progress)
    return plate.drawImage(overlay, 0, 0)
  }
  const trace = study.traces[index]
  plate.beginPath()
  for (let i = 0; i < progress * trace.length; i++) plate.lineTo(...trace[i])
  plate.strokeStyle = '#55ffcf'
  plate.lineWidth = 6
  plate.stroke()
}

function toggleDrawing() {
  drawn = !drawn
  traceStart = performance.now()
  if (!drawn) drawImage(0)
  updateDrawing()
}
function updateDrawing() {
  const action = drawn ? 'Hide ' : 'Show '
  $('#annotation').textContent = action + (chapter === 3 ? 'contours' : 'drawing')
  $('#drawings').textContent = action + 'drawings'
  invalidate()
}

function slider(n) {
  value = n
  $('#slider input').value = n
  $('#slider output').textContent = chapter === 3 ? '00' + n : n + '°'
  if (chapter === 3) {
    $('#faceTitle span').textContent = '00' + n + (n === 31 ? ' (drawn)' : ' (estimated)')
    $('#lamina').textContent = 'Face 00' + n
  }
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
  const serial = index === 3
  $('main').classList.toggle('serial', serial)
  $('#stackTitle').hidden = $('#faceTitle').hidden = !serial
  $('#micrograph').hidden = $('#annotation').hidden = index !== 1 && !serial
  $('#scene').hidden = $('#rotate').hidden = index === 1 || grid
  buttons.forEach((button, i) => {
    if (i === chapter) button.setAttribute('aria-current', 'step')
    else button.removeAttribute('aria-current')
  })
  $('#prev').disabled = index === 0
  $('#forward').disabled = index === chapters.length - 1
  $('#profile').hidden = index !== 4
  $('#lamina').hidden = index === 4
  $('#stack').hidden = index !== 0
  $('#leaders').toggleAttribute('hidden', index === 4)
  $('#slider').hidden = index < 3
  if (index === 0) $('#lamina').textContent = 'Basal lamina'
  drawn = true
  if (index >= 3) {
    const input = $('#slider input')
    $('#slider span').textContent = index === 3 ? 'Block face' : 'Section angle'
    input.min = index === 3 ? 25 : -40
    input.max = index === 3 ? 31 : 40
    slider(index === 3 ? 31 : 20)
  }
  start = traceStart = performance.now()
  updateDrawing()
}

// One pass on entry or when restoring the overlay. Scrubbing is immediate.
function draw(now) {
  const t = reduceMotion.matches ? 4 : Math.max(0, Math.min(4, (now - start) / 1000))
  const progress = reduceMotion.matches || !drawn ? 1 : Math.max(0, Math.min(1, (now - traceStart) / 1600))
  const model = renderVolume && !$('#scene').hidden
  if (model) renderVolume(chapter, value, t, drawn ? progress : 0)
  drawImage(progress)
  request = (model && t < 4) || progress < 1 ? requestAnimationFrame(draw) : null
}
function invalidate() {
  if (study && !request) request = requestAnimationFrame(draw)
}

$('#prev').onclick = () => showChapter(chapter - 1)
$('#forward').onclick = () => showChapter(chapter + 1)
$('#slider input').oninput = (e) => {
  traceStart = -Infinity
  slider(Number(e.target.value))
  invalidate()
}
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
  start = traceStart = performance.now()
  invalidate()
  try {
    renderVolume = volume(data.traces, faces, invalidate)
    $('#message').hidden = true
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
