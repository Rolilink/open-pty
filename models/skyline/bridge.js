// Puente de las Américas. All dimensions are metres. See source notes below.
// © OpenStreetMap contributors, ODbL 1.0, via Geofabrik Panama 2026-12-26.
// https://www.openstreetmap.org/copyright
// End elevation estimates
// produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and
// © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the
// European Union and ESA; all rights reserved.
//
// Panama Canal Review, 5 October 1962, pp. 4, 7–8 (US government publication)
// gives 5,425 ft overall, 1,128 ft main span, 384 ft crown and 201 ft clearance
// at mean high tide. Wikipedia contributors (CC BY-SA 4.0) give the 259 m
// suspended arch within that span and 14 spans in all. Use the cantilever
// and tied arch described in the Review despite the OSM suspension tag.
// https://creativecommons.org/licenses/by-sa/4.0/
//
// The 13 m four-lane road matches the adjoining trunk in city.py. The outer
// walks and rails extend to 15.5 m overall, estimated from way 745707421.
// The crest, span division outside the main crossing, steel sections, pier
// sizes, panel counts and lamp intervals are visual estimates.
//
// Wikimedia Commons visual references, observed only. No embedded imagery.
// Yorel Escovar (channel elevation) and Juan A. Morales C. (portal), CC BY-SA 4.0
// Paulo3082 (approach) and Beneton26 (piers), CC BY-SA 3.0
// https://creativecommons.org/licenses/by-sa/4.0/
// https://creativecommons.org/licenses/by-sa/3.0/
// The lead supplied a fence and suspender observation from kaart_2 on
// Mapillary (public viewer link below). The mesh, spacing and dimensions
// are procedural estimates informed by the Commons deck views above.
const sources = [
  'https://www.openstreetmap.org/way/147612377',
  'https://www.openstreetmap.org/way/863696429',
  'https://www.openstreetmap.org/way/745707421',
  'https://www.openstreetmap.org/way/830303039',
  'https://www.govinfo.gov/content/pkg/GOVPUB-CZ1-268d43652d6861ede051ba3bf0964460/pdf/GOVPUB-CZ1-268d43652d6861ede051ba3bf0964460.pdf#page=14',
  'https://en.wikipedia.org/wiki/Bridge_of_the_Americas',
  'https://www.govinfo.gov/content/pkg/GOVPUB-W79-373939ef47ab82c352373bcc013e6857/pdf/GOVPUB-W79-373939ef47ab82c352373bcc013e6857.pdf#page=122',
  'https://doi.org/10.5270/ESA-c5d3d65',
  'https://commons.wikimedia.org/wiki/File:08-029_puente_de_las_americas_desde_el_oceano.jpg',
  'https://commons.wikimedia.org/wiki/File:A_trav%C3%A9s_del_Puente_de_las_Am%C3%A9ricas.jpg',
  'https://commons.wikimedia.org/wiki/File:Atravesando_las_Am%C3%A9ricas.JPG',
  'https://commons.wikimedia.org/wiki/File:PuenteAmericas3.jpg',
  'https://www.mapillary.com/app/?pKey=906973281017491',
]

// Node 1608169317 to 1608169356. The GLO-30 N08/W080 nearest cells
// (36.04 and 28.73) are abutment estimates, not surveyed road elevations.
const west = [-79.5710213, 8.94069, 36]
const east = [-79.5569618, 8.9465413, 29]
const lon = (west[0] + east[0]) / 2
const lat = (west[1] + east[1]) / 2
const dx = (east[0] - west[0]) * 109967 // scripts/city.py
const dz = (west[1] - east[1]) * 110601
const length = Math.hypot(dx, dz)
const cos = dx / length,
  sin = dz / length
const joinX = (-79.5662958 - west[0]) * 109967
const joinZ = (west[1] - 8.9426666) * 110601
const joint = joinX * cos + joinZ * sin // shared OSM node 7768713123
const bend = joinZ * cos - joinX * sin

