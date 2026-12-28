import { at, mix, ring, concrete, dark, glass, silver, steel } from './geometry.js'

const cobalt = 0x0076d1, azure = 0x009ee3, orange = 0xf45416
const gold = 0xffa10d, coral = 0xe52337, white = 0xe1e5e6

// Place the curtain wall framing directly on the sloping perimeter.
function windows({bar}, a, b, sill, count, transoms) {
  for (let i = 0; i < count; i++) {
    const p = mix(a, b, i / count)
    bar(at(p, sill), p, 0.15, silver)
  }
  for (const y of transoms) bar(at(a, y), at(b, y), 0.13, steel)
}

export function north(g) {
  const {solid, volume, roof, bar} = g
  const box = [[5.6,12.5], [19.8,8.6], [23.7,21.2], [9.2,26.3]]
  solid(box, 0, 14.55, orange, null)
  solid(box, 14.55, 14.77, silver, 0xb2b5b6, null)

  // Three broken peaks over the gallery between the orange block and
  // the entry. The concrete splays out below the short west eaves.
  const base = [[7.4,26.6], [26.9,20.5], [27.1,23.4], [27.3,25.8], [30.1,27],
    [30.5,34.9], [21,40], [10,45.7], [8.5,35.2], [8.1,32.8]]
  const head = [[10.4,26.6,9.9], [26.9,20.5,8.55], [27.1,23.4,8.4], [27.3,25.8,12.05],
    [30.1,27,8.55], [30.5,34.9,12.1], [21,40,10.2], [11.8,43,9.2],
    [10.8,35.2,9], [10.4,32.8,9.6]]
  solid(base, 0, 3.65, concrete, null)
  volume(base.map(p => at(p, 3.65)), head,
    [white, glass, glass, glass, glass, glass, white, white, glass, white], dark, null, [20,31,7])
  for (const i of [1,2,3,4,5]) windows(g, head[i], head[i+1], 3.65, [0,2,1,2,4,5][i], [6.5])
  roof(cobalt, [
    [[4.9,19.8,9.6], [17.5,25.8,16.65], [27,16.7,8.5]],
    [[5.4,25.3,7], [18.3,28.7,15.2], [29.4,22,6.9]],
    [[6.2,27,10.2], [18.9,31,16.7], [30.2,25.8,13.2]],
    [[6.5,32.9,7.2], [18.6,32.8,15.4], [32.1,27.8,8.6]],
    [[6.7,33.1,10.2], [17.9,34.6,17], [32.7,32.1,13.8]],
    [[6.7,39.6,8.2], [20.6,39.2,15.1], [32.7,39.6,9.8]],
  ])
  // The yellow rounded link and its raked clerestory.
  const drum = ring(16.2, 44.35, 6.6)
  solid(drum, 0, 8.6, gold, null)
  solid(drum, 8.6, 8.96, steel, null, null)
  const slope = ([x, z]) => [x, z, 11.4 + (z-43.6)*0.18]
  volume(drum.map(p => at(p, 8.96)), drum.map(slope), gold, steel, null)
  const light = ring(16.2, 44.35, 5.55)
  volume(light.map(p => at(p, 10.35)), light.map(p => {
    const [x,z,h] = slope(p)
    return [x,z,h+0.55]
  }), silver, glass)

  // North corner of the plaza faces the glazed seam beside the yellow drum.
  bar([30.1,27,8.4], [30.5,34.9,11.95], 0.23, dark)
}

