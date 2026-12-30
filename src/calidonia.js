import {bacDriveway,bacApron} from './bac_apron.js'
import {basilicaForecourt,basilicaForecourtOwner} from './basilica_forecourt.js'
import {mexicoTree,mexicoTreeOwner,mexicoTrees} from './mexico_trees.js'

// Original fixture geometry and code: CC0-1.0.
// Positions and approaches: © OpenStreetMap contributors, ODbL-1.0.
// https://www.openstreetmap.org/copyright
// https://opendatacommons.org/licenses/odbl/1-0/
// Geofabrik Panama 2026-12-26, pinned in SOURCES.md.
// C1 #18. Support positions, head counts and heights are estimates.
// Each head faces the preceding node on its incoming way.
// One Calle 36 ribbon owns both installations across the block.
const signalJunctions = new Map([
  [386987699, [
    [[-1632.944, -155.8036], [ // Avenida Cuba, n317441292 v23
      [[-1628.5, -145.5], [-1580.2698, -125.875], 3.65], // Calle 36 w386987699 v3
      [[-1638, -168], [-1595.4782, -221.0029], 3.85]      // Avenida Cuba w619834153 v12
    ]],
    [[-1523.7357, -93.7675], [ // Avenida Justo Arosemena, n3903298865 v5
      [[-1512, -94.5], [-1490.0419, -74.8105], 3.65], // Calle 36 w28878157 v10
      [[-1536.5, -92], [-1533.8637, -75.9718], 3.85]  // Avenida Justo Arosemena w265035144 v11
    ]]
  ]],
  [386567272, [
    [[-1199.4101, -169.3412], [ // Avenida 5a Sur, n317441115 v9
      [[-1197, -161], [-1121.2675, -121.5947], 3.85], // Calle 39 w386567272 v3
      [[-1202, -178], [-1163.1759, -232.8262], 3.65], // Avenida 5a Sur w561329246 v1
      [[-1208, -168], [-1237.8105, -102.2285], 3.65]  // Avenida 5a Sur w561329247 v1
    ]]
  ]],
  [28878137, [
    [[-1521.195504, -351.777541], [ // Avenida Cuba, n317441107 v27
      [[-1512.5, -353], [-1442.074248, -306.530671], 3.65],   // Calle 39 w28878137 v12
      [[-1524.5, -359.5], [-1485.060348, -415.926121], 3.85] // Avenida Cuba w28878053 v48
    ]],
    [[-1411.81133, -290.106423], [ // Avenida Justo Arosemena, n317441114 v24
      [[-1403, -291.5], [-1368.616292, -265.608301], 3.65], // Calle 39 w28878137 v12
      [[-1408, -282], [-1449.211106, -224.188227], 3.85]    // Avenida Justo Arosemena w386989162 v5
    ]]
  ]]
])

// Hinge setbacks, leaf dimensions and the parked open positions are estimates.
const gates = new Map([
  // Calles 33–35. Two permissive gates and one without an access tag.
  // These parked leaves do not imply the entrance or the road is public.
  [146798999, [{node: [-1462.242196, 99.032135], side: 1, opensBack: true}]], // n12242506163
  [265035155, [{node: [-1345.424252, 180.810515], side: -1, setback: 4.94, opensBack: true, segment: 3, leafLength: 3.3}]], // n14430784764
  [1246878771, [{node: [-1506.185009, 166.907969], side: 1}]], // n14431702380
  [1309108770, [{node: [-1627.2587, -57.2913], side: -1, setback: 3.45}]], // n14290807181 v2, way v4
  [1449281338, [{node: [-1209.9999, -268.5945], side: 1}]], // n13293697218 v3
  [1323034169, [{node: [-1189.733, -257.0146], side: -1}]], // n13293697219 v3
  [1323034165, [{node: [-1460.603687, -432.062806], side: -1, setback: 3.75, opensBack: true}]], // n14287622799 v1, way v2
  // The tile uses 4 m ribbons for all three ways. Leaf lengths are bounded
  // estimates for the service street, parking aisle and narrow driveway.
  [146798975, [{node: [-1409.7, -105.5797], side: -1, opensBack: true, segment: 1, leafLength: 3.5}]], // n14411107976 v1
  [1583850764, [{node: [-1493.9347, -67.8648], side: 1, leafLength: 2.8}]], // n14411170453 v2
  [1586577180, [{node: [-1509.1871, -182.193], side: -1, opensBack: true, leafLength: 2.2}]], // n14431489564 v1
  // Perejil hardware, dimensions and arm poses are illustrative estimates.
  // Access is unspecified except at n11419828404 (access=no), shown closed.
  [600407152, [ // Calle José Moisés Abadi v5
    {node: [-1773.0969, -780.8762], side: -1, segment: 1, leafLength: 4.9, closed: true}, // n11419828404 v2
    {node: [-1648.6473, -635.2368], side: 1, segment: 7, opensBack: true} // n5709288235 v3
  ]],
  // n1613904557 v4 is shared with w148286758. The hinge clears the wider verge.
  [1568985178, [{node: [-1694.6355, -554.5534], side: 1, setback: 4.9}]]
])

