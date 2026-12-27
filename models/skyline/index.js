import { rect, shell } from './geometry.js'

const pearl = 0xeeeae2,
  silver = 0xbccbd1,
  shade = 0x465664,
  limestone = 0xd9d1c5

function screw(THREE, name, height) {
  const { wall, solid, cap, finish } = shell(THREE, name, -31)
  const podium = rect(38, 44)
  solid(podium, 0, 47, [0x347979, limestone, 0x326463, limestone], silver)
  for (let i = 1; i <= 12; i++) {
    const y = (47 * i) / 12
    solid(rect(38.4, 44.3), y - 0.34, y, silver)
  }
  for (const x of [-19.1, 19.1]) {
    const grille = rect(0.45, 30, x)
    wall(grille, grille, 5, 46, shade)
    for (let j = -3; j <= 3; j++) solid(rect(0.8, 0.65, x, 4.5 * j), 5, 47, pearl)
  }
  // Discrete terraces and shadowed soffits preserve the sawtooth silhouette.
  const glass = [0x39898a, 0x448f90, 0x317879, 0x3f8385]
  for (let i = 0; i < 40; i++) {
    const y = 47 + i * 4.1
    const w = 29 - Math.max(0, i - 35) * 4.3
    const plan = rect(w, w, 0, 0, (-315 * i) / 39)
    wall(plan, plan, y, y + 0.34, 0x245151)
    wall(plan, plan, y + 0.34, y + 3.86, glass)
    cap(plan, y, shade, true)
    // Each plate has exposed triangular ledges above and below.
    solid(rect(w + 0.18, w + 0.18, 0, 0, (-315 * i) / 39), y + 3.86, y + 4.1, 0x79adab, 0x85a7a6, shade)
  }
  solid(rect(10, 10), 211, 214, 0x438684)
  const base = rect(9, 8),
    tip = rect(0.24, 0.24, 2, -1)
  wall(base, tip, 214, height, [pearl, silver, 0xd5d9dd, 0xb3bec7])
  cap(tip, height, pearl)
  return finish()
}

