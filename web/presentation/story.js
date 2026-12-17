import { volume } from './volume.js'

const $ = (selector) => document.querySelector(selector)
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)')
const chapters = [
  [
    'Introduction',
    0,
    'Human lung · Electron microscopy',
    'Tracing the <br>basement <br><em>membrane</em>',
    'The basement membrane is a thin sheet of extracellular matrix. In a transmission electron micrograph, we see a two-dimensional profile of that sheet.'
  ],
  [
    'TEM imaging',
    8,
    'Transmission electron microscopy',
    'A sheet <br>in <em>section</em>',
    'The mint drawing locates the basal lamina, the part of the basement membrane we want to segment. To find its physical edges, we need to examine the original pixels.'
  ],
  ['Segmentation', 18, 'Automated segmentation'],
  [
    'Serial imaging',
    38,
    'Serial block-face SEM',
    'Following <br>the <em>surface</em>',
    'At a different site in the lung, a scanning electron microscope images successive faces of a tissue block. We track the contour drawn on face 0031 through six earlier images to estimate a surface.'
  ],
  [
    'Virtual section',
    49,
    'Computational sectioning',
    'A virtual <br><em>section</em>',
    'Tilt the gold plane through the reconstructed sheet. The line where they meet shows how the same surface can produce different two-dimensional profiles.'
  ]
]
const challenges = [
  [
    'Curvature',
    'bend',
    'A sharp <br><em>bend</em>',
    'A segmentation algorithm can take a shortcut across a fold. The trace may stay connected while losing the curvature of the basal lamina.',
    45,
    54
  ],
  [
    'Weak contrast',
    'contrast',
    'A fading <br><em>boundary</em>',
    'As contrast falls, the basal lamina blends into the surrounding tissue. An algorithm may drop a stretch of the band or misplace its edges.',
    61,
    76
  ],
  [
    'Nearby boundaries',
    'adjacent',
    'Competing <br><em>boundaries</em>',
    'A nearby cell border can look like the basal lamina. A trace that switches to it can look continuous while following the wrong structure.',
    60,
    41
  ],
  [
    'Apparent gap',
    'gap',
    'A genuine <br><em>opening?</em>',
    'Weak contrast, an oblique cut or a real aperture can all leave a gap in the trace. Filling it automatically could hide an opening.',
    62,
    58
  ]
]
let chapter = -1,
  example = -1,
  elapsed = 0,
  playing = false,
  drawn = true,
  value = 31
let study,
  renderVolume,
  lastFrame,
  idle = 0,
  reveal = 0,
  single = false
const faces = []
const duration = 60
const frames = new Map()
const mic = $('#tem')
const plate = mic.getContext('2d')
const overlay = document.createElement('canvas')
const mask = overlay.getContext('2d', { willReadFrequently: true })
const buttons = chapters.map(([name, start], i) => {
  const button = document.createElement('button')
  button.innerHTML = '<span>0' + (i + 1) + '</span>' + name
  button.setAttribute('aria-label', name)
  button.onclick = () => seek(start)
  $('nav').append(button)
  return button
})
const options = challenges.map(([name], i) => {
  const button = document.createElement('button')
  button.textContent = name
  button.onclick = () => seek(chapters[2][1] + 5 * i)
  $('#choices').append(button)
  return button
})

function animate(element) {
  if (!reduceMotion.matches)
    element.animate(
      [
        { opacity: 0.2, transform: 'translateY(8px)' },
        { opacity: 1, transform: 'none' }
      ],
      { duration: 460, easing: 'ease-out' }
    )
}

function showFace() {
  const i = 31 - value
  const label = i ? 'Estimated contour' : 'Drawing centre'
  $('#field').textContent = 'SBF-SEM · 00' + value + (drawn ? ' · ' + label : '')
  $('#scale').textContent = '1 µm'
  $('#scale').style.width = 100000 / (7 * 1024) + '%'
  $('#spot').hidden = true
  mic.width = 1024
  mic.height = 960
  mic.setAttribute('aria-label', $('#field').textContent)
  plate.drawImage(faces[i], 0, 0)
  if (drawn) {
    plate.beginPath()
    for (const [x, y] of study.traces[i]) plate.lineTo(x, y)
    plate.strokeStyle = '#55ffcf'
    plate.lineWidth = 6
    plate.stroke()
  }
}