// Standalone OSM points. Owners, fixture dimensions and rendered placements
// are estimates. The verge lift follows the tile's pavement lift less 8 cm.
// Justo's 9 m tile width renders as 11 m of pavement on this block.
const stops = new Map([
  [386989162, {node: [-1423.1929, -255.1012], segment: 0, width: 11, lift: 0}], // n3578426437 v5, Metro Santo Tomas
  [619834152, {node: [-1591.8053, -463.3629], segment: 1, width: 10, lift: .39}] // n3578426438 v1, Bella Vista I
])

function direction([x,z],[u,v]) {
  const length = Math.hypot(u-x,v-z)
  return [(u-x)/length,(v-z)/length]
}

function frame([x,z],[dx,dz]) {
  return (across,y,along) => [x-dz*across+dx*along,y,z+dx*across+dz*along]
}

function box(batch,at,left,right,back,front,low,high,color,ground) {
  const corners = [[left,back],[right,back],[right,front],[left,front]]
  const top = corners.map(([r,f]) => at(r,high,f))
  const bottom = corners.map(([r,f]) => {
    const p = at(r,low,f)
    if(ground) p[1] = ground(p[0],p[2])-.025
    return p
  })
  batch.tint(color)
  batch.quad(...top)
  for(let i=0;i<4;i++) {
    const j=(i+1)%4
    batch.quad(top[i],bottom[i],bottom[j],top[j])
  }
}

function signal(batch,ground,junction,base,approach,height) {
  const at = frame(base,direction(junction,approach))
  const y = ground(...base)
  box(batch,at,-.14,.14,-.14,.14,y,y+.13,0x888981,ground)
  box(batch,at,-.065,.065,-.065,.065,y+.13,y+height-.09,0x687579)
  box(batch,at,-.145,.145,.045,.235,y+height-.81,y+height,0x323a3c)
  const lenses = [0x654044,0x685637,0x3b5650]
  for(const [i,color] of lenses.entries()) {
    const h=y+height-.155-i*.25
    const rim=j=>at(.087*Math.cos(j*Math.PI/4),h+.087*Math.sin(j*Math.PI/4),.237)
    batch.tint(color)
    for(let j=1;j<7;j++) batch.triangle(rim(0),rim(j+1),rim(j))
  }
}

function gate(batch,ground,points,{node,side,setback=2.45,opensBack=false,segment=0,leafLength=2.55,closed=false}) {
  // Project the mapped station onto its rendered segment.
  const start = points[segment], end = points[segment+1]
  const [dx,dz] = direction(start,end)
  const along = (node[0]-start[0])*dx+(node[1]-start[1])*dz
  const [x,,z] = frame(start,[dx,dz])(side*setback,0,along)
  const parkedDirection = opensBack ? [-dx,-dz] : [dx,dz]
  const at = frame([x,z],parkedDirection)
  const y = ground(x,z)
  box(batch,at,-.15,.15,-.15,.15,y,y+.14,0x888981,ground)
  box(batch,at,-.085,.085,-.085,.085,y+.14,y+1.04,0x666d68)
  const arm = closed ? frame([x,z],[side*dz,-side*dx]) : at
  const tip = leafLength-.26
  box(batch,arm,-.045,.045,.025,tip,y+.79,y+.98,0xa49162)
  box(batch,arm,-.045,.045,tip,leafLength,y+.79,y+.98,0xd4c8a6)
}