// A V in plan opens to the west. The long south wing bows out and
// then pulls back sharply to meet the shorter rib at the crown.
function sail(THREE, name, height) {
  const { wall, solid, cap, finish } = shell(THREE, name, -4)
  const plinth = [
    [-57, -19],
    [-49, -29],
    [-42, -33],
    [-42, -43],
    [54, -47],
    [53, 45],
    [-41, 45],
    [-46, 35],
    [-58, 22],
  ]
  solid(plinth, 0, 46, limestone, 0xb4afa5)
  for (let i = 1; i < 13; i++) {
    const p = plinth.map(([x, z]) => [x * 1.003, z * 1.003])
    wall(p, p, i * 3.5, i * 3.5 + 1.25, i < 4 ? 0x64858e : 0x807c76)
  }
  solid(rect(68, 8, 0, 35), 46, 46.5, 0x55c8ce)
  solid(rect(9, 48, 45, 0), 46, 46.5, 0x57c9ce)
  const levels = 57,
    pitch = (height - 46) / levels
  function outline(t, side, overhang = 0) {
    const arc = Math.sqrt(Math.max(0, 1 - ((t - 0.43) / 0.61) ** 2))
    const z = side < 0 ? -21 - 16 * arc : -4 + 51 * arc
    const x = -40 + 12 * t ** 5 - overhang * 0.32
    const end = 38 - 15 * t ** 4 + overhang * 0.35
    const p = [
      [x, z + side * overhang],
      [x + 8, z + side * (1 + overhang)],
      [x + 17, z - side * (1 - overhang)],
      [end - 9, z * 0.49 + side * (4 + overhang)],
      [end, z * 0.28 + side * (2 + overhang)],
      [end, 0],
      [end - 17 - overhang, 0],
      [x + 8, z - side * (16 + overhang * 0.56)],
      [x, z - side * (16 + overhang * 0.56)],
    ]
    return side < 0 ? p : p.reverse()
  }
  for (const side of [-1, 1]) {
    const panel = [silver, 0x7096a1, 0x729aa9, 0x64868d, 0x537685, shade, 0x4b5365, 0x35465e, 0x688390]
    if (side > 0) panel.reverse()
    for (let i = 0; i < levels; i++) {
      const t = i / levels,
        u = (i + 1) / levels,
        y = 46 + i * pitch
      const lo = outline(t, side),
        hi = outline(u, side)
      wall(lo, hi, y, y + pitch, panel)
      if (!i) cap(lo, y, silver, true)
      if (i === levels - 1) cap(hi, height, pearl)
      // Pale balcony lips with recessed, darker inner faces.
      const a = outline(t, side, 1.45),
        b = outline(t + 0.18 / levels, side, 1.45)
      wall(a, b, y, y + pitch * 0.18, i === 25 ? shade : pearl)
      cap(a, y, shade, true)
      cap(b, y + pitch * 0.18, silver)
      const rib = (plan) => {
        const [x, z] = plan[side < 0 ? 0 : plan.length - 1]
        return rect(6.5, 5.5, x + 1, z + side * 0.7)
      }
      wall(rib(lo), rib(hi), y, y + pitch, pearl)
      if (i === levels - 1) cap(rib(hi), height, pearl)
    }
  }
  // Glazed atrium below the mid-height open truss, sky lobby above.
  solid(rect(18, 34, -9), 46, 148, 0x57768a)
  for (let z = -16; z <= 16; z += 2) solid(rect(0.6, 0.25, -18, z), 46, 148, silver)
  for (let i = 1; i < 24; i++) solid(rect(0.45, 34, -18), 46 + i * 4.2, 46.28 + i * 4.2, 0x889dad)
  solid(rect(14, 46, -31, 3), 46, 55, limestone)
  for (const y of [149, 154]) solid(rect(5, 58, -30, 4), y, y + 0.65, silver)
  for (let i = 0; i < 10; i++) {
    const z = -25 + 5.8 * i,
      dz = i % 2 ? 5.8 : 0
    wall(rect(0.6, 0.65, -32, z + dz), rect(0.6, 0.65, -32, z + 5.8 - dz), 149, 154, silver)
  }
  solid(rect(29, 34, -17, -5), 258, height - 2, 0x7e929b)
  for (let i = 0; i < 6; i++) solid(rect(30, 35, -17, -5), 258 + i * 4, 259.2 + i * 4, pearl)
  solid(rect(30, 34, -15, -5), height - 2, height - 0.25, silver)
  solid(rect(19, 17, -12, -5), height - 0.25, height, shade)
  return finish()
}

function point(THREE, name, height) {
  const { wall, solid, finish } = shell(THREE, name)
  const base = [
    [-20, -29],
    [-4, -52],
    [13, -35],
    [2, -18],
    [32, 18],
    [-2, 48],
    [-10, 38],
    [-19, 7],
  ]
  solid(base, 0, 24, limestone, silver)
  const parking = [
    [-20.3, -29],
    [-4, -52.4],
    [13.3, -35],
    [2.3, -18],
    [32.4, 18],
    [-2, 48.5],
    [-10.3, 38],
    [-19.3, 7],
  ]
  for (let i = 1; i <= 6; i++)
    wall(parking, parking, 3.5 * i, 3.5 * i + 1.6, [shade, shade, shade, shade, limestone, limestone, shade, shade])
  // Staggered glazed bays, projecting curved balconies and a split penthouse.
  const rear = rect(22, 24, -6, -1)
  solid(rear, 24, 253, 0x425b73)
  const front = [
    [-12, 7],
    [9, 1],
    [21, 14],
    [21, 20],
    [18, 24],
    [11, 29],
    [5, 30],
    [0, 29],
    [-9, 23],
  ]
  solid(front, 24, 257, 0x557488, silver)
  const lip = front.map(([x, z]) => [x * 1.12, (z - 16) * 1.18 + 16])
  for (let i = 0; i < 60; i++) {
    const y = 25 + i * 3.8
    solid(lip, y, y + 0.53, pearl, silver, 0x80929b)
    const frame = rect(22.5, 24.5, -6, -1)
    wall(frame, frame, y, y + 0.48, pearl)
  }
  for (const [x, z] of [
    [-5, 25.9],
    [0, 29],
    [11, 29],
    [21, 17],
    [15, 7.5],
    [-5, 5],
  ])
    solid(rect(0.45, 0.45, x, z), 24, 257, silver)
  for (let i = 0; i <= 6; i++) {
    solid(rect(0.52, 0.5, -17, -13 + i * 4), 24, 253, pearl)
    solid(rect(0.5, 0.5, -17 + 3.6 * i, -13), 24, 253, pearl)
  }
  for (const [x, z] of [
    [-9, 23],
    [5, 30],
    [18, 24],
    [21, 14],
  ]) {
    solid(rect(1.15, 1.15, x, z), 24, 258, pearl)
  }
  solid(rect(13, 14, -7, -2), 253, 258, limestone)
  solid(rect(17, 20, 6, 15), 257, 264, 0x496278)
  solid(rect(22, 25, 6, 15), 264, height, pearl)
  return finish()
}