export function south(g) {
  const {solid, volume, roof, bar} = g
  // The two rounded lobes on either side of the south galleries sit
  // behind a lower saddle. The larger drum steps in at the steel belt.
  solid([[29.1,89.5],[31,78],[45.6,74.3],[46,80.4],[52.5,85],[53.1,87.5],
    [59.8,92.8],[57.1,98.6],[42,102],[31.7,96.1]], 0, 7.45, gold)
  const turret = ring(49.6,83,3.7,12)
  solid(turret, 0, 11.7, 0xffb311, null)
  volume(turret.map(p => at(p,11.7)), turret.map(([x,z]) => [x,z,12.6+(x-49.6)*0.16]),
    silver, glass, null)
  const base = ring(35.4,91.3,6.7)
  solid(base, 0, 10.55, gold, null)
  solid(base, 10.55, 10.88, steel, steel, null)
  solid(ring(35.4,91.3,5.95), 10.88, 15.1, gold)
  const rim = ring(35.4,91.3,5.6)
  volume(rim.map(p => at(p,15.1)), rim.map(([x,z]) => [x,z,15.65+(x-35.4)*0.07]), silver, dark)

  // Long descending blue blades and the tall glazed end. Set mullions
  // in front of the glass and alternate heavy inclined struts with them.
  const edge = [[32.4,102.9,8.05], [36.8,105.5,9.9], [42.4,117.5,5.95],
    [47,117.2,9.6], [60.5,109.8,5.6], [57.1,98.6,9.5],
    [54.3,97.2,9], [48,94,11.5], [39.4,92.6,13.2], [31.7,96.1,14.6]]
  const plan = edge.map(([x,z]) => [x,z])
  solid(plan, 0, 0.85, concrete, null)
  volume(plan.map(p => at(p,0.85)), edge, glass, dark, null, [46,102,5])
  for (let i = 0; i < edge.length; i++) {
    const a = edge[i], b = edge[(i+1)%edge.length]
    if (i === 7 || i === 8) continue // inside the yellow drum
    windows(g, a, b, 0.85, Math.ceil(Math.hypot(a[0]-b[0], a[1]-b[1])/2.1), [3.35])
    if (i === 1 || i === 3 || i === 5 || i === 9) {
      bar(a, at(mix(a,b,0.75),0.82),0.42,dark)
      bar(at(a,0.7),a,0.32,dark)
    }
  }
  roof(azure, [
    [[30.8,95.6,15.35], [41.5,94.2,15.15], [56,88.9,12.4]],
    [[30.7,103.5,7.5], [43,99.5,13.2], [59.7,96.2,7.7]],
    [[35.8,106.1,9.65], [46,102,14.7], [61.1,99.3,10.4]],
    [[41.4,119,4.6], [47.7,118.3,10], [62.9,110.5,4.85]],
  ], 0.34)
}

// Freestanding red return over a recessed concrete base, east of the atrium.
export function east({solid, volume, roof, bar}) {
  const walls = [[49.4,59.9],[65.1,58.7],[65.5,66.2],[64.5,66.3],[64.9,71.2],
    [53,75.5],[52.2,73.9],[45.6,74.3]]
  solid(walls, 0, 3.8, concrete, null)
  const hi = walls.map(([x,z],i) => [x,z,[14.32,13.7,14.45,14.55,15,16.4,16.1,15.15][i]])
  const band = hi.map(([x,z,h]) => [x,z,h-1.3])
  volume(walls.map(p => at(p,3.8)), band, coral, null, null)
  volume(band, hi, glass, dark, null)
  roof(coral, [
    [[47.7,58,13.95],[57,57,16.25],[66.8,57.8,13.25]],
    [[44.2,75,15.25],[54.5,77.4,17.2],[66.4,72,14.9]],
  ])
  // Cantilever beside the small gold turret. The return sweeps down
  // to an open triangular end with an exposed truss.
  roof(coral, [
    [[44.4,73,11.4],[55.5,74.7,15.65],[64.6,71.5,12.3]],
    [[42.9,80.1,9.5],[55.1,83,12.65],[61.6,79.8,8.2]],
  ])
  bar([55.1,83,12.2],[61.6,79.8,7.77],0.3,silver)
  bar([54.3,74.5,6.1],[55.1,83,12.2],0.39,steel)
  bar([61.6,79.8,7.77],[54.3,74.5,6.1],0.36,steel)
  solid([[41,55],[49.4,59.9],[47,73.9],[39,75]], 0, 9.75, glass)
  for (const t of [0.2,0.5,0.8]) {
    const p = mix([41,55],[49.4,59.9],t)
    bar(at(p,0.1),at(p,9.9),0.27,silver)
  }
}
