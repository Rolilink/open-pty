import { masonry } from './geometry.js'

// Estadio Nacional Rod Carew. OSM contributors, ODbL 1.0. See beisbol.md.
// Local [east, south] metres around the enclosing circle of w1313061742.
const pitch = [
  [-51.61,-49.51],[-47.86,-37.06],[-53.73,-24.34],[-56.73,-8.34],[-56.49,2.4],
  [-52.53,19.96],[-42.96,33.91],[-47.74,38.4],[-37.96,48],[-27,55.25],
  [-15.02,60.13],[-4.43,62.39],[-0.45,62.11],[-0.47,59.87],[2.8,57.51],
  [16.7,56.29],[32.64,49.87],[40.03,44.7],[52.45,32.51],[60.74,18],
  [74.31,14.89],[76.25,1.32],[76.55,-12],[74.2,-25.04],[69.62,-37.06],
  [64.9,-45.26],[56.79,-55.07],[45.43,-64.89],[37.17,-70.31],[27.29,-74.12],
  [15.49,-76.91],[1.63,-77.34],[-11.49,-75.43],[-25.36,-70.9],[-37.6,-63.87],
  [-44.38,-57.27]
]
const clay = [
  [-13.24,40.73],[19.65,29.67],[18.55,19.7],[15.81,10.91],[11.47,4.98],
  [4.31,-0.21],[-2.1,-2.92],[-7.11,-3.95],[-13.82,-4.4],[-17.51,-3.73],
  [-23.71,-0.58],[-31.15,4.32],[-21.12,37.21],[-22.75,38.82],[-23.19,41.02],
  [-22.16,43.22],[-20.53,44.61],[-18.91,45.49],[-16.77,45.49],[-15.37,44.68],
  [-14.12,43.22]
]
const diamond = [
  [-14.27,38.16],[3.28,32.38],[3.57,30.62],[4.17,29.45],[5.42,28.5],
  [-0.03,9.61],[-1.58,9.31],[-2.99,8.58],[-3.79,7.18],[-22.53,13.05],
  [-22.45,14.51],[-23.19,15.76],[-24.37,16.78],[-19.21,35.31],[-17.22,35.31],
  [-15.3,36.18]
]

// Sections from the left-field corner round home to the right-field corner.
// Each row pairs the lower bowl edge with the back of the upper deck.
const sections = [
  [-47.86,-37.06,-91.9,-68.13],[-51,-30.2,-100.25,-53.67],
  [-53.73,-24.34,-106.66,-37.92],[-55.3,-16,-110.12,-21.99],
  [-56.73,-8.34,-111.44,-5.57],[-56.49,2.4,-109.75,11.91],
  [-54.6,11,-105.58,27.62],[-52.53,19.96,-98.84,43.31],
  [-47.6,27.2,-90.4,58.22],[-45.6,30.1,-81.5,68.1],
  [-46.8,39.32,-72.71,78.02],[-37.96,48,-59.5,88.5],
  [-27,55.25,-46.6,96],[-15.02,60.13,-33.2,101.2],
  [-4.43,62.39,-19.71,104.52],[2.8,57.51,-.91,105.92],
  [10,56.87,9.5,105.6],[16.7,56.29,19.95,105.27],
  [24.7,53.08,37.62,101.1],[32.64,49.87,54.02,94.37],
  [40.03,44.7,68.49,85.84],[46.2,38.6,81.17,74.77],
  [52.45,32.51,96.35,59.08],[56.8,25,103,46],[60.74,18,109.55,32.97]
]

const chalk = 0xfff7dc, wall = 0xe2ded0, concrete = 0xb3b5ae, shade = 0x646e74
const glass = 0x334555, navy = 0x1b354b, steel = 0x657582, ochre = 0xc87c51
const mix = (a,b,f)=>a+(b-a)*f
const at = ([x,z],y)=>[x,y,z]
const bearing = (x,z)=>Math.atan2(x,z)*180/Math.PI

// Rotate a component so +Z looks into the ballpark.
function inward(g,x,z,draw) {
  g.turn(x,z,bearing(-x,-z),draw)
}