function bicsa(THREE, name, height) {
  const { wall, solid, finish, cap } = shell(THREE, name, 4)
  const base = [
    [-52, -28],
    [18, -44],
    [25, -22],
    [25, 53],
    [-10, 53],
    [-9, -6],
    [-36, -7],
  ]
  solid(base, 0, 39, 0xb9b8af, silver)
  const shaft = rect(33, 60, 7, 21)
  solid(shaft, 39, 239, [0x576c7d, 0xa18050, 0xc5a066, 0xaf895a], silver)
  for (let i = 0; i < 10; i++) solid(rect(34.5, 63, 7, 22), 4 + i * 3.5, 5.8 + i * 3.5, shade)
  for (let i = 0; i < 54; i++) {
    const y = 40 + i * 3.65,
      band = rect(33.2, 60.2, 7, 21)
    wall(band, band, y, y + 0.24, 0x876445)
  }
  solid(rect(29, 52, 7, 20), 239, 254, 0x6b889a)
  solid(rect(18, 29, 7, 18), 254, 259, 0x425d71)
  for (let i = 0; i < 9; i++) {
    const z = 6 * i - 4
    for (const x of [-9.5, 23.5]) solid(rect(0.6, 0.65, x, z), 39, 237, 0x785f47)
  }
  for (const y of [243, 252]) solid(rect(30, 13, 7, 48), y, y + 1.4, shade)
  for (const sign of [-1, 1]) {
    const x = 7 + sign * 16.55
    for (const z of [-8, 8, 31, 49]) solid(rect(1.4, 2.4, x, z), 39, 241, 0x384d63)
    // Gold fins and detached-looking blue glass blades over the roof.
    solid(rect(2, 18, x, 22), 39, 250, 0xc7a370)
    const wing = rect(2, 31, x + sign * 2, 16)
    wall(rect(2, 24, x, 13), wing, 233, 263, 0x4a687f)
    cap(wing, 263, silver)
    solid(rect(2, 4, x, 3), 236, height, silver)
  }
  for (const x of [-7, 0, 14, 21]) solid(rect(1.3, 1, x, 51), 39, 240, 0x574b46)
  wall(rect(35, 3, 7, 50), rect(39, 3, 7, 57), 211, 264, [0x4e6475, 0xc5a167, 0x537387, 0xbd985f])
  solid(rect(39, 3, 7, 57), 264, 265, 0x344e69)
  for (const x of [-7, 0, 7, 14, 21]) wall(rect(0.5, 0.5, x, 51.5), rect(0.5, 0.5, x, 58.5), 211, 264, 0x829eb0)
  for (let i = 0; i < 12; i++) {
    const z = 51.5 + (7 * i) / 12,
      y = 211 + (53 * i) / 12
    solid(rect(35, 0.7, 7, z), y, y + 0.38, 0x394d5c)
  }
  return finish()
}

