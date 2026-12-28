import { edge, grille, shell, sign, veneer } from './details.js'

const cream = 0xeee7d5, white = 0xf8f7ef, trim = 0xbfc7c6
const dark = 0x24333d, glass = 0x365766, red = 0xba3032, blue = 0x194a85
const tiles = [0xe1d7c8,0xa69581,0xd0bca1,0xc6b297,0xbca997,0x958278]

// Cut parallel standing seams at the hips, even on the municipal block's
// oblique back edge. Each interval terminates at a hip or at the ridge.
function sheets(g, color, a, b, left, right = left) {
  const dx = b[0]-a[0], dz = b[2]-a[2], length = Math.hypot(dx,dz)
  const project = p => ((p[0]-a[0])*dx+(p[2]-a[2])*dz)/(length*length)
  const mix = (p,q,t) => p.map((v,i) => v+(q[i]-v)*t)
  const ends = [a,left,right,b]
  for (let k=0; k<3; k++) {
    const l = ends[k], r = ends[k+1]
    const start = project(l), end = project(r)
    if (l===r) continue
    const n = Math.max(1,Math.round((end-start)*length/.86))
    for (let i=0; i<n; i++) {
      const lo = i/n, hi = (i+1)/n
      const u = mix(a,b,start+(end-start)*lo), v = mix(a,b,start+(end-start)*hi)
      const p = mix(l,r,lo), q = mix(l,r,hi)
      const paint = color+[0,0x050505,0x020202,0x060606][i%4]
      if (r!==b || i!==n-1) g.face(paint,u,v,q)
      if (l!==a || i!==0) g.face(paint,u,q,p)
      if (i) {
        // A narrow folded return catches the light without overlaying
        // another polygon on the roof plane.
        const fold = ([x,y,z]) => [x+.04*dx/length,y+.045,z+.04*dz/length]
        g.face(color+0x171717,u,fold(u),fold(p),p)
      }
    }
  }
}

function cover(g, x, z, w, d, y, rise, inset, color) {
  g.block(trim,x,y-.18,z,w,.21,d)
  const a = [x-w/2,y+.03,z+d/2], b = [x+w/2,y+.03,z+d/2]
  const c = [x+w/2,y+.03,z-d/2], e = [x-w/2,y+.03,z-d/2]
  const l = [x-w/2+inset,y+.03+rise,z], r = [x+w/2-inset,y+.03+rise,z]
  sheets(g,color,a,b,l,r)
  sheets(g,color,b,c,r)
  sheets(g,color,c,e,r,l)
  sheets(g,color,e,a,l)
  g.block(trim,x,y+rise-.03,z,w-2*inset+.17,.13,.26)
}

function serviceWalls(g,plan,base,paint) {
  for (const i of [1,2,3]) edge(g,plan,i,w => {
    g.panel(base,0,0,.031,w,1)
    const n = Math.floor(w/3.6)
    for (let j=0; j<n; j++) {
      const x = w*((j+.5)/n-.5)
      if (i===2 && j===1) {
        g.panel(dark,x,.035,.063,1.69,2.6)
        g.panel(trim,x,.07,.088,1.51,2.47)
        g.panel(dark,x,.08,.11,.041,2.45)
        g.block(paint,x,2.72,.34,2.08,.15,.86)
      } else {
        grille(g,x,1.36,.06,2.21,1.28,5,3,paint,glass)
        g.block(cream,x,1.24,.092,2.48,.12,.32)
        g.block(paint,x,2.76,.19,2.48,.115,.54)
      }
    }
  })
}

export function library(g) {
  const plan = [[-12.401,0],[12.401,0],[12.444,-14.907],[-12.358,-14.907]]
  shell(g,plan,0,3.71,cream)
  serviceWalls(g,plan,0xad947c,white)
  cover(g,.02,-7.45,25.87,16.02,3.86,1.94,5.1,0x697f83)
  g.block(white,0,3.24,.4,24.9,.36,1.13)
  const pattern = [0xceac8c,0xe2cdb8,0xa58269,0x72554a,0xdbc5ae,0xb89071]
  for (const side of [-1,1]) {
    g.panel(0xb7a796,side*6.5,0,.033,11.8,1.54)
    veneer(g,pattern,side*6.5,.015,.059,11.8,1.51,11,19)
    g.block(cream,side*6.5,1.5,.082,11.8,.09,.24)
    for (let i=0; i<4; i++) {
      const x = side*(2.39+i*2.791)
      const sill = side<0 && !i ? .83 : 1.62
      g.panel(trim,x,sill-.05,.124,2.46,3.23-sill)
      grille(g,x,sill,.15,2.31,3.11-sill,8,Math.round((3.11-sill)/.31),white,glass)
      g.block(white,x,sill-.095,.156,2.58,.081,.29)
      g.block(cream,side*(3.78+i*2.79),0,.083,.201,3.24,.235)
    }
  }
  g.block(cream,0,2.28,.154,2.14,.96,.355)
  sign(g,'BIBLIOTECA PUBLICA',dark,0,2.85,.35,.11)
  sign(g,'LUCAS BARCENA',dark,0,2.61,.35,.135)
  g.block(trim,0,.023,.066,1.22,2.315,.205)
  g.panel(dark,0,.098,.186,1.07,2.133)
  g.panel(0x526465,0,1.235,.213,1.04,.961)
  g.panel(trim,0,1.15,.235,1.095,.059)
  g.block(0xd5cabc,0,0,.66,3.45,.07,1.38)
  // Hinged grille, open toward the intersection.
  g.turn(-.62,.2,-68, () => {
    for (let i=0; i<=5; i++) g.block(white,.238*i,.07,0,.035,2.251,.039)
    for (let j=0; j<=8; j++) g.block(white,.595,.07+j*.277,.006,1.22,.034,.045)
  })
}

