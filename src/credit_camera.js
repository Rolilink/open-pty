// SPDX-License-Identifier: CC0-1.0
import tiles from './block-tiles.json' with {type:'json'}

// A rounded position on a seam can belong to either side. Only allow
// district extensions in a tile that actually ships a block layer.
const districtTiles = new Set(Object.values(tiles).flat())
function blockTile(x,z){
  for(const a of [x-.5,x+.5])for(const b of [z-.5,z+.5]){
    if(districtTiles.has(Math.floor(a/2000)+'_'+Math.floor(b/2000)))return true
  }
  return false
}

// Links from the contributor map address only released models and the
// district survey. Never interpolate an arbitrary URL into scene markup.
export function creditCamera(id,models,project,ground){
  if(id==='credit-americasarco')id='credit-americas'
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
  const central=x>=-5000&&x<=9000&&z>=-9000&&z<=4000
  if(!central&&!blockTile(x,z))return null
  return [id,central?'Panamá Centro':'Open PTY',x,z,325,25,58,ground(x,z)+22]
}
