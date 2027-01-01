import assert from 'node:assert/strict'
import {test} from 'node:test'
import * as T from 'three'
import {controller} from '../src/native.js'

const turn=()=>new Promise(resolve=>setImmediate(resolve))
const at=(x,y=0)=>new T.Vector3(x,y,0)

function track(...resources) {
  let count=0
  for(const resource of resources) resource.addEventListener('dispose',()=>count++)
  return ()=>count
}

function fixture(positions,fetchModel,{phone=false,cacheBudget}={}) {
  const scene=new T.Scene(),swaps=[],calls=[]
  let wakes=0
  const sites=positions.map((position,id)=>{
    const object=new T.Group()
    object.position.copy(position)
    scene.add(object)
    return {id,object,far:object}
  })
  const update=controller(sites,(site,model)=>{
    scene.remove(site.object)
    model.position.copy(site.object.position)
    scene.add(model)
    site.object=model
    swaps.push(site.id)
  },()=>wakes++,(site,level)=>{
    calls.push([site.id,level])
    return fetchModel(site,level)
  },{cacheBudget})
  function tick(camera,visible) {
    const before=swaps.length
    const result=update(camera,phone,visible)
    assert.equal(swaps.length-before,Number(result.changed))
    assert.equal(scene.children.length,sites.length)
    for(const site of sites) assert.equal(site.object.parent,scene)
    return result
  }
  async function settle(camera,visible) {
    for(let frame=0;frame<sites.length*3+3;frame++) {
      const state=tick(camera,visible)
      if(!state.waiting) return state
      await turn()
    }
    assert.fail('LOD transitions did not settle')
  }
  return {sites,swaps,calls,tick,settle,wakes:()=>wakes}
}

for(const [phone,budget] of [[false,24],[true,8]]) {
  test(`an uphill journey bounds inactive detail at ${budget} and reuses recent models on reversal`,async()=>{
    const positions=Array.from({length:18},(_,i)=>at(i*5000,i*80))
    const fetched=[]
    const view=fixture(positions,async()=>{
      const geometry=new T.BoxGeometry(),material=new T.MeshBasicMaterial({map:new T.Texture()})
      fetched.push([track(geometry),track(material),track(material.map)])
      return new T.Mesh(geometry,material)
    },{phone})
    const fars=view.sites.map(site=>site.far)
    for(const position of positions) {
      const middle=position.clone().add(at(1100))
      await view.settle(middle)
      const state=await view.settle(position)
      assert(state.residency.inactive<=budget)
      assert.equal(state.residency.detail,state.residency.inactive+2)
      const requests=view.calls.length
      await view.settle(middle)
      await view.settle(position)
      assert.equal(view.calls.length,requests)
    }

    const last=await view.settle(at(100000))
    assert.deepEqual(last.residency,{detail:budget,inactive:budget,inFlight:0})
    assert.deepEqual(view.sites.map(site=>site.object),fars)
    assert.deepEqual(fetched[0].map(count=>count()),[1,1,1])
    const requests=view.calls.length
    await view.settle(positions.at(-1))
    assert.equal(view.calls.length,requests)
    await view.settle(positions[0])
    assert.deepEqual(view.calls.slice(requests),[[0,'near']])
    assert.deepEqual(fetched[0].map(count=>count()),[1,1,1])
  })
}

