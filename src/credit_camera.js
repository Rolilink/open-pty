// SPDX-License-Identifier: CC0-1.0
// Links from the contributor map address only released models and the
// district survey. Never interpolate an arbitrary URL into scene markup.
export function creditCamera(id,models,project,ground){
  if(id.startsWith('credit-')){
    const m=models.find(v=>'credit-'+v.id===id)
    if(!m)return null
    const [x,z]=project(m.lon,m.lat)
    const height=m.heightM||18
    const d=m.terrainFollowing?440:Math.max(145,height*2.2)
    return [id,m.name,x,z,d,15,m.terrainFollowing?59:34,(m.groundM??ground(x,z))+height*.44]
  }
  const block=/^block-(-?\d{1,5})_(-?\d{1,5})$/.exec(id)
  if(!block)return null
  const x=+block[1],z=+block[2]
  if(x< -5000||x>9000||z< -9000||z>4000)return null
  return [id,'Panamá Centro',x,z,325,25,58,ground(x,z)+22]
}
