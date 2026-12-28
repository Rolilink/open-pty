// Two graded sections. OSM axes and tidal extents, locally estimated
// deck furniture, low-water surface and transition heights.
import * as T from 'three'
import {buildRoad} from '../models/skyline/centenario.js'

export const marine=new Set([26488019,26488153])
export function stadiumPads(raw) {
  return [[5556.08,-7285.29],[-2793.58,-7914.06]].map(([x,z])=>[x,z,raw(x,z),172,222])
}

// Bake the exact two OSM contours and a soft viaduct shadow into a
// local mask. One water surface avoids depth fighting at oblique angles.
export function tideMask(data) {
  const canvas=document.createElement('canvas')
  canvas.width=1536
  canvas.height=896
  const c=canvas.getContext('2d')
  c.setTransform(.5,0,0,-.5,-1300,-1350)
  const path=pts=>{
    c.moveTo(...pts[0])
    for(const p of pts.slice(1)) c.lineTo(...p)
  }
  c.fillStyle='red'
  for(const {rings} of data.outlet.flats) {
    c.beginPath()
    for(const ring of rings) {path(ring);c.closePath()}
    c.fill('evenodd')
  }
  c.globalCompositeOperation='lighter'
  c.lineJoin='round'
  for(const w of data.ways.filter(w=>marine.has(w.id))) {
    c.beginPath()
    path(w.points.map(([x,y,z])=>[x+.76*y,z-.46*y]))
    for(const width of [18,14,10,6]) {
      c.strokeStyle='#003b00'
      c.lineWidth=width
      c.stroke()
    }
  }
  const texture=new T.CanvasTexture(canvas)
  texture.flipY=false
  return texture
}

function lights(ways) {
  const points=[],faces=[]
  // Small square tubes and luminaires batched along the outer shoulders.
  function prism(a,b,w,h) {
    const dir=b.clone().sub(a).normalize()
    const right=new T.Vector3().crossVectors(dir,new T.Vector3(0,0,1)).normalize()
    const up=new T.Vector3().crossVectors(dir,right).normalize()
    const n=points.length/3
    for(const p of [a,b]) for(const [x,y] of [[1,1],[-1,1],[-1,-1],[1,-1]])
      points.push(...p.clone().addScaledVector(right,x*w/2).addScaledVector(up,y*h/2).toArray())
    for(let j=0;j<4;j++) {
      const s=n+j,t=n+(j+1)%4
      faces.push(s,t,t+4,s,t+4,s+4)
    }
    faces.push(n,n+2,n+1,n,n+3,n+2,n+4,n+5,n+6,n+4,n+6,n+7)
  }
  for(const road of ways.filter(w=>marine.has(w.id))) {
    let target=23,dist=0
    for(let i=1;i<road.points.length;i++) {
      const p=new T.Vector3(...road.points[i-1]),q=new T.Vector3(...road.points[i])
      const length=p.distanceTo(q)
      if(target<=dist+length) {
        const normal=new T.Vector3(p.z-q.z,0,q.x-p.x).normalize()
        const foot=p.lerp(q,(target-dist)/length).addScaledVector(normal,road.width/2+.22)
        const top=foot.clone().add(new T.Vector3(0,9.8,0))
        const elbow=top.clone().addScaledVector(normal,-1.6).add(new T.Vector3(0,1.6,0))
        prism(foot,top,.16,.16)
        prism(top,elbow,.11,.11)
        prism(elbow,elbow.clone().addScaledVector(normal,-1.1),.27,.34)
        target+=46
      }
      dist+=length
    }
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(points,3))
  geo.setIndex(faces)
  geo.computeVertexNormals()
  return new T.Mesh(geo,new T.MeshLambertMaterial({color:0x707b80}))
}

export function crossingMeshes(data,elevation) {
  for(const w of data.ways) {
    w.groundY=w.points.map(([x,,z])=>marine.has(w.id)?-3:elevation(x,z))
    w.elevation=elevation
    w.openRail=w.id===29418704||w.id===29418716
    // Keep the lower Costa del Este carriageways and footways clear.
    if(w.id===29408038) w.piers=[26,54,128,164,201,239]
    if(w.id===29408034) w.piers=[30,70,108,144,220,249]
  }
  const decks=buildRoad(T,data.ways)
  decks.name='Corredores'
  return [decks,lights(data.ways)]
}
