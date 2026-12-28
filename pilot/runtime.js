import {decode,decodeBuildings,focus,detailRange} from './spatial.js'
import {Pool} from './pool.js'

const name=t=>t.x+'_'+t.z
const read=async(path,signal)=>{
  const response=await fetch(path,{signal})
  if(!response.ok)throw Error(path)
  return response.arrayBuffer()
}
const page=id=>'/pilot/'+id
function dispose(mesh){
  mesh.geometry.dispose()
  if(mesh.userData.surface){mesh.material.map.dispose();mesh.material.dispose()}
}

export async function createPilot({manifest,scene,tiles,failed,wake,folder,prepare,rebuild}){
  const index=await (await fetch(page('index'))).json()
  if(index.sha256!==manifest.sha256)throw Error('Mismatched extract')
  const pool=new Pool(read,wake)
  const byName=new Map(manifest.tiles.map(t=>[name(t),t]))
  const live=new Map(),staging=new Map()
  let nearby=new Map(),detail=true,peakUploads=0,coarse=0
  function plan(desired,target,d){
    detail=detailRange(detail,d)
    nearby=focus(index,target.x,target.z)
    const owners=new Set(desired)
    for(const k of nearby.keys())owners.add(byName.get(k))
    const distance=t=>nearby.get(name(t))?.distance??
      Math.hypot((t.x+.5)*manifest.size-target.x,(t.z+.5)*manifest.size-target.z)+500
    return [...owners].sort((a,b)=>distance(a)-distance(b))
  }
  function update(desired,target,d,streetView,nativeSwap){
    const wanted=new Set(desired)
    for(const t of live.keys())if(!tiles.has(t))live.delete(t)
    for(const [t,stage] of staging)if(!wanted.has(t)){
      for(const mesh of stage.meshes){scene.remove(mesh);dispose(mesh)}
      staging.delete(t)
    }
    const priorities=new Map(),leafSets=new Map()
    const need=(path,priority)=>priorities.set(path,priority)
    for(const [rank,t] of desired.entries()){
      const id=name(t),prefix=folder(id)
      if(!tiles.has(t)&&!staging.has(t)){
        need(page(id),rank)
        if(prefix)need('/'+prefix+'/'+t.file,rank)
      }
      const leaves=detail?nearby.get(id)?.pages:null
      if(leaves?.size){
        const list=[...leaves.keys()].sort()
        if(live.get(t)?.version!==list.join(',')) {
          for(const [key,distance] of leaves)need(page(key),.5+distance/100)
        }
        leafSets.set(t,list)
      }
    }
    pool.sync(new Set([...priorities].sort((a,b)=>a[1]-b[1]).map(([id])=>id)))
    let uploads=0,waiting=false
    coarse=0
    for(const t of desired){
      const id=name(t),prefix=folder(id)
      if(!tiles.has(t)){
        if(pool.failed(page(id))||(prefix&&pool.failed('/'+prefix+'/'+t.file))){
          failed.add(t)
          continue
        }
        failed.delete(t)
        waiting=true
        if(uploads||nativeSwap)continue
        if(!staging.has(t)){
          const parent=pool.current.get(page(id))
          const trees=prefix?pool.current.get('/'+prefix+'/'+t.file):null
          if(!parent||prefix&&!trees)continue
          const data=decode(parent)
          const meshes=prepare(t,data,trees,streetView)
          staging.set(t,{parent,data,meshes,i:0,version:''})
        }
        const stage=staging.get(t)
        // Terrain first, then street, block and other geometry. The original
        // array order is retained for picking, visibility and disposal.
        const {meshes,i}=stage
        const terrain=meshes.length-(meshes.canopy?2:1)
        const mesh=meshes[i===0?terrain:i<=terrain?i-1:i]
        scene.add(mesh)
        uploads++
        if(++stage.i===meshes.length){
          staging.delete(t)
          tiles.set(t,meshes)
          live.set(t,stage)
        }
      }else{
        const group=live.get(t)
        const list=leafSets.get(t)??[]
        if(group.version===list.join(','))continue
        if(list.some(k=>pool.failed(page(k)))){
          coarse++
          continue
        }
        waiting=true
        if(nativeSwap||uploads||list.some(k=>!pool.current.has(page(k))))continue
        const residuals=new Map(list.map(k=>[k,pool.current.get(page(k))]))
        group.data.buildings=decodeBuildings(group.parent,residuals)
        const prior=group.meshes[1],next=rebuild(group.data)
        next.geometry.computeBoundingBox()
        next.userData.detailBounds=next.geometry.boundingBox
        next.visible=prior.visible
        // A complete new block mesh replaces the previous one before draw.
        scene.add(next)
        scene.remove(prior)
        dispose(prior)
        group.meshes[1]=next
        group.version=list.join(',')
        uploads++
      }
    }
    peakUploads=Math.max(uploads,peakUploads)
    if(uploads||waiting&&!pool.active.size)wake()
    return {waiting}
  }
  return {plan,update,stats:()=>({
    peakUploads,requestsPeak:pool.peak,cacheBytes:pool.bytes,hits:pool.hits,
    retries:pool.retries,canceled:pool.canceled,coarse,detail,
    exact:[...live.values()].filter(g=>g.version).length
  })}
}
