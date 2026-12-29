import {Box3,Frustum,Group,Matrix4,Vector3} from 'three'
import {loadSite} from './native.js'

// Cache warm meshes through turns. Outside the padded camera frustum the
// skyline is sufficient. Never upgrade a site just because it is behind
// the pedestrian or directly under an overhead camera.
export function screenDemand(sites) {
  const frame=new Frustum(),clip=new Matrix4()
  const bounds=new Map(sites.map(m=>{
    const box=new Box3(new Vector3(...m.bounds.slice(0,3)),new Vector3(...m.bounds.slice(3)))
    return [m,box.expandByScalar(12)]
  }))
  const visible=m=>frame.intersectsBox(bounds.get(m))
  return camera=>{
    camera.updateMatrixWorld()
    clip.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
    frame.setFromProjectionMatrix(clip)
    return visible
  }
}


// The map and geometry caches have different lifetimes. A lightweight
// group belongs to one site forever, even while a street view displays
// its medium or detailed mesh. A tile finishing late can only populate
// that group. It cannot replace the current foreground selection.
export function skyline(tiles,sites,wake,request=loadSite) {
  const lookup=new Map()
  for(const site of sites) {
    const group=new Group()
    site.object=group
    lookup.set(site.id,{site,group})
  }
  const unused=new Set(lookup.keys())
  const queue=tiles.map(tile=>{
    for(const id of tile.sites) {
      if(!unused.delete(id)||lookup.get(id).site.tile!==tile.key)throw Error('Invalid tile membership '+id)
    }
    return {tile,state:'idle'}
  })
  if(unused.size)throw Error('Missing tile membership')
  let loading=0
  function fill({tile},scene) {
    const contents=new Map(scene.children.map(o=>[o.name,o]))
    const members=tile.sites.map(id=>[lookup.get(id),contents.get(id)])
    if(members.length!==scene.children.length||members.some(([{site},o])=>
      !o?.isMesh||Math.hypot(o.position.x-site.x,o.position.z-site.z,o.position.y-site.groundM)>.01)) {
      throw Error('Inconsistent GLB for '+tile.key)
    }
    for(const [{site,group},mesh] of members) {
      mesh.position.set(0,0,0)
      mesh.castShadow=mesh.receiveShadow=true
      mesh.userData.landmark=site
      group.add(mesh)
    }
  }
  function start(row) {
    loading++
    row.state='loading'
    request(row.tile).then(scene=>{
      fill(row,scene)
      row.state='ready'
    }).catch(()=>{row.state='failed'}).finally(()=>{loading--;wake()})
  }
  return (eye,density)=>{
    // At 3 optical depths under exponential-squared fog less than
    // 0.013% of the original colour remains. Use actual geometry bounds
    // including long promenades, never just the owner's tile centre.
    const visible=[]
    let degraded=false
    for(const row of queue) {
      if(row.state==='ready')continue
      const [x,z,u,v]=row.tile.bounds
      const d=Math.hypot(Math.max(x-eye.x,0,eye.x-u),Math.max(z-eye.z,0,eye.z-v))
      if(d*density>3)continue
      if(row.state==='failed')degraded=true
      else visible.push({row,d})
    }
    for(const {row} of visible.sort((a,b)=>a.d-b.d)) {
      if(loading>=2)break
      if(row.state==='idle')start(row)
    }
    return {waiting:visible.length>0,degraded}
  }
}