// Both Costa del Este shafts stand at the seaward end of a much deeper
// six-storey podium. Keep the geographic anchor at the whole way centroid.
function oceanTwo(THREE, name, height) {
  const { wall, solid, finish } = shell(THREE, name, -8)
  const base = rect(59, 79)
  solid(base, 0, 21, limestone, silver)
  const grille = rect(59.25, 79.25)
  for (let i = 0; i < 6; i++) wall(grille, grille, 1 + i * 3.4, 2.7 + i * 3.4, 0x747e80)
  solid(rect(27, 7, 0, -17), 21, 21.3, 0x4ec3ca)
  solid(rect(28, 11, 0, 34.2), 0.1, 23, 0x4785a1)
  // Recessed central stack of balconies bracketed by stepped blue bays.
  const core = [
    [-2, 13],
    [2, 13],
    [2, 15],
    [7, 15],
    [7, 19],
    [10, 19],
    [10, 37],
    [-10, 37],
    [-10, 19],
    [-7, 19],
    [-7, 15],
    [-2, 15],
  ]
  solid(core, 21, 233, 0x427d99, silver)
  for (const side of [-1, 1]) {
    solid(rect(4, 13, side * 8, 28), 21, 224, pearl)
    solid(rect(5.5, 10, side * 11.8, 34), 21, 121, 0x307998)
    solid(rect(4, 9, side * 10.7, 34), 121, 178, 0x4395ae)
    solid(rect(0.85, 12, side * 14.35, 33), 21, 122, pearl)
    for (const [x, y0, y1] of [
      [14.8, 21, 120],
      [12.95, 122, 177],
      [10.15, 179, 222],
    ]) {
      solid(rect(0.45, 3, side * x, 36), y0, y1, 0x407d99)
    }
    solid(rect(0.65, 11, side * 12.6, 33), 122, 179, pearl)
    solid(rect(0.55, 20, side * 9.8, 29), 21, 225, pearl)
    solid(rect(0.65, 23, side * 5.7, 27), 21, 237, pearl)
    solid(rect(0.8, 5, side * 2.5, 16), 21, 240, limestone)
    for (const [w, y] of [
      [6, 121],
      [5, 178],
      [4, 225],
    ]) {
      solid(rect(w, 12, side * (8 + w / 2), 33), y, y + 1, pearl)
    }
  }
  solid(rect(0.75, 6, 0, 37), 21, 235, pearl)
  for (let i = 0; i < 65; i++) {
    const y = 22 + 3.23 * i
    const w = y < 121 ? 29 : y < 178 ? 25.5 : 19.8
    const ledge = rect(w, 2.4, 0, y < 121 ? 38 : y < 178 ? 37.5 : 36)
    solid(ledge, y, y + 0.3, silver, silver, shade)
    const slab = rect(i % 2 ? 9.6 : 11, 4, 0, 38)
    solid(slab, y + 0.08, y + 0.53, pearl, silver, shade)
    const strip = rect(14.3, 5, 0, 17.4)
    wall(strip, strip, y, y + 0.45, pearl)
  }
  solid(rect(13, 17, 0, 25), 233, 240, 0x6796a8)
  solid(rect(8, 12, 0, 24), 240, height, pearl)
  return finish()
}

