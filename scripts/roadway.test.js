import test from 'node:test'
import assert from 'node:assert/strict'
import * as T from 'three'
import {buildRoad} from '../src/roadway.js'

const straight = {width:8,lanes:2,points:[[0,10,0],[12,10,0],[30,10,0]]}
const road = (changes={},obstacles=[]) => buildRoad(T,[{...straight,...changes}],obstacles)
const hit = (mesh,x,z,y=25,dy=-1) =>
  new T.Raycaster(new T.Vector3(x,y,z),new T.Vector3(0,dy,0)).intersectObject(mesh)[0]?.point.y
const near = (actual,expected) => assert.ok(Math.abs(actual-expected)<.003,`${actual} vs ${expected}`)

test('sloping bends preserve the centre profile, pavement width and ground skirt',()=>{
  const points=[[0,5,0],[12,6,0],[12,6,0],[24,6.8,6]]
  const group=road({points,groundY:[4,4.1,4.1,5]})
  const surface=group.getObjectByName('Pavement')
  for(let x=1;x<12;x++) near(hit(surface,x,0),5+x/12)
  for(const sign of [-1,1]) {
    assert.ok(hit(surface,5,sign*3.99))
    assert.equal(hit(surface,5,sign*4.01),undefined)
  }
  const across=new T.Raycaster(new T.Vector3(6,4.2,-5),new T.Vector3(0,0,1))
  near(across.intersectObject(group)[0].distance,1)
})

test('markings follow distance across segments and distinguish opposing traffic',()=>{
  const paint=road().getObjectByName('Lane markings')
  for(const x of [1,11,12.5,22]) near(hit(paint,x,0),10.018)
  for(const x of [5,14,28]) assert.equal(hit(paint,x,0),undefined)
  for(const z of [-3.75,3.75]) near(hit(paint,7,z),10.018)
  near(hit(road({oneway:false}),7,0),10.018)
  const three=road({lanes:3,width:11.3})
  for(const z of [-1.75,1.75]) near(hit(three,1,z),10.018)
})

test('through seams stay closed with either way reversed and an angled side arm',()=>{
  for(const reverseA of [true,false]) for(const reverseB of [true,false]) {
    const arm=(x,z,reverse,width=8)=>{
      const points=[[0,10,0],[x,10,z]]
      return {points:reverse?points.reverse():points,width}
    }
    const group=buildRoad(T,[arm(-12,3,reverseA),arm(12,3,reverseB),arm(9,8,false,4)])
    for(const x of [-.02,.02]) for(const z of [-3.95,0,3.95]) near(hit(group,x,z),10)
  }
})

test('signed openings remove only the requested length of rail and edge paint',()=>{
  const group=road({bridge:true,openEdges:[[-1,7,14]]})
  for(const x of [6.9,7.1,13.9,14.1]) {
    near(hit(group,x,4.2),10.84)
    const open=x>7 && x<14
    if(open) assert.equal(hit(group,x,-4.2),undefined)
    else near(hit(group,x,-4.2),10.84)
    near(hit(group,x,-3.75),open?10:10.018)
    near(hit(group,x,-3,0,1),9.28)
  }
  assert.equal(hit(road({bridge:true,openRail:true}),5,4.2),undefined)
})

test('tunnel linings reach both portals without obstructing the lanes',()=>{
  const tunnel=road({tunnel:true,median:true,lights:true})
  for(const x of [.01,1.7,12,20,29.99]) for(const z of [-3.84,0,3.84]) {
    near(hit(tunnel,x,z,11,1),15.55)
    near(hit(tunnel.getObjectByName('Pavement'),x,z,11),10)
  }
  for(const side of [-1,1]) {
    const ray=new T.Raycaster(new T.Vector3(20,11,0),new T.Vector3(0,0,side))
    near(ray.intersectObject(tunnel)[0].distance,3.96)
  }
})

test('mitered tunnel ceiling follows the grade and preserves neighbouring click ranges',()=>{
  const ways=[
    {...straight,tunnel:true,points:[[0,10,0],[10,10.4,0],[18,10.8,6]],deckRef:{id:1}},
    {...straight,bridge:true,points:[[30,12,0],[50,12,0]],deckRef:{id:2}}
  ]
  const group=buildRoad(T,ways)
  const ray=new T.Raycaster(new T.Vector3(),new T.Vector3(0,1,0))
  for(const d of [-3.45,0,3.45]) for(const t of [.2,.5,.9]) {
    ray.ray.origin.set(10+8*t-.6*d,11.4,6*t+.8*d)
    const point=ray.intersectObject(group)[0]
    assert.ok(point && Math.abs(point.point.y-(10.4+.4*t+5.55))<.06)
    const {decks}=point.object.userData
    assert.equal(decks.find(r=>r.first<=point.faceIndex && point.faceIndex<r.end)?.id,1)
  }
  ray.ray.origin.set(40,8,0)
  const {faceIndex,object}=ray.intersectObject(group)[0]
  assert.equal(object.userData.decks.find(r=>r.first<=faceIndex && faceIndex<r.end)?.id,2)
})

