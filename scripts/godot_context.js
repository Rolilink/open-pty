// Run inside the local development viewer during npm run godot.
// Use the actual terrain textures and map batches, never the DOM or a
// screenshot. Do not export any landmark meshes here. They stream separately.
import * as T from 'three'
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import {buildRoad} from '../src/roadway.js'
import {activeBlock} from '../src/main.js'
import {blockRoads} from './block_roads.mjs'

// glTF does not include the web renderer's procedural wall shader.
// Use one original repeating band texture with a plain channel for roofs.
function walls(geometry) {
  const {position,baseY,normal}=geometry.attributes
  const uv=new Float32Array(position.count*2)
  for(let i=0;i<position.count;i++) {
    const course=baseY.itemSize===2?baseY.getY(i):0
    uv[2*i]=course>=0 && Math.abs(normal.getY(i))<.5 ? .75 : .25
    uv[2*i+1]=course>0 ? course-1 : (position.getY(i)-baseY.getX(i))/3.2
  }
  geometry.setAttribute('uv',new T.BufferAttribute(uv,2))
  geometry.deleteAttribute('baseY')
  const canvas=document.createElement('canvas')
  canvas.width=canvas.height=64
  const ctx=canvas.getContext('2d')
  ctx.fillStyle='#fff'
  ctx.fillRect(0,0,64,64)
  ctx.fillStyle='#9ec5d2'
  ctx.fillRect(32,11,32,43)
  const t=new T.CanvasTexture(canvas)
  t.wrapT=T.RepeatWrapping
  t.colorSpace=T.SRGBColorSpace
  return t
}

export async function contextFile(x,z,notice) {
  const {meshes,roads,size}=activeBlock(x,z)
  const scene=new T.Scene()
  const add=(source,name)=>{
    if(!source.geometry.attributes.position.count)return
    const g=source.geometry.clone()
    const map=g.attributes.baseY ? walls(g) : source.material.map
    // glTF requires float normals. Unpack the canopy's signed bytes.
    if(g.attributes.normal?.normalized) {
      const n=g.attributes.normal,values=new Float32Array(n.count*3)
      for(let i=0;i<n.count;i++)
        new T.Vector3().fromBufferAttribute(n,i).normalize().toArray(values,3*i)
      g.setAttribute('normal',new T.BufferAttribute(values,3))
    }
    const mat=new T.MeshStandardMaterial({
      map:map||null,vertexColors:!!g.attributes.color,side:source.material.side,
      roughness:.86,metalness:0,alphaTest:source.material.alphaTest
    })
    const obj=new T.Mesh(g,mat)
    obj.name=name
    scene.add(obj)
  }
  meshes.forEach((m,i)=>add(m,i===0?'Streets':i===1?'Buildings':m.userData.surface?'Terrain':m===meshes.canopy?'Trees':'Stairs'))
  buildRoad(T,blockRoads(roads,x,z,size)).children.forEach((m,i)=>add(m,'Avenue'+i))
  // Keep source information with an individual context GLB even when
  // someone opens the block separately from the sample project.
  const exporter=new GLTFExporter()
  exporter.register(writer=>({afterParse() {
    writer.json.asset.copyright=notice
  }}))
  const buffer=await exporter.parseAsync(scene,{binary:true})
  for(const mesh of scene.children) {
    mesh.geometry.dispose()
    mesh.material.dispose()
  }
  // This private export stays binary until a small compressed chunk
  // crosses the browser boundary. No copies of the full base64 string.
  const stream=new Blob([buffer]).stream().pipeThrough(new CompressionStream('gzip'))
  return new Response(stream).blob()
}