// Station along the west-to-east chord, height above sea, offset to the right.
// Preserve the ~1 m lateral deviation at the way split, even under the arch.
function project(s, y, z) {
  const lateral = z + bend * (s < joint ? s / joint : (length - s) / (length - joint))
  return [(s - length / 2) * cos - lateral * sin, y, (s - length / 2) * sin + lateral * cos]
}

// Dredged channel w830303039 intersects the alignment at stations 611 and 845.
// Keep the 344 m main span fixed. Absorb the ~22 m difference between the
// mapped ways and the published overall length in the estimated approach bays.
const center = 728,
  pier = 172,
  hinge = 129.5,
  anchor = 340
const crown = 117,
  crest = 67,
  soffit = 63.2
const halfWidth = 7.45 // distance from road centre to each truss plane
const sides = [-1, 1]

// Two tangent grades with a rounded crest. The centre tie is level underneath.
// Approximate mean high water as +1.9 m (half a historic 12.56 ft tidal range
// at Balboa). Soffit 63.2 m leaves 61.3 m over that datum. This is a visual
// reconstruction, not a navigational clearance or an as-built engineering plan.
function grade(s) {
  const end = s < center ? west : east
  const run = s < center ? center : length - center
  const r = Math.abs(s - center)
  const transition = 200
  const slope = (crest - end[2]) / (run - transition / 2)
  return crest - slope * (r < transition ? (r * r) / (2 * transition) : r - transition / 2)
}

const concrete = 0xc2bfb4,
  capStone = 0xdad6c9,
  bearing = 0x535e65
const silver = 0xb9c4c9,
  steel = 0x84949e,
  web = 0x73838d,
  shadow = 0x506473

// One 3.6 m fence bay. A cutout in the same material as the steel avoids
// sorting transparent surfaces and adding thousands of individual wires.
// Mipmaps let the fine grid disappear before it shimmers in distant views.
const bayCount = Math.round(length / 3.6)
const bay = length / bayCount
function fenceMask(THREE) {
  const size = 256
  const data = new Uint8Array(size * size * 4)
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const frame = x < 3 || x >= size - 3 || y < 4 || y >= size - 4
      const mesh = x % 8 === 0 || y % 12 === 0
      if (frame || mesh) data.fill(255, (y * size + x) * 4, (y * size + x + 1) * 4)
    }
  }
  const mask = new THREE.DataTexture(data, size, size)
  mask.wrapS = THREE.RepeatWrapping
  mask.generateMipmaps = true
  mask.minFilter = THREE.LinearMipmapLinearFilter
  mask.magFilter = THREE.LinearFilter
  mask.anisotropy = 4
  mask.needsUpdate = true
  return mask
}

