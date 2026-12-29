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

// Whole 50 m cells. End the blend inside these bounds and preserve
// the original heights at every fine-to-coarse transition.
export function foundationCell(x,z) {
  return (x>=-850&&x< -650&&z>=-650&&z< -450) ||
         (x>=-7900&&x< -7750&&z>=-3050&&z< -2950) ||
         (x>=3800&&x<3850&&z>=-4100&&z< -4000) ||
         (x>=-1500&&x< -1300&&z>=1800&&z<1950) ||
         (x>=-10450&&x< -9900&&z>=-5450&&z< -4900)
}
export function foundation(x,z,y) {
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
