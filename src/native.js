import sites from '#scene-list'
import {binary} from './binary.js'

export function nativeSites() {
  return sites.map(site=>({...site,heightBasis:site.heightBasis??'Model estimate'}))
}

export async function loadSite(site,bytes) {
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
  const loader=new GLTFLoader()
  const data=bytes??await binary(site.url.href,(site.far??site.near).bytes)
  return (await loader.parseAsync(data,'')).scene
}

// Geometry is baked from whole Blender parts. Coordinates are local
// centimetres, followed by a palette and flat [a,b,c,paint] triangles.
import {BufferGeometry,Float32BufferAttribute,Uint8BufferAttribute,Mesh,MeshStandardMaterial} from 'three'
export function silhouette([points,palette,faces]) {
  const positions=new Float32Array(faces.length/4*9)
  const colors=new Uint8Array(positions.length)
  let j=0
  for(let i=0;i<faces.length;i+=4) {
    const rgb=palette[faces[i+3]]
    for(let v=0;v<3;v++) {
      const p=points[faces[i+v]]
      for(let k=0;k<3;k++,j++) {
        positions[j]=p[k]/100
        colors[j]=rgb[k]
      }
    }
  }
  const g=new BufferGeometry()
  g.setAttribute('position',new Float32BufferAttribute(positions,3))
  g.setAttribute('color',new Uint8BufferAttribute(colors,3,true))
  g.computeVertexNormals()
  return new Mesh(g,new MeshStandardMaterial({vertexColors:true,roughness:.78}))
}

export function levelFor(m,distance,phone,current) {
  const large=m.id==='t1'
  // The view can be on the deck almost a kilometre from its origin.
  const crossing=m.id==='americasarco'?1050:m.id==='centenariotorres'?770:0
  // Some scenes span several tiles between the origin and a street-level approach.
  const lockRadius={naoscalzada:905,naossendero:895,naosbosque:755,
      cocolicanal:910,cocolipresas:1120,cocolitaller:980,
    cocolivias:940,cocoliborde:895,cocolinaves:960,pedroparadas:1210}[m.id]
  // Retain visible geometry for a short outward reversal at each boundary.
  const near=(crossing || lockRadius || (large?1650:phone?510:700))*(current==='near'?1.08:1)
  const mid=(large?3450:phone?1450:2050)*(current==='mid'?1.08:1)
  return distance<near?'near':distance<mid?'mid':'far'
}

async function request(m,level) {
  if(level==='near') return loadSite(m)
  const res=await fetch(m.mid.url)
  if(!res.ok) throw Error('Missing intermediate geometry')
  return silhouette(await res.json())
}

// One request at a time, one committed swap per animation frame.
// Completions can populate the bounded cache but never touch the scene.
// A fresh distance check at display time wins over old requests.
export function controller(sites,swap,wake,fetchModel=request) {
  const rows=sites.map(site=>({site,current:'far',cache:{far:site.object},failed:new Set()}))
  let busy=false
  return function tick(camera,phone,visible=()=>true) {
    let changed=false,waiting=false,degraded=false
    const ranked=rows.map(row=>({row,d:camera.distanceTo(row.site.object.position)})).sort((a,b)=>a.d-b.d)
    for(const {row,d} of ranked) {
      const {site,cache,failed}=row
      let level=visible(site)?levelFor(site,d,phone,row.current):'far'
      if(failed.has(level)) {
        degraded=true
        level=level==='near' && !failed.has('mid')?'mid':'far'
      }
      if(row.current===level) continue
      if(cache[level] && !changed) {
        swap(site,cache[level])
        row.current=level
        changed=true
        continue
      }
      waiting=true
      if(!busy && !cache[level]) {
        busy=true
        fetchModel(site,level).then(model=>{cache[level]=model})
          .catch(()=>failed.add(level)).finally(()=>{busy=false;wake()})
      }
    }
    if(waiting && changed) wake()
    return {waiting,degraded,changed,levels:rows.map(r=>r.current)}
  }
}
