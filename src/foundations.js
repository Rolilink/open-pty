import omar from '../models/skyline/omar.grades.json' with {type:'json'}
import park from '../models/skyline/cinta.grades.json' with {type:'json'}
import balboa from '../models/skyline/balboa.plan.json' with {type:'json'}
import south from '../models/skyline/sur.plan.json' with {type:'json'}

// Ground control in project metres. The building sites require
// narrower transitions than the regional grid can represent.
const cos=.7460553253, sin=.6658839626
export function alongLock(x,z) {
  const a=x+10173,b=z+5178
  return [a*cos+b*sin,a*sin-b*cos]
}
export const lockPoint=(u,v)=>[-10173+cos*u+sin*v,-5178+sin*u-cos*v]
export const smooth=t=>t<=0?0:t>=1?1:t*t*(3-2*t)

// Projected exterior of OSM w157401241, including the narrow east wing.
const church=[[-1457.67,1866.75],[-1405.77,1871.96],[-1405.98,1874.03],
  [-1333.86,1881.28],[-1332.35,1866.54],[-1389.14,1860.83],
  [-1387.65,1846.27],[-1447.52,1840.27],[-1447.24,1837.55],[-1454.62,1836.81]]
// Visitor centre w388289618. Keep the adjacent historic lock datum.
const visitor=[[-7844.59,-3001.43],[-7815.49,-2972.82],[-7786.24,-3002.2],
  [-7794.32,-3010.14],[-7791.01,-3013.47],[-7799.93,-3022.24],
  [-7806.94,-3015.19],[-7819.05,-3027.09]]
// Miramar Plaza w1568902542. Follow the stepped lot. A radial pad
// large enough for both towers would flatten the neighbouring park.
const miramar=[[-786.98,-539.4],[-772,-512.6],[-685.28,-560.43],
  [-697.96,-583.12],[-722.96,-569.34],[-725.25,-573.46]]
// Calidonia. Use separate level sites on the slope across Avenida Perú.
// The archive boundary follows its street fence, including the gate return.
const archivo=[[-2002.50,153.04],[-1978.31,166.84],[-1966.82,146.98],
  [-1966.09,147.40],[-1959.06,135.24],[-1959.99,134.72],[-1948.46,114.79],
  [-1971.77,101.50]]
const loteria=[[-1923.94,130.90],[-1951.73,178.83],[-1890.45,213.89],
  [-1874.75,222.72],[-1866.40,220.49],[-1858.71,218.17],[-1849.17,201.77],
  [-1850.86,194.60],[-1841.32,178.16]]
// Avenida Balboa. Sky and Balboa Point share a party line. The two
// aprons meet at one level. La Ensenada has its own lower datum.
// Discard the closing point before computing segment distances.
const parcel=(id,plan=balboa)=>{
  const site=plan.sites[id]
  return site.footprints[site.parent].p.slice(0,-1)
}
const sky=parcel('skyres'), point=parcel('balboapoint')
const office=parcel('torremar'), ensenada=parcel('ensenada')
// Each pair shares a boundary. Match both pairs to the adjoining Rivage
// apron without adding radial pads or moving the road centre lines.
const southParcels=Object.keys(south.sites).map(id=>parcel(id,south))
function outside(x,z,ring) {
  let inside=false,d=Infinity
  for(let i=0,j=ring.length-1;i<ring.length;j=i++) {
    const [a,b]=ring[j],[c,e]=ring[i],dx=c-a,dz=e-b
    if((b>z)!==(e>z) && x<a+(z-b)*dx/dz) inside=!inside
    const t=Math.max(0,Math.min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)))
    d=Math.min(d,Math.hypot(x-a-t*dx,z-b-t*dz))
  }
  return inside?0:d
}

// Level the courts, basin and pavilions on the waterfront. Express
// each taper as odds against the original height. A single taper gives
// exactly smoothstep. When tapers overlap, the weight of a level apron
// approaches one continuously as the distance to its edge tends to zero.
function parkGrade(x,z,y,pads=park.pads) {
  let total=1,height=y
  for(const {cell:[a,b,c,d],ring,margin,taper,grade} of pads) {
    if(x<a || x>c || z<b || z>d) continue
    const raw=smooth((outside(x,z,ring)-margin)/taper)
    if(!raw) return grade
    const weight=(1-raw)/raw
    total+=weight
    height+=grade*weight
  }
  return height/total
}