// One indexed mesh for the complete crossing. Flat shading permits a single
// vertex per box corner and keeps directional highlights on the steelwork.
function fabricator(THREE) {
  const positions = [],
    colors = [],
    uv = [],
    indices = []
  const palette = new Map()
  function vertex(point, tint, u = 0, v = 0) {
    if (!palette.has(tint)) palette.set(tint, new THREE.Color(tint))
    const color = palette.get(tint)
    positions.push(...project(...point))
    colors.push(color.r, color.g, color.b)
    uv.push(u, v) // (0,0) is opaque for all solid members
  }
  function quad(i, j, k, l) {
    indices.push(i, j, k, i, k, l)
  }

  // Omit hidden end plates at continuous runs and embedded steel joints.
  function prism(a, b, tint, caps = true) {
    const n = positions.length / 3
    for (const p of a) vertex(p, tint)
    for (const p of b) vertex(p, tint)
    if (caps) {
      quad(n + 3, n + 2, n + 1, n)
      quad(n + 4, n + 5, n + 6, n + 7)
    }
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4
      quad(n + i, n + j, n + j + 4, n + i + 4)
    }
  }

  function beam(a, b, depth, tint, width = depth, caps = true) {
    const axis = new THREE.Vector3().fromArray(b).sub(new THREE.Vector3().fromArray(a)).normalize()
    const up = Math.abs(axis.z) > 0.99 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1)
    up.cross(axis).setLength(depth / 2)
    const across = new THREE.Vector3().crossVectors(axis, up).setLength(width / 2)
    const section = (p) =>
      [
        [-1, -1],
        [1, -1],
        [1, 1],
        [-1, 1],
      ].map(([u, v]) => [0, 1, 2].map((i) => p[i] + u * up.getComponent(i) + v * across.getComponent(i)))
    prism(section(a), section(b), tint, caps)
  }

  // Vertical end cuts keep adjoining deck sections flush on changes of grade.
  function strip(a, b, z, width, low, high, tint, caps = a === 0 || b === length) {
    const section = (s) => {
      const bottom = low(s),
        top = high(s),
        l = z - width / 2,
        r = z + width / 2
      return [
        [s, bottom, l],
        [s, top, l],
        [s, top, r],
        [s, bottom, r],
      ]
    }
    prism(section(a), section(b), tint, caps)
  }

  function fence(a, b, side) {
    // The 2.3 m screen sits on the outer edge of the 1.25 m raised walk.
    // Independent reverse face keeps the vertex normals valid for shadows.
    for (const ends of [[a, b], [b, a]]) {
      const n = positions.length / 3
      for (const s of ends) {
        vertex([s, grade(s) + 0.18, side * 7.69], 0x645c54, s / bay, 0)
        vertex([s, grade(s) + 2.48, side * 7.69], 0x645c54, s / bay, 1)
      }
      quad(n, n + 1, n + 3, n + 2)
    }
  }

  function paint(a, b, z, width, tint, heightAt) {
    const n = positions.length / 3
    for (const s of [a, b]) {
      const y = heightAt(s) + 0.035
      vertex([s, y, z - width / 2], tint)
      vertex([s, y, z + width / 2], tint)
    }
    quad(n, n + 1, n + 3, n + 2)
  }

  function finish(name) {
    const geometry = new THREE.BufferGeometry()
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3))
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3))
    geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2))
    geometry.setIndex(indices)
    geometry.computeVertexNormals()
    geometry.computeBoundingSphere()
    const mesh = new THREE.Mesh(
      geometry,
      new THREE.MeshStandardMaterial({
        vertexColors: true,
        alphaMap: fenceMask(THREE),
        alphaTest: 0.36,
        alphaToCoverage: true,
        flatShading: true,
        roughness: 0.67,
        metalness: 0.06,
      }),
    )
    mesh.name = name + ' · tablero y estructura'
    const group = new THREE.Group()
    group.name = name
    group.add(mesh)
    return group
  }
  return { beam, strip, paint, fence, finish }
}

function roadway({ strip, paint, beam, fence }) {
  const stations = new Set([0, joint, length, center - hinge, center + hinge, center - 200, center + 200])
  for (let i = -10; i <= 10; i++) stations.add(center + i * 20)
  // Keep the flanking grades linear, with shorter runs for the paint strips.
  for (let s = 50; s < length; s += 50) if (Math.abs(s - center) > 200) stations.add(s)
  const cuts = [...stations].sort((a, b) => a - b)
  const offset = (h) => (s) => grade(s) + h
  for (let i = 1; i < cuts.length; i++) {
    const a = cuts[i - 1],
      b = cuts[i]
    const suspended = a >= center - hinge && b <= center + hinge
    strip(a, b, 0, 15.3, offset(-1.1), grade, 0x666c72)
    const surface = (s) => grade(a) + ((grade(b) - grade(a)) * (s - a)) / (b - a)
    for (const side of sides) {
      // Open two-rail guard along the road, with a fenced walk behind it.
      strip(a, b, side * 7.125, 1.25, offset(-1.4), offset(0.18), steel)
      strip(a, b, side * 6.61, 0.16, offset(0.51), offset(0.67), shadow)
      strip(a, b, side * 6.61, 0.13, offset(1.03), offset(1.14), steel)
      fence(a, b, side)
      const last = b === length ? bayCount + 1 : Math.ceil(b / bay)
      for (let post = Math.ceil(a / bay); post < last; post++) {
        const s = Math.max(0.05, Math.min(length - 0.05, post * bay))
        const y = surface(s)
        const z = side * 6.61
        beam([s, y + 0.17, z], [s, y + 1.05, z], 0.09, shadow, 0.1, false)
      }
      if (suspended) strip(a, b, side * halfWidth, 1.1, () => soffit, offset(-0.3), shadow)
      paint(a, b, side * 0.17, 0.145, 0xf3c564, surface)
      // Keep the dashed stripe spacing continuous across section boundaries.
      for (let s = Math.floor(a / 12) * 12; s < b; s += 12) {
        if (s + 4.8 > a) paint(Math.max(a, s), Math.min(s + 4.8, b), side * 3.25, 0.18, 0xe7e5d7, surface)
      }
    }
  }
  // Luminaires stay clear of the overhead portal frames.
  for (let s = 24; s < length; s += 44) {
    if (Math.abs(Math.abs(s - center) - pier) < 42) continue
    const y = grade(s)
    for (const side of sides) {
      beam([s, y + 1, side * 6.61], [s, y + 8, side * 6.61], 0.16, steel)
      beam([s, y + 7.85, side * 6.61], [s, y + 8.2, side * 4.8], 0.14, silver)
      beam([s, y + 8.2, side * 5.05], [s, y + 8.2, side * 4.25], 0.22, capStone, 0.38)
    }
  }
}