test('a late response stays off scene and is retired when inactive retention is zero',async()=>{
  const requests=[]
  const view=fixture([at(0)],()=>new Promise(resolve=>requests.push(resolve)),{cacheBudget:0})
  const [site]=view.sites
  assert.equal(view.tick(at(0)).residency.inFlight,1)
  assert.equal(view.tick(at(0)).residency.inFlight,1)
  assert.equal(requests.length,1)
  assert.equal(view.tick(at(0),()=>false).waiting,false)
  const stale=new T.Mesh(new T.BoxGeometry(),new T.MeshBasicMaterial())
  const disposed=track(stale.geometry)
  requests.shift()(stale)
  await turn()
  assert.equal(view.wakes(),1)
  assert.equal(site.object,site.far)
  assert.equal(stale.parent,null)
  assert.deepEqual(view.tick(at(0),()=>false).residency,{detail:0,inactive:0,inFlight:0})
  assert.equal(disposed(),1)
  assert.deepEqual(view.swaps,[])

  assert.equal(view.tick(at(0)).waiting,true)
  assert.equal(site.object,site.far)
  const fresh=new T.Mesh(new T.BoxGeometry(),new T.MeshBasicMaterial())
  requests.shift()(fresh)
  await turn()
  assert.equal(site.object,site.far)
  assert.equal(view.tick(at(0)).changed,true)
  assert.equal(site.object,fresh)
  assert.deepEqual(view.calls,[[0,'near'],[0,'near']])
})

test('eviction disposes shared resources once after the last retained owner leaves',async()=>{
  const geometry=new T.BoxGeometry(),texture=new T.Texture(),farTexture=new T.Texture()
  const material=new T.MeshBasicMaterial({map:texture})
  const secondary=new T.MeshBasicMaterial({map:farTexture,alphaMap:texture})
  const counts=[geometry,material,secondary,texture,farTexture].map(resource=>track(resource))
  const view=fixture([at(0),at(50)],async()=>new T.Group().add(
    new T.Mesh(geometry,[material,secondary]),
    new T.Mesh(geometry,material)
  ),{cacheBudget:0})
  const [a,b]=view.sites
  await view.settle(at(0))
  const displayed=b.object
  // Skyline tiles can populate their permanent groups after detail loads.
  const farMesh=new T.Mesh(new T.BoxGeometry(),new T.MeshBasicMaterial({map:farTexture}))
  const farDisposals=track(farMesh.geometry,farMesh.material)
  a.far.add(farMesh)
  await view.settle(at(0),site=>site===b)
  assert.equal(a.object,a.far)
  assert.equal(b.object,displayed)
  assert.deepEqual(counts.map(count=>count()),[0,0,0,0,0])

  await view.settle(at(1100),site=>site===b)
  assert.equal(view.tick(at(1100),site=>site===b).residency.detail,2)
  await view.settle(at(9000))
  assert.equal(b.object,b.far)
  assert.deepEqual(counts.map(count=>count()),[1,1,1,1,0])
  assert.equal(farDisposals(),0)
})

test('a displayed model survives a deferred downgrade with a zero inactive budget',async()=>{
  const view=fixture([at(0),at(50)],async()=>new T.Mesh(new T.BoxGeometry()),{cacheBudget:0})
  await view.settle(at(0))
  const [a,b]=view.sites
  const displayed=a.object
  const disposed=track(displayed.geometry)
  // B is closer, so it gets the only swap this tick.
  const state=view.tick(at(9000))
  assert.equal(state.waiting,true)
  assert.deepEqual(state.levels,['near','far'])
  assert.deepEqual(state.residency,{detail:1,inactive:0,inFlight:0})
  assert.equal(b.object,b.far)
  assert.equal(a.object,displayed)
  assert.equal(disposed(),0)
  assert.equal(view.tick(at(9000)).residency.detail,0)
  assert.equal(a.object,a.far)
  assert.equal(disposed(),1)
})

test('a failed upgrade wakes the viewer and keeps the display until its fallback is ready',async()=>{
  const view=fixture([at(0)],async(site,level)=>{
    if(level==='near') throw Error('unavailable')
    return new T.Group()
  },{cacheBudget:0})
  const [site]=view.sites
  assert.equal(view.tick(at(0)).waiting,true)
  await turn()
  assert.equal(view.wakes(),1)
  const loading=view.tick(at(0))
  assert.equal(loading.degraded,true)
  assert.equal(loading.waiting,true)
  assert.equal(site.object,site.far)
  const state=await view.settle(at(0))
  assert.equal(state.degraded,true)
  assert.deepEqual(state.levels,['mid'])
  assert.deepEqual(view.calls,[[0,'near'],[0,'mid']])
})