function field(T,g) {
  function surface(color,ring,y) {
    const path = ring.map(([x,z])=>new T.Vector2(x,z))
    for (const [a,b,c] of T.ShapeUtils.triangulateShape(path,[])) {
      g.face(color,at(ring[c],y),at(ring[b],y),at(ring[a],y))
    }
  }
  // Cut alternating mowing lanes from the turf. The perimeter visible
  // between the grass and the padded wall forms the warning track.
  // Use the same vertices at the two small backstop notches as the seats.
  const track = [pitch[0],...sections.map(([x,z])=>[x,z]),...pitch.slice(20)]
  surface(0xb37451,track,.18)
  const lawn = pitch.filter((_,i)=>i!==7 && i!==12 && i!==13)
    .map(([x,z])=>[x*.948,z*.948])
  const across = ([x,z])=>.903*x+.431*z
  function clip(points,edge,side) {
    const result = []
    let a = points.at(-1)
    for (const b of points) {
      const u = side*(across(a)-edge), v = side*(across(b)-edge)
      if ((u<0)!==(v<0)) result.push([mix(a[0],b[0],u/(u-v)),mix(a[1],b[1],u/(u-v))])
      if (v>=0) result.push(b)
      a=b
    }
    return result
  }
  for (let i=-10; i<10; i++) {
    const strip = clip(clip(lawn,i*8,1),(i+1)*8,-1)
    if (strip.length>=3) surface(i%2 ? 0x659c50 : 0x72a859,strip,.23)
  }
  surface(ochre,clay,.29)
  surface(0x679d4d,diamond,.35)
  g.column(ochre,-9.99,.35,23.4,2.76,.24,1.72,20)
  // Home to centre field is 25.5 degrees east of north.
  g.turn(-18.05,40.35,-25.5,()=>{
    g.block(chalk,0,.6,-18.44,.68,.05,.22)
    const d = 27.432/Math.SQRT2
    for (const side of [-1,1]) {
      g.turn(0,0,side*45,()=>{
        const length = side===1 ? 96.76 : 99.14
        g.block(chalk,0,.38,-length/2,.22,.04,length)
        g.column(0xffcd39,0,.18,-length,.17,16,.14,6)
      })
    }
    for (const [x,z] of [[0,0],[d,-d],[-d,-d],[0,-2*d]]) {
      g.turn(x,z,45,()=>g.block(chalk,0,.43,0,.64,.13,.64))
    }
    for (const side of [-1,1]) {
      for (const edge of [-1,1]) {
        g.block(chalk,side*.96+edge*.61,.34,0,.095,.035,1.85)
        g.block(chalk,side*.96,.34,edge*.92,1.22,.035,.095)
      }
    }
  })

  // Outfield fence from the first-base corner back to the third-base line.
  for (let i=19; i<=36; i++) {
    const [x,z] = pitch[i%36], [u,v] = pitch[(i+1)%36]
    const length = Math.hypot(u-x,v-z)
    g.turn((x+u)/2,(z+v)/2,bearing(z-v,u-x),()=>{
      g.block(i%2 ? 0x214a4a : 0x244c47,0,0,0,length+.12,3.25,.44)
      g.block(0xeec75a,0,3.25,0,length+.13,.16,.5)
    })
  }
}

function floodlights(g,x,z,y,width,rows) {
  inward(g,x,z,()=>{
    g.block(steel,0,y,0,width,rows*.72,.52)
    for (let i=0; i<rows; i++) {
      for (let j=-1;j<=1;j++) {
        g.panel(0xfffbe5,j*width/3,y+.11+i*.72,.28,width/3-.26,.47)
      }
    }
  })
}

function outfield(g) {
  // Two open-frame light towers. The bulk of the lights sit on the roof.
  for (const [x,z] of [[-32,-72],[74,-35]]) {
    inward(g,x,z,()=>{
      for (const side of [-1,1]) {
        g.column(steel,side*1.75,0,0,.34,34,.23,6)
      }
      for (let i=0;i<=8;i++) {
        const y=1.7+4*i, x=i%2 ? -1.75 : 1.75
        g.block(steel,0,y,0,3.5,.24,.29)
        if (i<8) {
          const brace = [[x,y,.16],[x,y+.3,.16],[-x,y+4.3,.16],[-x,y+4,.16]]
          g.face(steel,...brace)
          g.face(steel,...brace.reverse())
        }
      }
    })
    floodlights(g,x,z,34,10,4)
  }
  inward(g,14,-82,()=>{
    for (const x of [-7,0,7]) g.block(steel,x,0,0,.75,8,.88)
    g.block(navy,0,6,0,20,10,1.15)
    g.panel(0x15202b,0,6.5,.6,19,9)
    g.block(wall,0,16,0,20.6,.3,1.7)
  })
  inward(g,37,-75,()=>g.block(0x203f37,0,0,0,18,9,.63))
}