function support({ beam }, s, seat, main = false) {
  // Two concrete legs, header, bearing shoes and a low plinth.
  const size = main ? 5.5 : 3.6
  beam([s, 0, 0], [s, 2.1, 0], size + 3, concrete, 23)
  beam([s, seat - 4.5, 0], [s, seat - 0.9, 0], size + 1.4, capStone, 20)
  for (const side of sides) {
    const z = side * halfWidth
    beam([s, 1.8, z], [s, seat - 4, z], size, concrete, main ? 4.6 : 3.4)
    beam([s, seat - 1, z], [s, seat + 0.1, z], size - 0.75, bearing, 2.6)
  }
}

function approaches(shop, direction) {
  const { beam } = shop
  const start = center + direction * anchor
  const end = direction < 0 ? 0 : length
  const count = direction < 0 ? 4 : 7
  const step = (end - start) / count
  // Deepen the underdeck lattice above each pier, shallower toward land.
  const station = (u) => start + step * u
  const depth = (u) => 9.5 + 4.5 * Math.cos(Math.PI * u) ** 2 - (4 * u) / count
  const bottom = (u) => grade(station(u)) - depth(u)
  for (let i = 0; i < count; i++) {
    support(shop, station(i), bottom(i) - 0.48)
    for (let j = 0; j < 8; j++) {
      const u = i + j / 8,
        v = u + 1 / 8
      const a = station(u),
        b = station(v)
      const h = bottom(u),
        k = bottom(v)
      for (const side of sides) {
        const z = side * halfWidth
        const lo = [a, h, z],
          hi = [a, grade(a) - 1.2, z]
        beam(lo, [b, k, z], 1.0, steel, 1, false)
        beam(lo, hi, 0.52, web, 0.52, false)
        if (j % 2) beam(hi, [b, k, z], 0.56, web, 0.56, false)
        else beam(lo, [b, grade(b) - 1.2, z], 0.56, web, 0.56, false)
      }
      beam([a, h, -halfWidth], [a, h, halfWidth], 0.64, shadow)
      if (j % 2 === 0) beam([a, h, -halfWidth], [b, k, halfWidth], 0.44, web)
    }
  }
  const s = end - direction * 2.5
  beam([s, 0, 0], [s, grade(end) - 1, 0], 5, concrete, 16)
}

// Approximate chord profiles from the open side views. The arched lower chord
// sweeps down through deck level to the main pier. The upper chord continues
// outward over the backspan, blending smoothly into the flanking deck truss.
function upper(s) {
  const r = Math.abs(s - center)
  if (r <= hinge) return crown - 0.8 - 28.2 * (r / hinge) ** 2
  const y = grade(center + Math.sign(s - center) * hinge) - 1.2
  const remaining = Math.max(0, 1 - (r - hinge) / 150)
  return grade(s) - 1.2 + (88 - y) * remaining ** 2.6
}