function pearlTower(THREE, name, height) {
  const { wall, solid, finish } = shell(THREE, name)
  const base = [
    [-33, -30],
    [18, -38],
    [29, 33],
    [19, 35],
    [19, 39],
    [12, 42],
    [4, 40],
    [-12, 31],
    [-17, 20],
    [-15, 16],
    [-10, 12],
    [-25, 15],
  ]
  solid(base, 0, 21, limestone, silver)
  solid(rect(6, 23, -21, -3, -9), 0.1, 24, 0x3f5262)
  for (let i = 0; i < 6; i++) {
    const grille = rect(50, 1, -7.5, -33.8, -9)
    wall(grille, grille, 1 + i * 3.4, 2.5 + i * 3.4, shade)
  }
  solid(rect(35, 7, 0, 2, -9), 21, 21.4, 0x67c7cc)
  // Rounded shoulder, angular rear service core and two broad belt courses.
  const plan = [
    [-17, 20],
    [-14, 16],
    [-2, 16],
    [1, 14],
    [6, 16],
    [14, 22],
    [13, 26],
    [17, 31],
    [19, 35],
    [18.5, 38],
    [16, 40.5],
    [12, 41.5],
    [7, 41],
    [3, 40],
    [-10, 32.5],
    [-14, 29],
    [-16.5, 25],
  ]
  const tint = [
    pearl,
    0x667e8e,
    pearl,
    pearl,
    0x8393a0,
    pearl,
    0x567887,
    0x496675,
    0x658297,
    0x5b788e,
    0x4a6379,
    0x52687d,
    pearl,
    0x3f5364,
    0x658299,
    pearl,
    pearl,
  ]
  solid(plan, 21, 237, tint, silver, shade)
  solid(rim(1.018), 0.1, 21.1, 0x415866, silver)
  function rim(scale) {
    return plan.map(([x, z]) => [1 + (x - 1) * scale, 28 + (z - 28) * scale])
  }
  const band = rim(1.023)
  for (let i = 0; i < 68; i++) {
    const y = 5 + i * 3.4
    wall(band, band, y, y + 0.43, pearl)
    solid(rect(16, 2.6, -3.8, 36.45, 30), y, y + 0.44, pearl, silver, shade)
  }
  for (const y of [89, 166, 235]) solid(rim(1.035), y, y + 2.8, pearl)
  for (const [x, z] of [
    [-10, 32.5],
    [-4, 37.2],
    [3, 40],
    [13, 41.4],
    [18.5, 38],
  ]) {
    solid(rect(0.78, 1.2, x, z, 30), 0.1, 237, pearl)
  }
  solid(rect(14, 8, 2, 27, 30), 237.8, height, pearl)
  solid(rect(11, 1, 0, 30.5, 30), 238.3, height - 0.5, shade)
  return finish()
}

const towers = [
  [
    screw,
    'F&F Tower',
    8.982863,
    -79.518399,
    242.9,
    383703904,
    'F%26F_Tower',
    'F%26F_Tower_03_2015_Panama_1341.JPG',
    'Panama_08_2013_F%26F_Tower_7101.JPG',
  ],
  [
    sail,
    'JW Marriott Panama',
    8.9754549,
    -79.5069561,
    284.4,
    886544488,
    'JW_Marriott_Panama',
    'Panama_08_2013_Trump_Ocean_Tower_7085.JPG',
    'Side_view_JW_Marriott_Panama_2022-11-28.jpg',
  ],
  [
    point,
    'The Point',
    8.9711429,
    -79.5178406,
    266,
    336197255,
    'The_Point,_Panama_City',
    'Panama_08_2013_The_Point_7030.jpg',
  ],
  [
    bicsa,
    'BICSA Financial Center',
    8.9763427,
    -79.5225104,
    267,
    387006639,
    'Bicsa_Financial_Center',
    'Panama_08_2013_BICSA_7028.JPG',
  ],
  [
    oceanTwo,
    'Ocean Two',
    9.010693,
    -79.4642498,
    245.7,
    386075633,
    'Ocean_Two',
    'Ocean_two.jpg',
    'Torre_Vitri_centro.jpg',
  ],
  [pearlTower, 'Pearl Tower', 9.0104645, -79.4659992, 242, 548994115, 'Pearl_Tower', 'Rascacielo_Pearl.jpg'],
]

const parts = {
  386075633: [1317933093, 1317933096],
  548994115: [1310746022, 1310746024],
}

export function build(THREE) {
  return towers.map(([make, name, lat, lon, heightM, id, article, ...views]) => {
    const ways = [id, ...(parts[id] || [])]
    return {
      name,
      lat,
      lon,
      object: make(THREE, name, heightM),
      heightM,
      replaces: ways.map((way) => 'w' + way),
      sources: [
        ...ways.map((way) => 'https://www.openstreetmap.org/way/' + way),
        'https://en.wikipedia.org/wiki/' + article,
        ...views.map((file) => 'https://commons.wikimedia.org/wiki/File:' + file),
        ...(make === screw ? ['https://en.wikipedia.org/wiki/List_of_twisted_buildings'] : []),
      ],
    }
  })
}
