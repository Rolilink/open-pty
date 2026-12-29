// Turn the existing typed, painted triangles into one glTF scene per city
// tile. No custom extensions. Positions are local metres. Each node can
// be detached or replaced by its matching full-detail GLB at the same pose.
import assert from 'node:assert/strict'
import {Buffer} from 'node:buffer'

const padded=n=>Math.ceil(n/4)*4
const float=5126, ushort=5123, ubyte=5121
const positions=34962, indices=34963

export function tileGLB(rows,geometry) {
  assert(rows.length)
  const file={
    asset:{version:'2.0',generator:'Open PTY',copyright:'Map data © OpenStreetMap contributors, ODbL 1.0. See scenes/credits.json.'},
    scene:0, scenes:[{nodes:[]}], nodes:[], meshes:[], accessors:[], bufferViews:[],
    materials:[{pbrMetallicRoughness:{metallicFactor:0,roughnessFactor:.78}}]
  }
  const chunks=[]
  let length=0
  function add(bytes,target,componentType,type,count,range={}) {
    const bufferView=file.bufferViews.length
    file.bufferViews.push({buffer:0,byteOffset:length,byteLength:bytes.length,target})
    const pad=padded(bytes.length)-bytes.length
    chunks.push(bytes,Buffer.alloc(pad))
    length+=bytes.length+pad
    return file.accessors.push({bufferView,componentType,type,count,...range})-1
  }
  for(const row of rows) {
    const [points,colors,faces]=geometry[row.id]
    assert(faces.length>0 && faces.length%4===0,row.id+' malformed faces')
    const byPaint=new Map(),vertices=[],order=[]
    const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity]
    for(let f=0;f<faces.length;f+=4) {
      const paint=faces[f+3],rgb=colors[paint]
      assert(Number.isInteger(paint)&&rgb?.length===3 && rgb.every(c=>Number.isInteger(c)&&c>=0&&c<=255))
      for(let k=0;k<3;k++) {
        const p=faces[f+k],xyz=points[p]
        assert(Number.isInteger(p)&&xyz?.length===3,row.id+' invalid triangle')
        const key=p*colors.length+paint
        if(!byPaint.has(key)) {
          byPaint.set(key,vertices.length)
          vertices.push([xyz,rgb])
        }
        order.push(byPaint.get(key))
      }
    }
    const n=vertices.length
    const xyz=Buffer.alloc(n*12),rgba=Buffer.alloc(n*4)
    for(let i=0;i<n;i++) {
      const [point,rgb]=vertices[i]
      for(let k=0;k<3;k++) {
        const v=Math.fround(point[k]/100)
        assert(Number.isFinite(v))
        min[k]=Math.min(min[k],v)
        max[k]=Math.max(max[k],v)
        xyz.writeFloatLE(v,12*i+k*4)
        rgba[4*i+k]=rgb[k]
      }
      rgba[4*i+3]=255
    }
    const size=n<=65535?2:4
    const facesLE=Buffer.alloc(order.length*size)
    for(let i=0;i<order.length;i++) facesLE.writeUIntLE(order[i],size*i,size)
    const p=add(xyz,positions,float,'VEC3',n,{min,max})
    const c=add(rgba,positions,ubyte,'VEC4',n,{normalized:true})
    const refs=add(facesLE,indices,size===2?ushort:5125,'SCALAR',order.length)
    const mesh=file.meshes.push({primitives:[{attributes:{POSITION:p,COLOR_0:c},indices:refs,material:0}]})-1
    const translation=[row.x,row.groundM,row.z]
    assert(translation.every(Number.isFinite),row.id+' placement')
    const node=file.nodes.push({name:row.id,mesh,translation})-1
    file.scenes[0].nodes.push(node)
  }
  file.buffers=[{byteLength:length}]
  const json=Buffer.from(JSON.stringify(file))
  const h=Buffer.alloc(20),b=Buffer.alloc(8)
  h.write('glTF')
  h.writeUInt32LE(2,4)
  h.writeUInt32LE(28+padded(json.length)+length,8)
  h.writeUInt32LE(padded(json.length),12)
  h.write('JSON',16)
  b.writeUInt32LE(length)
  b.write('BIN',4)
  return Buffer.concat([h,json,Buffer.alloc(padded(json.length)-json.length,0x20),b,...chunks])
}