function stop(batch,ground,points,{node,segment,width,lift}) {
  const start = points[segment]
  const [dx,dz] = direction(start,points[segment+1])
  const across = (node[1]-start[1])*dx-(node[0]-start[0])*dz
  const side = Math.sign(across)
  const foot = .12
  const outward = Math.max(0,width/2+.30+Math.SQRT2*foot-Math.abs(across))
  const base = [node[0]-side*dz*outward,node[1]+side*dx*outward]
  const at = frame(base,[side*dz,-side*dx])
  const surface = (x,z) => ground(x,z)+lift
  const y = surface(...base)
  box(batch,at,-foot,foot,-foot,foot,y,y+.12,0x888981,surface)
  box(batch,at,-.04,.04,-.04,.04,y+.12,y+1.68,0x68716e)
  box(batch,at,-.21,.21,-.026,.026,y+1.53,y+1.90,0xbebeb2)

  // Shallow abstract bus relief on the road-facing side of the panel.
  box(batch,at,-.145,.145,.026,.039,y+1.665,y+1.815,0x555e5a)
  batch.tint(0xbebeb2)
  for(const x of [-.09,0,.09]) {
    const point = (r,h) => at(x+r,y+h,.040)
    batch.quad(point(-.033,1.735),point(-.033,1.79),point(.033,1.79),point(.033,1.735))
  }
  batch.tint(0x4e5552)
  for(const x of [-.086,.086]) {
    const rim = i => at(x+.028*Math.cos(i*Math.PI/4),y+1.64+.028*Math.sin(i*Math.PI/4),.034)
    for(let i=1;i<7;i++) batch.triangle(rim(0),rim(i+1),rim(i))
  }
}

// C1 #18, w696991672 v4 (covered=yes). The tile simplifies nine mapped
// vertices to seven, dropping the service crossings within segments 2 and 5.
// Stations are metres along those rendered segments, checked against the
// full service alignments. Gaps also leave open approaches at both walls.
const maternityRoofRuns = [
  [0,2.6,4,-1],
  [1,3.6,18.6,1],
  [2,.65,8.9,1],
  [2,16.1,22.8,1],
  [3,.65,39.5,1],
  [5,7.3,19,1]
]

function maternityCanopy(batch,points,ground) {
  for(const [segment,start,end,side] of maternityRoofRuns) {
    const at = frame(points[segment],direction(points[segment],points[segment+1]))
    const left = side<0 ? -1.53 : -1.1
    const right = side>0 ? 1.53 : 1.1
    const post = side*1.25
    const pitch = .085
    const height = along => {
      const [x,,z] = at(0,0,along)
      return ground(x,z)+3.12
    }
    const bays = Math.ceil((end-start)/4.6)
    for(let i=0;i<bays;i++) {
      const a = start+(end-start)*i/bays
      const b = start+(end-start)*(i+1)/bays
      const ya = height(a), yb = height(b)
      const sheet = (across,y,along) =>
        at(across,ya+(yb-ya)*(along-a)/(b-a)-side*across*pitch+y,along)
      const panel = (l,r,from,to,low,high,color) => {
        box(batch,sheet,l,r,from,to,low,high,color)
        batch.quad(sheet(r,low,from),sheet(l,low,from),sheet(l,low,to),sheet(r,low,to))
      }

      // Estimated standing-seam metal, a low-edge gutter and steel framing.
      panel(left,right,a,b,0,.055,0xa5b8b7)
      const gutter = side*1.47
      panel(gutter-.055,gutter+.055,a,b,-.075,.07,0x627878)
      panel(post-.065,post+.065,a,b,-.22,-.10,0x526665)
      for(let s=a+.35;s<b-.12;s+=.7) {
        box(batch,sheet,left+.03,right-.03,s,s+.018,.055,.077,0x8ca1a0)
      }

      const mid = (a+b)/2
      const top = sheet(post,-.10,mid)[1]
      const [x,,z] = at(post,0,mid)
      const base = ground(x,z)
      box(batch,at,post-.12,post+.12,mid-.12,mid+.12,base,base+.14,0x999a8e,ground)
      box(batch,at,post-.065,post+.065,mid-.065,mid+.065,base+.14,top,0x526665)
      panel(left+.12,right-.12,mid-.07,mid+.07,-.13,0,0x526665)
    }
  }
}

export function calidoniaFurniture(batch,id,points,ground) {
  // Each installation is owned by one street ribbon.
  if(id===bacDriveway) bacApron(batch,ground)
  if(id===basilicaForecourtOwner) basilicaForecourt(batch,ground)
  if(id===mexicoTreeOwner) {
    for(const tree of mexicoTrees) mexicoTree(batch,ground,tree)
  }
  if(id===696991672) maternityCanopy(batch,points,ground)
  for(const [junction,heads] of signalJunctions.get(id) ?? []) {
    for(const [base,approach,height] of heads) signal(batch,ground,junction,base,approach,height)
  }
  for(const fixture of gates.get(id) ?? []) gate(batch,ground,points,fixture)
  const marker = stops.get(id)
  if(marker) stop(batch,ground,points,marker)
}
