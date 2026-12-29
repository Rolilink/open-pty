import sites from '../models/native.json' with {type:'json'}

// Keep the legacy registry synchronous. Vite resolves local GLBs
// to hashed assets without bundling the authoring scenes or runtime bytes.
const urls={
  destiny:new URL('../models/skyline/destiny.glb',import.meta.url),
  boulevard:new URL('../models/skyline/boulevard.glb',import.meta.url),
  element:new URL('../models/skyline/element.glb',import.meta.url),
  atalaya:new URL('../models/skyline/atalaya.glb',import.meta.url),
  ecuador:new URL('../models/skyline/ecuador.glb',import.meta.url),
  torremar:new URL('../models/skyline/torremar.glb',import.meta.url),
  balboasur:new URL('../models/skyline/balboasur.glb',import.meta.url),
  acera:new URL('../models/skyline/acera.glb',import.meta.url),
  skyres:new URL('../models/skyline/skyres.glb',import.meta.url),
  balboapoint:new URL('../models/skyline/balboapoint.glb',import.meta.url),
  ensenada:new URL('../models/skyline/ensenada.glb',import.meta.url),
  cintanorte:new URL('../models/skyline/cintanorte.glb',import.meta.url),
  cintabalboa:new URL('../models/skyline/cintabalboa.glb',import.meta.url),
  cintapaseo:new URL('../models/skyline/cintapaseo.glb',import.meta.url),
  cintasur:new URL('../models/skyline/cintasur.glb',import.meta.url),
  cintamirador:new URL('../models/skyline/cintamirador.glb',import.meta.url),
  archivo:new URL('../models/skyline/archivo.glb',import.meta.url),
  loteria:new URL('../models/skyline/loteria.glb',import.meta.url),
  miramar:new URL('../models/skyline/miramar.glb',import.meta.url),
  urraca:new URL('../models/skyline/urraca.glb',import.meta.url),
  ocean:new URL('../models/skyline/ocean.glb',import.meta.url),
  point:new URL('../models/skyline/point.glb',import.meta.url),
  mirador:new URL('../models/casco/mirador.glb',import.meta.url),
  viejotorre:new URL('../models/casco/viejotorre.glb',import.meta.url),
  pedro:new URL('../models/skyline/pedro.glb',import.meta.url),
  francisco:new URL('../models/casco/francisco.glb',import.meta.url),
  white:new URL('../models/casco/white.glb',import.meta.url),
  rivage:new URL('../models/skyline/rivage.glb',import.meta.url),
  globalbank:new URL('../models/skyline/globalbank.glb',import.meta.url),
  roca:new URL('../models/casco/roca.glb',import.meta.url),
  vitri:new URL('../models/skyline/vitri.glb',import.meta.url),
  yoo:new URL('../models/casco/yoo.glb',import.meta.url),
  azucar:new URL('../models/casco/azucar.glb',import.meta.url),
  yacht:new URL('../models/skyline/yacht.glb',import.meta.url),
  pacora:new URL('../models/skyline/pacora.glb',import.meta.url),
  senora:new URL('../models/casco/senora.glb',import.meta.url),
  transistmica:new URL('../models/casco/transistmica.glb',import.meta.url),
  chagres:new URL('../models/skyline/chagres.glb',import.meta.url),
  andes:new URL('../models/skyline/andes.glb',import.meta.url),
  lucre:new URL('../models/casco/lucre.glb',import.meta.url),
  megapolis:new URL('../models/skyline/megapolis.glb',import.meta.url),
  dorado:new URL('../models/casco/dorado.glb',import.meta.url),
  diciembre:new URL('../models/diciembre/station.glb',import.meta.url),
  donbosco:new URL('../models/casco/donbosco.glb',import.meta.url),
  t1:new URL('../models/skyline/t1.glb',import.meta.url)
}

export function nativeSites() {
  return sites.map(site=>({...site,url:urls[site.id],heightBasis:site.heightBasis??'Model estimate'}))
}

export async function loadSite(site,bytes) {
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
  const loader=new GLTFLoader()
  if(bytes) return (await loader.parseAsync(bytes,'')).scene
  return (await loader.loadAsync(site.url.href)).scene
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
  // Retain visible geometry for a short outward reversal at each boundary.
  const near=(large?1650:phone?510:700)*(current==='near'?1.08:1)
  const mid=(large?3450:phone?1450:2050)*(current==='mid'?1.08:1)
  return distance<near?'near':distance<mid?'mid':'far'
}

async function request(m,level) {
  if(level==='near') return loadSite(m)
  const res=await fetch('/'+m.id+'-mid.json')
  if(!res.ok) throw Error('Missing intermediate geometry')
  return silhouette(await res.json())
}

// One request at a time, one committed swap per animation frame.
// Completions can populate the bounded cache but never touch the scene.
// A fresh distance check at display time wins over old requests.
export function controller(sites,swap,wake,fetchModel=request) {
  const rows=sites.map(site=>({site,current:'far',cache:{far:site.object},failed:new Set()}))
  let busy=false
  return function tick(camera,phone) {
    let changed=false,waiting=false,degraded=false
    const ranked=rows.map(row=>({row,d:camera.distanceTo(row.site.object.position)})).sort((a,b)=>a.d-b.d)
    for(const {row,d} of ranked) {
      const {site,cache,failed}=row
      let level=levelFor(site,d,phone,row.current)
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
