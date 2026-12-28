import { at, mix, ring, concrete, glass, dark, steel, silver } from './geometry.js'

const red = 0xe72035, orange = 0xff5621, yellow = 0xffb50d

export const balcony = [[-3.6,73.5],[-11.9,77.3],[-14.5,67.9],[-13.8,59.1],[-3.9,53.9]]

export function cafe({solid, volume, bar, roof}) {
  // The square red tower behind the cafe has a cut-off, slanted light well.
  const tower = [[1.8,47.2],[13.6,49.8],[10.8,61.6],[-1.1,58.9]]
  solid(tower, 0, 3.6, glass, null)
  solid(tower, 3.6, 11.6, red, null, null)
  solid(tower, 11.6, 11.84, silver, steel, null)
  const top = ring(4.5,53.5,2.45).map(([x,z]) => [x,z,18.2+(x-4.5)*0.16+(z-53.5)*0.12])
  volume(ring(4.9,53.8,4.25).map(p => at(p,11.84)), top, red, null)
  volume(top, top.map(([x,z,y]) => [x,z,y+0.2]), silver, glass, null)

  // Elevated terrace, splayed piers and a recessed glazed pavilion.
  solid([[-10,62],[-4,59],[3,60],[2,68],[-9,72]], 0, 3.38, concrete)
  const room = [[-9.8,61],[2,56],[8.4,63],[3.6,67],[-8,72.4]]
  solid(room, 4, 8.7, glass)
  for (let i = 0; i < 7; i++) {
    const p = mix(room[0],room[4],i/6)
    bar(at(p,4),at(p,8.8),0.13,silver)
  }
  const posts = [[-12.1,60.6],[-10.8,74.8],[-2.7,72.2]]
  for (const p of posts) solid(ring(...p,0.52,8), 0, 3.4, concrete)
  for (let i = 1; i < balcony.length; i++) {
    const p = balcony[i-1], q = balcony[i]
    for (const h of [4.48,5.05]) bar(at(p,h),at(q,h),0.084,silver)
    for (let i = 0; i < 3; i++) {
      const v = mix(p,q,i/3)
      bar(at(v,4),at(v,5.08),0.09,steel)
    }
  }
  // Shallow wave rolling toward the canal. Both ends change in span
  // and camber, and the front eave kicks slightly upwards at the ends.
  const arch = [[-9.7,8.2],[-7.2,8.85],[-5.4,9.95],[-3.3,11.8],[-1.6,12.8],
    [0,13.2],[1.6,12.9],[3.6,11.8],[6.4,9.9],[8.7,8.8],[10,8.5]]
  const ribs = arch.map(([s,h]) => [
    [-15.6+s*0.12,65.8+s,h], [-4,63+s*0.93,h+0.55], [4.8,62.7+s*0.74,h-0.35],
  ])
  roof(orange,ribs,0.28,silver)
  for (let i = 1; i < ribs.length; i++) {
    const point = k => {
      const [x,z,h] = ribs[k][0]
      return [x+0.45,z,h-0.5]
    }
    bar(point(i-1),point(i),0.27,steel)
  }
  for (const [i,j,k] of [[0,1,4],[1,6,9]]) {
    const p = at(posts[i],4)
    for (const n of [j,k]) {
      const tip = mix(ribs[n][0],ribs[n][1],0.24)
      bar(p,at(tip,tip[2]-0.24),0.24,silver)
    }
  }
}

// Flights rise to the same +4 m landing. Use masonry cheek walls and
// handrails with a continuous slope either side of the individual treads.
function steps({flight, volume, bar}, a, b, width, count) {
  const dx = b[0]-a[0], dz = b[1]-a[1], length = Math.hypot(dx,dz)
  function point(t, offset) {
    return [a[0]+dx*t-dz*offset/length,a[1]+dz*t+dx*offset/length]
  }
  const run = (s,t,l,r) => [point(s,l),point(t,l),point(t,r),point(s,r)]
  const w = width/2
  const profile = [[0,0]]
  for (let i = 0; i < count; i++) {
    const h = 0.4 + 3.6 * (i+1) / count
    profile.push([i/count,h],[(i+1)/count,h])
  }
  profile.push([1,0])
  flight(t => point(t,-w), t => point(t,w), profile)
  for (const side of [-1,1]) {
    const edge = run(0,1,(w+0.025)*side,(w+0.345)*side)
    volume(edge.map(p=>at(p,0)),edge.map((p,i)=>at(p,i===1||i===2 ? 4.78 : 1.18)),concrete)
    const offset = (w+0.1)*side
    bar(at(point(0,offset),1.42),at(point(1,offset),5.02),0.1,silver)
    for (const t of [0.04,0.5,0.96]) {
      const p = point(t,offset)
      bar(at(p,1.1+t*3.6),at(p,1.42+t*3.6),0.09,steel)
    }
  }
}

export function approach(g) {
  const {solid, volume, roof, bar} = g
  // Drop-off facing north, with one detached upper fold.
  roof(yellow,[
    [[33,17.1,5.7],[35,25.1,8.1],[34.7,32,8.7]],
    [[49.4,21,7.45],[48.5,29.6,11.1],[44.7,35,10.8]],
  ])
  roof(yellow,[
    [[35.9,25.4,8.05],[36.6,32,11.45]],
    [[48.2,29.6,11.04],[46.6,37.2,14]],
  ])
  for (const [x,z,h] of [[36.3,28.4,7.9],[45.2,29.9,10]]) {
    solid(ring(x,z,0.68,8),0,h-1.6,concrete)
    bar([x,z,h-1.8],[x-0.6,z-6,h-1.9],0.32,steel)
    bar([x,z,h-1.8],[x,z+2.1,h+0.3],0.37,steel)
    bar([x,z,h-1.8],[x+1.25,z+5.4,h+1],0.35,steel)
  }
  steps(g,[40.5,34.4],[34.5,49.48],5.3,21)
  steps(g,[17.1,96.5],[18.6,88.4],2.35,18)
  // Retaining wall falls away from the cafe toward the garden path.
  const bank = [[9.9,77.2,3.88],[16.8,83,3.88],[15.9,92.6,2.12],[14,97.7,0.38],
    [10.4,96.6,0.52],[6.5,92,1.35],[4.5,88.4,2.36],[6,83.8,3.18]]
  volume(bank.map(p => at(p,0)),bank,0xa99e8c,0x84a455)
  bar([6,83.8,3.18],[4.5,88.4,2.36],0.26,concrete)
  bar([4.5,88.4,2.36],[6.5,92,1.35],0.26,concrete)
}
