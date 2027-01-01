// SPDX-License-Identifier: CC0-1.0
// Stylized roadside planting estimates. Local +u follows the road.

const TAU = 2 * Math.PI
const foliage = [
  [0x758a55, 0x4b623e],
  [0x68865e, 0x425e47],
  [0x84905e, 0x596643],
  [0x71916f, 0x486851],
  [0x7c8c66, 0x52664c],
]
const bark = [0x766450, 0x827360, 0x695e51]
const kinds = new Set(['shade', 'tree', 'palm', 'shrub', 'grass', 'verge'])

function variation(x, z, parentWayId, nodeId, version) {
  const key = `${x}/${z}/${parentWayId}/${nodeId}/${version}`
  let state = 2166136261
  for (let i = 0; i < key.length; i++) {
    state = Math.imul(state ^ key.charCodeAt(i), 16777619)
  }
  return () => {
    state = (state + 0x9e3779b9) | 0
    let bits = Math.imul(state ^ (state >>> 16), 0x21f0aaad)
    bits = Math.imul(bits ^ (bits >>> 15), 0x735a2d97)
    return ((bits ^ (bits >>> 15)) >>> 0) / 4294967296
  }
}

function drawGreen(batch, item, ground, distant) {
  const [kind, x, z, angleDegrees, parentWayId, nodeId, version] = item
  if (!kinds.has(kind)) return false

  const random = variation(x, z, parentWayId, nodeId, version)
  const angle = (angleDegrees % 360) * TAU / 360
  const east = Math.cos(angle)
  const south = Math.sin(angle)
  const grade = ground(x, z)
  const point = (u, v, h) => [x + u * east - v * south, grade + h, z + u * south + v * east]
  const color = Math.floor(random() * foliage.length)
  const phase = random() * TAU

  function stem(height, radius, lean) {
    const foot = []
    const tip = []
    for (let i = 0; i < 3; i++) {
      const q = phase + i * TAU / 3
      const u = radius * Math.cos(q)
      const v = radius * Math.sin(q)
      foot.push(point(u, v, 0))
      tip.push(point(lean + .56 * u, .56 * v, height))
    }
    for (let i = 0; i < 3; i++) {
      const j = (i + 1) % 3
      batch.tint(bark[(i + color) % bark.length])
      batch.quad(foot[i], tip[i], tip[j], foot[j])
    }
    batch.triangle(foot[0], foot[1], foot[2])
    batch.triangle(tip[2], tip[1], tip[0])
  }

  function crown(u, v, width, depth, low, mid, high, sides, tone, turn) {
    const top = point(u + .18 * width, v - .12 * depth, high)
    const bottom = point(u, v, low)
    const rim = []
    for (let i = 0; i < sides; i++) {
      const q = turn + i * TAU / sides
      const scale = .84 + .16 * random()
      const h = mid + .22 * (high - mid) * (random() - .5)
      rim.push(point(u + width * scale * Math.cos(q), v + depth * scale * Math.sin(q), h))
    }
    const [light, dark] = foliage[tone % foliage.length]
    batch.tint(light)
    for (let i = 0; i < sides; i++) batch.triangle(rim[i], top, rim[(i + 1) % sides])
    batch.tint(dark)
    for (let i = 0; i < sides; i++) batch.triangle(rim[i], rim[(i + 1) % sides], bottom)
  }

  if (kind === 'shade' || kind === 'tree') {
    const shade = kind === 'shade'
    const high = 3.45 + 2.15 * random()
    const width = (shade ? 1.95 : 1.05) + .9 * random()
    const depth = width * (.58 + .32 * random())
    const rise = .8 + (shade ? .75 : 1.25) * random()
    const lean = (random() - .5) * .36
    const grouped = shade || random() < .42
    const direction = random() < .5 ? -1 : 1
    stem(high + .12, .095 + .07 * random(), lean)
    const stretch = distant && grouped ? 1.24 : 1
    crown(lean, 0, width * stretch, depth, high - .84, high, high + rise,
      distant ? 3 : shade ? 6 : 5, color, phase)
    if (grouped && !distant) {
      crown(lean + direction * .70 * width, .13 * depth, .67 * width, .78 * depth,
        high - .98, high - .12, high + .67 * rise, 4, color + 1, phase + .52)
    }
  } else if (kind === 'palm') {
    const height = 4.15 + 2.3 * random()
    const lean = (random() - .5) * .60
    const fan = random() < .5
    const reach = (fan ? 1.23 : 1.75) + .45 * random()
    stem(height, .09 + .045 * random(), lean)
    const hub = point(lean, 0, height)
    const count = distant ? 3 : fan ? 5 : 4
    const [light, dark] = foliage[color]
    for (let i = 0; i < count; i++) {
      const q = phase + (i + .27 * random()) * TAU / count
      const length = reach * (.82 + .25 * random())
      const u = Math.cos(q)
      const v = Math.sin(q)
      const shoulder = length * (fan ? .74 : .39)
      const halfWidth = length * (fan ? .31 : .13)
      const left = point(lean + shoulder * u - halfWidth * v, shoulder * v + halfWidth * u, height + .29)
      const right = point(lean + shoulder * u + halfWidth * v, shoulder * v - halfWidth * u, height + .19)
      const end = point(lean + length * u, length * v, height - (fan ? .17 : .64) - .25 * random())
      batch.tint(light)
      batch.quad(hub, left, end, right)
      batch.tint(dark)
      batch.quad(hub, right, end, left)
    }
  } else if (kind === 'shrub') {
    const width = .45 + .32 * random()
    const height = .44 + .35 * random()
    crown(0, 0, width, .68 * width, 0, .46 * height, height, distant ? 3 : 4, color, phase)
    if (!distant && random() < .72) {
      const offset = (random() < .5 ? -.63 : .63) * width
      crown(offset, .15 * width, .61 * width, .46 * width, 0, .27 * height, .68 * height, 4, color + 1, phase + .45)
    }
  } else {
    const verge = kind === 'verge'
    const width = (verge ? .62 : .22) + .22 * random()
    const depth = .16 + .13 * random()
    const height = .13 + .20 * random()
    // Keep verge clumps elongated along the street and close to grade.
    crown(0, 0, width, depth, 0, .30 * height, height, distant ? 3 : 4, color, phase)
  }
  return true
}

export function districtGreen(batch, item, ground) {
  return drawGreen(batch, item, ground, false)
}

// The caller selects this variant for distant views, using the same item and grade.
export function districtGreenDistant(batch, item, ground) {
  return drawGreen(batch, item, ground, true)
}