function lower(s) {
  const r = Math.abs(s - center)
  if (r <= hinge) return 95.5 - 31.5 * (r / hinge) ** 2.5
  if (r <= pier) return 64 - (33 * (r - hinge)) / (pier - hinge)
  const u = (r - pier) / (anchor - pier)
  return 31 + (grade(s) - 14 - 31) * (1 - (1 - u) ** 2)
}

function crossing(shop) {
  const { beam, strip } = shop
  const panels = [0]
  const subdivide = (to, n) => {
    const from = panels.at(-1)
    for (let i = 1; i <= n; i++) panels.push(from + ((to - from) * i) / n)
  }
  subdivide(hinge, 12)
  subdivide(pier, 4)
  subdivide(anchor, 14)
  const stations = [
    ...panels
      .slice(1)
      .reverse()
      .map((r) => center - r),
    ...panels.map((r) => center + r),
  ]
  const cross = (s, y, size, tint, width = size) => beam([s, y, -halfWidth], [s, y, halfWidth], size, tint, width)
  for (const side of sides) {
    const s = center + side * pier
    support(shop, s, lower(s) - 0.8, true)
    // The crossed end portals sit above the four-lane road.
    const portal = s - (side * (pier - hinge)) / 2
    const base = grade(portal) + 6.5
    cross(portal, base, 0.74, steel)
    for (const sign of sides) {
      beam([portal, base, sign * halfWidth], [portal, upper(portal), -sign * halfWidth], 0.75, silver)
    }
  }
  for (let i = 0; i < stations.length - 1; i++) {
    const a = stations[i],
      b = stations[i + 1]
    const r = Math.abs((a + b) / 2 - center)
    const inside = r < hinge
    const high = upper(a),
      low = lower(a)
    const chord = (z, profile, tint) =>
      strip(
        a,
        b,
        z,
        1.24,
        (s) => profile(s) - 0.8,
        (s) => profile(s) + 0.8,
        tint,
      )
    for (const side of sides) {
      const z = side * halfWidth
      chord(z, upper, silver)
      chord(z, lower, steel)
      beam([a, low, z], [a, high, z], 0.68, steel, 0.68, false)
      if (i % 2) beam([a, low, z], [b, upper(b), z], 0.76, web, 0.76, false)
      else beam([a, high, z], [b, lower(b), z], 0.76, web, 0.76, false)
      if (Math.abs(a - center) < hinge) {
        beam([a, grade(a) - 1, z], [a, low, z], 0.26, shadow)
      }
    }
    // Cross frames and wind bracing follow the two arch ribs. No transverse
    // members pass through the traffic envelope as the ribs cross the deck.
    const lattice = (profile, size) => {
      const y = profile(a),
        end = profile(b)
      cross(a, y, size, steel)
      for (const side of sides) {
        beam([a, y, side * halfWidth], [b, end, -side * halfWidth], size * 0.72, web)
      }
    }
    if (r < pier) lattice(upper, 0.7)
    if (low > grade(a) + 7 && lower(b) > grade(b) + 7) lattice(lower, 0.54)
    if (low < grade(a) - 4 && lower(b) < grade(b) - 4) lattice(lower, 0.56)
    if (inside) {
      const girderTop = grade(a) - 1.02
      cross(a, (girderTop + soffit) / 2, girderTop - soffit, shadow, 0.75)
    } else {
      cross(a, grade(a) - 1.45, 0.95, shadow)
    }
  }
}

export function build(THREE) {
  const name = 'Puente de las Américas'
  const shop = fabricator(THREE)
  roadway(shop)
  approaches(shop, -1)
  approaches(shop, 1)
  crossing(shop)
  return [
    {
      name,
      lat,
      lon,
      object: shop.finish(name),
      heightM: crown,
      sources: [...sources],
      heightBasis: 'Crown above mean sea level · Panama Canal Review',
      replacesRoads: [147612377, 863696429],
      // The two mapped edge walks otherwise render as lines across the water.
      // This also covers their four short links to the road at the abutments.
      replacesFootways: [1294803418, 1294803421, 1294803416, 1294803417, 1294803419, 1294803420],
      deckEnds: [[...west], [...east]],
    },
  ]
}