function flag(g) {
  g.column(trim,0,0,0,.064,7.42,.046)
  g.column(0xd6a046,0,7.42,0,.096,.13,.056)
  // Both faces of a folded cloth, including the two five-pointed stars.
  const point = (x,y,d=0) => [x,6.63+y-.105*x, d+.15*Math.sin(x*Math.PI/.99)]
  const both = (paint,...p) => {
    g.face(paint,...p)
    g.face(paint,...p.reverse())
  }
  for (let i=0; i<4; i++) {
    const x = .495*i, u = x+.495
    both(i<2 ? blue:white,point(x,-.66),point(u,-.66),point(u,0),point(x,0))
    both(i<2 ? white:red,point(x,0),point(u,0),point(u,.66),point(x,.66))
  }
  for (const [x,y,color] of [[.495,.33,blue],[1.485,-.33,red]]) {
    for (const side of [-1,1]) {
      // Interpolate each facet linearly, as on the cloth itself.
      const star = (u,v) => [x+u,6.63+y+v-.105*(x+u), Math.sign(y)*.15*(1-Math.abs(u)/.495)+side*.012]
      const ring = Array.from({length:10}, (_,i) => {
        const r = i%2 ? .088 : .204
        return star(Math.sin(i*Math.PI/5)*r, Math.cos(i*Math.PI/5)*r)
      })
      for (let i=0; i<10; i++) {
        const a = ring[i], b = ring[(i+1)%10]
        if (side>0) g.face(color,star(0,0),b,a)
        else g.face(color,star(0,0),a,b)
      }
    }
  }
}

export function municipal(g) {
  // The rear street cuts diagonally across this block. Preserve the full
  // difference in depth between its two party walls.
  const plan = [[-12.227,0],[12.227,0],[15.852,-26.355],[-6.618,-38.874]]
  shell(g,plan,0,3.89,white)
  serviceWalls(g,plan,0xbdaa94,trim)
  shell(g,plan,3.89,.26,trim,0x7a8485)
  const [a,b,c,d] = plan.map(([x,z]) => [x,4.15,z])
  const front = [1.2,5.89,-8], rear = [3.3,5.89,-24]
  sheets(g,0xa1acad,a,b,front)
  sheets(g,0x8c9ea4,b,c,front,rear)
  sheets(g,0x9ba8ae,c,d,rear)
  sheets(g,0x9da8a5,d,a,rear,front)
  g.turn(2.25,-16,-7.48, () => g.block(trim,0,5.83,0,.34,.14,16.46))
  for (const side of [-1,1]) {
    g.panel(0xb19b86,side*6.86,0,.024,10.7,1.34)
    veneer(g,tiles,side*6.86,0,.058,10.66,1.32,7,16)
    for (let j=0; j<3; j++) {
      const x = side*(3.26+3.45*j)
      g.block(cream,x,1.19,.085,3.21,.136,.265)
      g.panel(dark,x,1.326,.099,3.16,1.85)
      for (let k=-1; k<=1; k++) {
        g.panel(k===-1 ? 0x466778:glass,x+k*1.015,1.39,.137,.973,1.69)
        g.panel(0x76949b,x+k*1.015,2.674,.157,.973,.401)
      }
      g.block(white,x,3.077,.21,3.35,.205,.58)
    }
    g.block(trim,side*1.41,0,.13,.145,3.16,.308)
    g.panel(glass,side*.68,.12,.088,1.29,2.91)
    g.block(white,side*.16,.91,.146,.052,.72,.104)
    g.block(trim,side*.69,.14,.149,1.311,.116,.082)
    for (const x of [2.3,5.68]) {
      g.column(0x333735,side*x,0,2.09,.113,.95)
      for (const y of [.33,.68]) g.column(0xedb235,side*x,y,2.09,.119,.145)
    }
  }
  g.block(0xd9d0bc,0,0,.87,4.04,.096,1.82)
  g.block(0x435d69,0,3.15,.85,24.72,.26,2.06)
  g.block(white,0,3.36,1.64,24.74,1.16,.53)
  g.block(blue,0,3.32,1.894,24.79,.115,.079)
  sign(g,'ALCALDÍA DE ARRAIJÁN',blue,0,3.673,1.95,.468)
  g.turn(-7.74,2.21,-17, () => flag(g))
}

