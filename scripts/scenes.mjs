import {createHash} from 'node:crypto'
import {readFileSync,lstatSync,realpathSync} from 'node:fs'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
import {releaseSites} from './check_sources.mjs'
import {tileGLB} from './tile_glb.mjs'

const json=path=>JSON.parse(readFileSync(path))
const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
const records=site=>json(site.native.replace(/\.blend$/,'.sources.json'))

// All exported site meshes have their transforms baked. Read the declared
// glTF bounds in the build so a client need not fetch a GLB to cull it.
export function worldBounds(bytes,site) {
  assert.equal(bytes.toString('ascii',0,4),'glTF')
  assert.equal(bytes.readUInt32LE(4),2)
  assert.equal(bytes.readUInt32LE(8),bytes.length)
  const gltf=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)))
  assert(!gltf.buffers.some(b=>b.uri)&&!gltf.images?.some(i=>i.uri),site.id+' is not self-contained')
  const lo=[Infinity,Infinity,Infinity],hi=lo.map(x=>-x)
  const offset=[site.x,site.groundM,site.z]
  for(const node of gltf.nodes) {
    assert(!node.rotation&&!node.matrix&&!node.translation&&!node.scale,site.id+' needs baked transforms')
    if(node.mesh===undefined)continue
    for(const p of gltf.meshes[node.mesh].primitives) {
      const a=gltf.accessors[p.attributes.POSITION]
      for(let k=0;k<3;k++) {
        lo[k]=Math.min(lo[k],offset[k]+a.min[k])
        hi[k]=Math.max(hi[k],offset[k]+a.max[k])
      }
    }
  }
  assert([...lo,...hi].every(Number.isFinite),site.id+' has invalid bounds')
  return [...lo.map(Math.floor),...hi.map(Math.ceil)]
}

const binary=path=>{
  assert(lstatSync(path).isFile() && realpathSync(path)===resolve(path),path)
  return readFileSync(path)
}

// Everything in scenes/ is regenerated from the positive register in a
// successful source check. No directory scan for available GLBs or LODs.
export function scenes() {
  const map=json('public/city/manifest.json')
  const terrain=json('public/relief/grid.json'),cover=json('public/north.json').cover
  const geometry=json('models/far.json')
  const files=new Map(),byTile=new Map()
  const add=(name,data)=>{
    const sha256=digest(data)
    const path=name.replace(/\.(glb|json)$/,'-'+sha256.slice(0,12)+'.$1')
    assert(!files.has(path),path)
    files.set(path,data)
    return {path,sha256,bytes:data.byteLength}
  }
  const credits={
    map:{license:map.license,source:map.datedSource,sha256:map.sha256,
      url:'https://www.openstreetmap.org/copyright',terms:'https://opendatacommons.org/licenses/odbl/1-0/',
      changes:'Projected, tiled and simplified. Heights, materials and details include estimates.'},
    terrain:{credit:terrain.credit,disclaimer:terrain.disclaimer,terms:terrain.license},
    cover:{credit:cover.credit,creator:'Zanaga et al.',doi:cover.doi,terms:cover.license,changes:'Sampled, filtered and converted to estimated canopy.'},
    references:{}
  }
  const sites=[]
  for(const row of releaseSites) {
    const {id,x,z}=row
    const tile=[Math.floor(x/map.size),Math.floor(z/map.size)].join('_')
    if(!byTile.has(tile))byTile.set(tile,[])
    byTile.get(tile).push(row)
    credits.references[id]=records(row)
    const full=binary(row.export)
    const bounds=worldBounds(full,row)
    const near=add('models/'+id+'.glb',full)
    const mid=add('models/'+id+'.json',binary('public/'+id+'-mid.json'))
    // Paths into the authoring tree are not public resources.
    const {native,generator,export:source,exportOnlyInSource,supersedes,...item}=row
    sites.push({...item,tile,bounds,near,mid})
  }
  const tiles=[]
  for(const [key,rows] of byTile) {
    const far=add('tiles/'+key+'.glb',tileGLB(rows,geometry))
    const bounds=[Infinity,Infinity,-Infinity,-Infinity]
    for(const {id,x,z} of rows) {
      for(const [u,,v] of geometry[id][0]) {
        bounds[0]=Math.min(bounds[0],x+u/100)
        bounds[1]=Math.min(bounds[1],z+v/100)
        bounds[2]=Math.max(bounds[2],x+u/100)
        bounds[3]=Math.max(bounds[3],z+v/100)
      }
    }
    tiles.push({key,sites:rows.map(s=>s.id),bounds,far})
  }
  const catalog={version:1,axes:'east, up, south',units:'m',vertical:'EGM2008, estimated ground',origin:map.origin,
    scale:map.scale,tileSize:map.size,terrainBytes:terrain.columns*terrain.rows*2,credits:'credits.json',tiles,sites}
  files.set('credits.json',Buffer.from(JSON.stringify(credits)))
  files.set('catalog.json',Buffer.from(JSON.stringify(catalog)))
  return {catalog,files}
}