function setImage() {
  const key = example < 0 ? 'field' : challenges[example][1]
  const {
    pitch,
    field,
    crop: [, , w, h]
  } = study.tem[key]
  const [image, drawing] = frames.get(key)
  mic.width = overlay.width = w
  mic.height = overlay.height = h
  mic.setAttribute('aria-label', 'TEM ' + field + (example >= 0 ? ' · ' + challenges[example][0] : ''))
  $('#field').textContent = 'TEM · ' + field
  const nm = pitch * w > 5000 ? 1000 : 500
  $('#scale').textContent = nm === 1000 ? '1 µm' : '500 nm'
  $('#scale').style.width = (nm * 100) / (pitch * w) + '%'
  $('#spot').hidden = example < 0
  if (example >= 0) {
    $('#spot').style.left = challenges[example][4] + '%'
    $('#spot').style.top = challenges[example][5] + '%'
  }
  mask.drawImage(drawing, 0, 0)
  const pixels = mask.getImageData(0, 0, w, h)
  for (let i = 0; i < pixels.data.length; i += 4) {
    pixels.data[i + 3] = pixels.data[i] ? 182 : 0
    pixels.data[i] = 20
    pixels.data[i + 1] = 255
    pixels.data[i + 2] = 192
  }
  mask.putImageData(pixels, 0, 0)
  reveal = reduceMotion.matches ? 1 : 0
  plate.drawImage(image, 0, 0)
  animate($('#plate'))
}
function paint() {
  if (single) return showFace()
  const key = example < 0 ? 'field' : challenges[example][1]
  plate.drawImage(frames.get(key)[0], 0, 0)
  if (drawn && reveal > 0) {
    const width = mic.width * reveal
    plate.drawImage(overlay, 0, 0, width, mic.height, 0, 0, width, mic.height)
  }
  $('#spot').hidden = example < 0 || !drawn
}
function controls() {
  $('#playback span').textContent = playing
    ? 'Pause'
    : elapsed === duration
      ? 'Replay'
      : elapsed
        ? 'Resume'
        : 'Play story'
  $('#playback use').setAttribute('href', playing ? '#pause' : elapsed === duration ? '#reset' : '#play')
  $('#annotation span').textContent = (drawn ? 'Hide ' : 'Show ') + (single ? 'contour' : 'drawing')
  $('#annotation').setAttribute('aria-pressed', drawn)
  $('#prev').disabled = chapter === 0
  $('#forward').disabled = chapter === 4
}
function pause() {
  playing = false
  controls()
}
function seek(seconds) {
  pause()
  elapsed = seconds
  update()
  if (seconds === 38) slider(31)
  if (seconds === 49) slider(20)
}
function toggle() {
  if (elapsed === duration) seek(0)
  playing = !playing
  controls()
}
function slider(n) {
  const changed = n !== value
  value = n
  $('#slider input').value = n
  $('#slider output').textContent = chapter === 3 ? '00' + n : n + '°'
  if (chapter === 3) $('#lamina').textContent = n === 31 ? 'Drawn contour' : 'Estimated contour'
  if (changed && single && study) showFace()
}
function mode(useFace) {
  single = useFace
  const flat = single || chapter === 1 || chapter === 2
  $('#micrograph').hidden = $('#annotation').hidden = !flat
  $('#scene').hidden = $('#rotate').hidden = flat
  $('#plate').classList.toggle('serial', single)
  $('#modes').hidden = chapter !== 3
  $('#modes button:first-child').setAttribute('aria-pressed', !single)
  $('#modes button:last-child').setAttribute('aria-pressed', single)
  if (single && study) showFace()
  controls()
}
function update() {
  const index = chapters.findLastIndex(([, start]) => elapsed >= start)
  const target = index === 2 ? Math.min(3, Math.floor((elapsed - 18) / 5)) : -1
  if (chapter !== index || target !== example) {
    const changed = chapter !== index
    chapter = index
    example = target
    const micro = index === 1 || index === 2
    const [, , kicker, title, copy] = chapters[index]
    $('#kicker').textContent = kicker
    $('h1').innerHTML = index === 2 ? challenges[target][2] : title
    $('#description').textContent = index === 2 ? challenges[target][3] : copy
    $('#choices').hidden = index !== 2
    options.forEach((option, i) => option.setAttribute('aria-pressed', i === example))
    buttons.forEach((button, i) => {
      if (i === chapter) button.setAttribute('aria-current', 'step')
      else button.removeAttribute('aria-current')
    })
    if (changed) drawn = true
    mode(false)
    $('#profile').hidden = index !== 4
    $('#lamina').hidden = $('#stack').hidden = index === 4
    $('#leaders').toggleAttribute('hidden', index === 4)
    $('#stack').textContent = index === 3 ? 'Expanded depth' : 'SBF-SEM stack'
    $('#slider').hidden = index < 3
    if (index === 0) $('#lamina').textContent = 'Basal lamina'
    if (index >= 3) {
      $('#slider span').textContent = index === 3 ? 'Face' : 'Tilt'
      const input = $('#slider input')
      input.min = index === 3 ? 25 : -40
      input.max = index === 3 ? 31 : 40
      slider(index === 3 ? 31 : 20)
    }
    if (micro && study) {
      setImage()
      paint()
    }
    animate($('#narrative'))
    if (changed && !micro && !(playing && index === 4)) animate($('#scene'))
    controls()
  }
  if (playing && chapter === 3) slider(31 - Math.min(6, Math.floor(((elapsed - 38) * 7) / 11)))
  if (playing && chapter === 4) slider(Math.round(37 * Math.cos(((elapsed - 49) * Math.PI) / 10)))
  $('#elapsed').textContent =
    Math.floor(elapsed / 60) + ':' + String(Math.floor(elapsed % 60)).padStart(2, '0')
  buttons.forEach((button, i) => {
    const end = chapters[i + 1]?.[1] ?? duration
    const progress = (elapsed - chapters[i][1]) / (end - chapters[i][1])
    button.style.setProperty('--progress', Math.min(1, Math.max(i === chapter ? 0.06 : 0, progress)))
  })
}