// Fractional depth through a radial section, from backstop to concourse.
function point([x,z,u,v],d,y) {
  return [mix(x,u,d),y,mix(z,v,d)]
}

function stands(g) {
  for (let i=0;i<sections.length-1;i++) {
    const a = sections[i], b = sections[i+1]
    const press = i>=10 && i<14
    const covered = i>=2 && i<22 && !press
    // From one section profile point to the next. Increasing depth faces
    // the sky, increasing height faces the field.
    function band(color,d,y,e,h,from=0,to=1) {
      function p(t,r,level) {
        const [x,,z] = point(a,r,level), [u,,v] = point(b,r,level)
        return [mix(x,u,t),level,mix(z,v,t)]
      }
      g.face(color,p(from,d,y),p(from,e,h),p(to,e,h),p(to,d,y))
    }
    function tier(start,end,low,high,rows,colors) {
      for (let j=0;j<rows;j++) {
        const d=mix(start,end,j/rows), e=mix(start,end,(j+1)/rows)
        const y=mix(low,high,j/rows), h=mix(low,high,(j+1)/rows)
        band(colors[j%2],d,y,e,h)
        band(colors[2],d,y+.03,mix(d,e,.19),mix(y,h,.19)+.03)
      }
      band(concrete,start,low+.09,end,high+.09,.01,.092)
      if (i%2===0) band(glass,mix(start,end,.55),mix(low,high,.55)+.13,
        mix(start,end,.76),mix(low,high,.76)+.13,.08,.28)
    }
    band(navy,0,0,0,1.45)
    if ((i>=6 && i<9) || (i>=15 && i<18)) {
      // A shaded dugout opening under the field-side lip on each baseline.
      band(0x152333,-.002,.32,-.002,1.4)
      band(navy,-.012,1.4,-.012,1.65)
      band(0x49616d,-.012,1.65,.05,1.65)
    }
    band(wall,0,1.45,.045,1.45)
    tier(.045,.5,1.45,10.8,10,[0x345d82,0x3a6587,0x294663])
    band(concrete,.5,10.8,.57,10.8)
    band(wall,.57,10.8,.57,11.6)
    band(glass,.57,11.6,.57,14)
    band(wall,.57,14,.57,14.65)
    band(shade,.57,14.65,.51,14.65)
    band(wall,.51,14.65,.51,15.25)
    if (press) {
      band(wall,.51,15.25,.57,15.25)
      for (const y of [15.25,19.25]) {
        band(glass,.57,y,.57,y+2.6)
        band(wall,.57,y+2.6,.57,y+4)
        for (let j=1;j<6;j++) band(concrete,.568,y,.568,y+2.6,j/6,j/6+.014)
      }
      band(wall,.57,23.25,.57,25)
      band(0xa34e40,.57,25,.57,25.42)
      band(0xe4e5dd,.57,25.42,1,25.42)
      band(wall,1,25.42,1,22)
    } else {
      tier(.51,.95,15.25,22,7,[0xbdc1bd,0xc9cbc5,0x8d969a])
      band(concrete,.95,22,1,22)
    }

    // Exposed concrete frame with recessed concourse galleries.
    band(concrete,1,22,1,20.95)
    band(shade,1,20.95,.915,19.2)
    band(0x4b5152,.915,19.2,.915,0)
    for (const y of [5.3,11.5,16]) {
      band(concrete,.919,y+.85,.919,y)
      band(0x8e6350,.919,y+1.65,.919,y+.85)
    }
    const [x,,z] = point(a,.984,0)
    inward(g,x,z,()=>g.block(concrete,0,0,0,1.58,21.6,1.95))
    const [u,,v] = point(a,.565,0)
    inward(g,u,v,()=>g.block(wall,0,10.8,0,.68,press ? 14.4 : 3.9,.66))

    if (covered) {
      // Thin cantilevered eave above the upper seats with inset soffit.
      band(i%2 ? 0xbfcbd0 : 0xc8d1d3,.49,27.1,1,26.1)
      band(steel,1,26.1,1,25.54)
      band(0x8e999e,1,25.54,.49,26.54)
      band(wall,.49,26.54,.49,27.1)
      band(steel,.49,25.99,.49,26.54,0,.065)
      band(steel,.49,26,1,25,0,.065)
      const [px,,pz] = point(a,.97,0)
      g.column(steel,px,22,pz,.36,3.8,.36,6)
      if (i===9 || i===21) {
        const [x,,z] = point(b,.97,0)
        g.column(steel,x,22,z,.36,3.8,.36,6)
      }
      if ([2,9,14,21].includes(i)) {
        const end = i%2===0 ? a : b
        const cap = [point(end,.49,26.54),point(end,.49,27.1),
          point(end,1,26.1),point(end,1,25.54)]
        g.face(steel,...(i%2===0 ? cap.reverse() : cap))
      }
      if (i%2===0) {
        const [ax,,az] = point(a,.52,0), [bx,,bz] = point(b,.52,0)
        floodlights(g,(ax+bx)/2,(az+bz)/2,27,6.4,3)
      }
    }
    // Finish exposed cut faces at the two ends of the grandstand and
    // either side of the press box interruption.
    if (i===0 || i===23) {
      const end = i===0 ? a : b
      const side = pts=>g.face(concrete,...(i===0 ? pts.reverse() : pts))
      side([point(end,0,0),point(end,0,1.45),point(end,.5,10.8),point(end,.5,0)])
      side([point(end,.5,0),point(end,.5,10.8),point(end,.57,10.8),point(end,.57,0)])
      side([point(end,.57,0),point(end,.57,15.25),point(end,.915,21.45),point(end,.915,0)])
      side([point(end,.51,14.65),point(end,.51,15.25),point(end,.57,16.17),point(end,.57,14.65)])
      side([point(end,.57,15.25),point(end,.57,16.17),point(end,.95,22),point(end,.915,21.45)])
      side([point(end,.915,19.2),point(end,.915,21.45),point(end,.95,22),
        point(end,1,22),point(end,1,20.95)])
      for (const d of [.22,.37,.58,.74,.898]) {
        const [x,,z]=point(end,d,0)
        g.column(wall,x,0,z,.43,d<.5 ? d*20+.45 : d*15+6.5,.43,6)
      }
    }
    if (i===10 || i===13) {
      const end = i===10 ? a : b
      const pts = [point(end,.57,15.25),point(end,.57,25.42),
        point(end,1,25.42),point(end,1,22)]
      g.face(wall,...(i===10 ? pts.reverse() : pts))
    }
  }
  // Recessed entry and service core under the press box, backed by the
  // projecting stepped centre of the mapped stadium footprint.
  g.turn(0,0,-27.3,()=>{
    g.block(0xb6a47f,0,0,104,60,18,6.6)
    for (const side of [-1,1]) {
      for (const y of [1,6.4,11.8]) {
        g.panel(shade,side*21.5,y,107.35,15,4)
        for (let j=1;j<6;j++) g.panel(concrete,side*(14+2.5*j),y,107.4,.28,4)
      }
    }
    g.block(0xe1d29f,0,0,109,26,20,6)
    g.block(steel,0,20,109,27,.56,6.8)
    for (let i=-2;i<=2;i++) {
      g.panel(glass,i*4.8,0,112.04,3,4)
      for (const y of [5.1,9.3,13.5]) g.panel(glass,i*4.8,y,112.04,2.25,2.7)
    }
  })
}

const name = 'Estadio Nacional Rod Carew'
const osm = 'https://www.openstreetmap.org/way/'
const commons = 'https://commons.wikimedia.org/wiki/File:'
const sources = [
  ...[1313061742,179147526,805806990,805806991,805806992,805806993].map(id=>osm+id),
  'https://en.wikipedia.org/wiki/Rod_Carew_National_Stadium',
  'https://en.wikipedia.org/wiki/Baseball_field',
  commons+'Estadio_Rod_Carew%2C_Panam%C3%A1.jpg',
  commons+'Estadio_Rod_Carew_Inside.jpg',
  commons+'Rodcarew.jpg',
  commons+'Celebraci%C3%B3n_de_la_Victoria_-_Juego_5_de_la_Serie_Final_del_B%C3%A9isbol_Juvenil_2023_en_el_Estadio_Rod_Carew.jpg'
]

export function build(THREE) {
  const g = masonry(THREE,0)
  field(THREE,g)
  stands(g)
  outfield(g)
  return [{
    name,lat:9.041555057,lon:-79.545403803,heightM:36.88,heightBasis:'Model estimate',
    replaces:['w179147526'],object:g.finish(name),sources:[...sources]
  }]
}