// Whole 50 m cells. End the blend inside these bounds and preserve
// the original heights at every fine-to-coarse transition.
export function foundationCell(x,z) {
  return (x>=750 && x<1600 && z>=-3600 && z< -2950 &&
          omar.pads.some(({cell:[a,b,c,d]})=>x>=a&&x<c&&z>=b&&z<d)) ||
         (x>=-1800 && x< -850 && z>=-300 && z<1050 &&
          park.pads.some(({cell:[a,b,c,d]})=>x>=a&&x<c&&z>=b&&z<d)) ||
         (x>=-1150&&x< -1000&&z>=-350&&z< -150) ||
         (x>=-1250&&x< -1050&&z>=-250&&z< -100) ||
         (x>=-1250&&x< -1100&&z>=-150&&z<0) ||
         (x>=-1650&&x< -1350&&z>=150&&z<450) ||
         (x>=-2100&&x< -1750&&z>=0&&z<350) ||
         (x>=-850&&x< -650&&z>=-650&&z< -450) ||
         (x>=-7900&&x< -7750&&z>=-3050&&z< -2950) ||
         (x>=3800&&x<3850&&z>=-4100&&z< -4000) ||
         (x>=-1500&&x< -1300&&z>=1800&&z<1950) ||
         (x>=-10450&&x< -9900&&z>=-5450&&z< -4900)
}
export function foundation(x,z,y) {
  // Parque Omar. Only the surveyed sport surfaces receive level pads.
  // Keep the surrounding running circuit and lawns on the source slopes.
  if(x>=750 && x<=1600 && z>=-3600 && z<=-2950)
    return parkGrade(x,z,y,omar.pads)
  if(x>=-1800 && x<=-850 && z>=-300 && z<=1050)
    y=parkGrade(x,z,y)
  if(x>=-1150&&x<=-1000&&z>=-350&&z<=-150) {
    const d=Math.min(outside(x,z,sky),outside(x,z,point))
    y=6.03+(y-6.03)*smooth((d-8)/17)
  }
  if(x>=-1250&&x<=-1050&&z>=-250&&z<=-100)
    y=6.03+(y-6.03)*smooth((outside(x,z,office)-8)/17)
  if(x>=-1250&&x<=-1100&&z>=-150&&z<=0)
    return 5.75+(y-5.75)*smooth((outside(x,z,ensenada)-8)/21)
  if(x>=-1650&&x<=-1350&&z>=150&&z<=450) {
    let d=Infinity
    for(const ring of southParcels)d=Math.min(d,outside(x,z,ring))
    return 6.08+(y-6.08)*smooth((d-8)/22)
  }
  if(x>=-2100&&x<=-1750&&z>=0&&z<=350) {
    // The footprints are over 27 m apart. Keep both 8 m aprons level
    // even where the two 72 m transition zones overlap across the street.
    const a=smooth((outside(x,z,archivo)-8)/72)
    const b=smooth((outside(x,z,loteria)-8)/72)
    const street=a*b, archive=(1-a)*b, tower=a*(1-b)
    return (y*street+15*archive+14.8*tower)/(street+archive+tower)
  }
  if(x>=-850&&x<=-650&&z>=-650&&z<=-450)
    return 5.25+(y-5.25)*smooth((outside(x,z,miramar)-8)/12)
  if(x>=-7900&&x<=-7750&&z>=-3050&&z<=-2950)
    return 7.86+(y-7.86)*smooth((outside(x,z,visitor)-8)/13)
  // Panamá Viejo. Blend within the two cells around the tower, leaving
  // neighbouring foundations and every coarse boundary untouched.
  if(x>=3800&&x<=3850&&z>=-4100&&z<=-4000)
    return 7.32+(y-7.32)*smooth((Math.hypot(x-3820.739376,z+4059.175163)-13)/7)
  if(x>=-1500&&x<=-1300&&z>=1800&&z<=1950)
    return 4+(y-4)*smooth((outside(x,z,church)-8)/13)
  if(x>=-10450&&x<=-9900&&z>=-5450&&z<=-4900) {
    const [u,v]=alongLock(x,z)
    // The Pedro Miguel outlet water now continues level to the lake.
    // Keep the textured terrain under the two approach surfaces.
    const d=Math.max(-195-u,u-245,Math.abs(v)-50)
    // The underlying bed stays below the independent water surfaces.
    return 15+(y-15)*smooth((d-8)/17)
  }
  return y
}