function tick(now) {
  const delta = lastFrame ? (now - lastFrame) / 1000 : 0
  lastFrame = now
  if (playing) {
    elapsed = Math.min(duration, elapsed + delta)
    update()
    if (elapsed === duration) pause()
  }
  if (chapter === 1 || chapter === 2) {
    if (reveal < 1) {
      reveal = Math.min(1, reveal + delta * 0.8)
      paint()
    }
  } else if (!single) {
    const moving = !reduceMotion.matches && (playing || (chapter === 0 && !elapsed))
    if (moving) idle += delta
    renderVolume?.(chapter, value, idle, moving, playing && moving ? elapsed : duration)
  }
  requestAnimationFrame(tick)
}

$('#playback').onclick = toggle
$('#prev').onclick = () => seek(chapters[chapter - 1][1])
$('#forward').onclick = () => seek(chapters[chapter + 1][1])
$('#slider input').oninput = (e) => {
  pause()
  slider(Number(e.target.value))
}
$('#modes button:first-child').onclick = () => {
  pause()
  mode(false)
}
$('#modes button:last-child').onclick = () => {
  pause()
  mode(true)
}
$('#annotation').onclick = () => {
  pause()
  drawn = !drawn
  reveal = 1
  if (study) paint()
  controls()
}
$('#source').onclick = () => {
  pause()
  $('dialog').showModal()
}
$('#dismiss').onclick = () => $('dialog').close()
$('#fullscreen').hidden = !document.fullscreenEnabled
$('#fullscreen').onclick = () =>
  document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
document.onfullscreenchange = () => {
  $('#fullscreen use').setAttribute('href', document.fullscreenElement ? '#shrink' : '#expand')
  $('#fullscreen').setAttribute(
    'aria-label',
    document.fullscreenElement ? 'Exit full screen' : 'Enter full screen'
  )
}
document.onkeydown = (e) => {
  if ($('dialog').open || e.target.matches('input') || e.ctrlKey || e.metaKey || e.altKey) return
  if (e.key === 'ArrowRight') $('#forward').click()
  if (e.key === 'ArrowLeft') $('#prev').click()
  if (e.key === 'f') $('#fullscreen').click()
  if (e.code === 'Space' && !e.target.matches('button,a')) {
    e.preventDefault()
    toggle()
  }
}
document.onvisibilitychange = () => {
  lastFrame = null
  if (document.hidden) pause()
}

async function init() {
  update()
  async function load(key) {
    const image = new Image()
    image.src = window.embeddedStudy?.images[key] ?? '/presentation/data/' + key + '.png'
    await image.decode()
    return image
  }
  const data = window.embeddedStudy?.data ?? (await (await fetch('/presentation/data/study.json')).json())
  await Promise.all([
    ...data.traces.map(async (_, i) => {
      faces[i] = await load(31 - i)
    }),
    ...Object.keys(data.tem).map(async (name) => {
      frames.set(name, await Promise.all([load(name), load(name + '-mask')]))
    })
  ])
  study = data
  try {
    renderVolume = volume(data.traces, faces, pause)
  } catch (error) {
    console.error(error)
    $('#scene').append($('#message'))
    $('#message').textContent = 'The 3D view needs WebGL 2. TEM images and single faces remain available.'
  }
  if (chapter === 1 || chapter === 2) {
    setImage()
    paint()
  }
  if (single) showFace()
  $('#message').hidden = !!renderVolume
  requestAnimationFrame(tick)
}
init().catch((error) => {
  $('#message').textContent = 'Could not load the reference images. Reload to try again.'
  console.error(error)
})