test('deck ties take the supplied axis and width',()=>{
  const approach=road({deckAtStart:false,deckAxis:[.96,.28],deckWidth:11})
  for(const s of [-5.4,5.4]) {
    const x=30-.28*s,z=.96*s
    near(hit(approach,x-.02,z),10)
    assert.equal(hit(approach,x+.02,z),undefined)
  }
})

test('offset shafts sample local ground, respect lower lanes and leave empty pier lists empty',()=>{
  const bridge={...straight,bridge:true,piers:[],singlePiers:[[15,2]],elevation:(x,z)=>z}
  function shaft(group,y) {
    const probe=new T.Raycaster(new T.Vector3(13,y,2),new T.Vector3(1,0,0),0,2)
    return probe.intersectObject(group).length>0
  }
  const group=road(bridge)
  assert.ok(shaft(group,2.01) && shaft(group,7.5))
  assert.ok(!shaft(group,1))
  const under={points:[[15,2,-14],[15,2,14]],width:6,lanes:2}
  assert.ok(!shaft(buildRoad(T,[under,bridge]),4))
  const long={bridge:true,points:[[0,8,0],[72,8,0]],groundY:[-3,-3],elevation:()=>0}
  near(hit(road(long),36,1.6,-4,1),-3.35)
  near(hit(road({...long,piers:[]}),36,1.6,-4,1),7.28)
})

test('verges and lighting stay outside neighbouring road envelopes',()=>{
  const way={median:true,lights:true}
  assert.ok(hit(road(way),20,-4.75)>17)
  const withDrive=road(way,[[1,4,[20,-14],[20,-2]]])
  assert.equal(hit(withDrive,20,-4.75),undefined)
  assert.ok(hit(withDrive,20,4.75)<10)
})

test('geometry stays finite and batched without changing the input',()=>{
  const ways=Array.from({length:100},(_,i)=>({...straight,points:[[0,10,i*14],[50,10,i*14]]}))
  const before=structuredClone(ways)
  const group=buildRoad(T,ways)
  assert.deepEqual(ways,before)
  assert.ok(group.children.length>0 && group.children.length<=3)
  for(const mesh of group.children) for(const attribute of Object.values(mesh.geometry.attributes))
    assert.ok(attribute.array.every(Number.isFinite))
  assert.equal(buildRoad(T,[]).children.length,0)
})

test('paired footways have warm unmarked decks, open ends and side handrails',()=>{
  const paths=[-6,6].map(z=>({
    footway:true,bridge:true,width:2,lanes:2,elevation:()=>-3,
    points:[[0,12,z],[30,13,z],[90,15,z]]
  }))
  // Footways must ignore motor-road furniture even if inherited from a way.
  paths[0].piers=[20]
  paths[0].singlePiers=[[50,0]]
  const group=buildRoad(T,paths)
  assert.equal(group.getObjectByName('Lane markings'),undefined)
  const color=group.getObjectByName('Pavement').geometry.attributes.color
  assert.ok(color.getX(0)>.55 && color.getX(0)>color.getY(0) && color.getY(0)>color.getZ(0))
  for(const z of [-6,6]) {
    for(const x of [.01,1,20,30,50,89.99]) {
      const grade=12+x/30
      for(const d of [-.85,0,.85]) near(hit(group,x,z+d),grade)
      for(const side of [-1,1]) near(hit(group,x,z+side*.94),grade+1.1)
    }
    for(const x of [-.1,90.1]) {
      const sign=x<0?1:-1
      for(const d of [-.85,0,.85]) {
        const ray=new T.Raycaster(new T.Vector3(x,12+x/30+.1,z+d),new T.Vector3(sign,0,0),0,1)
        assert.equal(ray.intersectObject(group).length,0)
      }
    }
  }
  const structure=group.getObjectByName('Road structures and verges').geometry.attributes.position
  for(let i=0;i<structure.count;i++) assert.ok(structure.getY(i)>=11.73)
})

test('explicitly empty pier layout leaves the whole canal span clear',()=>{
  const deck=road({bridge:true,piers:[],elevation:()=>-5,
    points:[[0,60,0],[120,62,0],[320,62,0],[440,60,0]]})
  const positions=deck.getObjectByName('Road structures and verges').geometry.attributes.position
  for(let i=0;i<positions.count;i++) assert.ok(positions.getY(i)>59)
  for(const x of [125,180,220,265,315]) for(const z of [-1.6,0,1.6])
    near(hit(deck,x,z,0,1),61.28)
})