// Single open apparatus bay. Keep the recess legible at city scale, with
// the red cab set back under the roof, behind the white fascia.
function engine(g) {
  g.block(0x1c252b,0,.21,-3.83,2.29,.55,7.1)
  g.block(red,0,.64,-3.82,2.53,2.22,7.44)
  g.block(red,0,2.86,-1.21,2.52,.36,2.22)
  g.block(white,0,3.22,-1.21,2.56,.095,2.29)
  g.block(red,0,3.315,-.63,1.51,.18,.28)
  g.block(trim,0,.44,-.073,2.58,.27,.28)
  g.panel(dark,0,.752,-.055,1.21,.86)
  for (let j=0; j<6; j++) g.panel(trim,0,.81+.136*j,-.021,1.13,.044)
  for (const s of [-1,1]) {
    g.panel(0x193446,s*.579,1.86,-.075,1.108,1.13)
    g.panel(white,s*.948,.9,-.042,.44,.279)
    g.block(dark,s*1.36,2.02,-.22,.216,.44,.177)
    g.turn(s*1.265,-3.81,s*90, () => {
      g.panel(trim,0,1.32,.023,7.29,.235)
      g.panel(dark,-s*2.605,1.75,.04,1.78,1.27)
      for (const u of [-2.3,2.36]) {
        const rim = (i,d) => [u+.55*Math.cos(i*Math.PI/6),.62+.55*Math.sin(i*Math.PI/6),d]
        for (let i=0; i<12; i++) {
          g.face(0x272832,rim(i,-.31),rim(i+1,-.31),rim(i+1,.064),rim(i,.064))
        }
        g.disc(0x282930,u,.62,.064,.55)
        g.disc(trim,u,.62,.09,.287)
        g.disc(dark,u,.62,.11,.145)
      }
    })
  }
}

export function station(g) {
  // OSM gives a point only. Leave clearance both to the adjacent mapped
  // town hall and to the bend of the road behind the engine house.
  g.block(white,-3.18,0,1.155,7.13,3.72,15.49)
  g.block(red,-3.18,0,1.175,7.19,1.06,15.55)
  for (const x of [-5.36,-.98]) {
    grille(g,x,1.22,9,1.85,1.68,7,4,white,dark)
    g.block(red,x,1.076,9,2.15,.141,.33)
  }
  g.panel(dark,-3.17,.07,9.01,1.73,2.98)
  grille(g,-3.17,.17,9.056,1.54,2.67,6,6,white,glass)
  g.block(0x8e8e86,3.82,0,1.775,6.83,.071,16.76)
  g.block(0x858588,3.77,0,-6.41,6.87,4.582,.37)
  g.block(white,7.05,0,1.405,.25,4.589,16.07)
  g.panel(0x494849,3.75,.12,-6.186,6.32,3.52)
  for (const x of [.43,7.06]) {
    for (const z of [-6.43,1.52,9.48]) {
      g.block(white,x,.021,z,.297,4.55,.301)
      g.block(red,x,0,z,.361,1.1,.367)
    }
    g.block(red,x,4.11,1.675,.264,.42,15.8)
  }
  g.turn(7.176,1.405,90, () => {
    g.panel(red,0,.09,.026,16.05,.97)
    for (let j=-2; j<=2; j++) grille(g,j*3.12,2.37,.049,2.25,1.041,5,2,trim,glass)
  })
  g.turn(-6.751,1.155,-90, () => {
    for (let j=-2; j<=2; j++) grille(g,j*2.96,1.35,.069,1.87,1.48,5,4,white,glass)
  })
  g.turn(3.86,6.85,0, () => engine(g))
  g.block(white,-3.17,3.4,9.21,7.38,.31,1.51)
  g.block(red,-3.17,3.69,9.81,7.37,.81,.32)
  sign(g,'JULIO A MARTÍNEZ',white,-3.17,3.89,10.011,.333)
  g.block(white,3.78,3.92,9.61,6.97,.65,.51)
  sign(g,'BOMBEROS',red,3.78,4.03,9.92,.407)
  g.block(white,-3.16,3.71,1.165,7.14,.87,15.51)
  g.block(0xa8a598,-3.19,0,9.53,2.32,.105,1.23)
  for (const x of [-6.57,.19]) g.block(red,x,0,8.947,.205,3.413,.184)
  for (const z of [-4.7,-.8,3.1,7]) {
    g.block(0x814045,3.79,4.19,z,6.63,.404,.146)
    g.block(white,3.79,4.047,z,2.33,.143,.27)
  }
  cover(g,.16,1.745,14.41,17.46,4.75,1.67,5.38,0x9f4540)
}
