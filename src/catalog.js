// The Vite runtime only sees the outputs of scripts/scenes.mjs.
const root=new URL('./scenes/',document.baseURI)
const res=await fetch(new URL('catalog.json',root))
if(!res.ok)throw Error('Missing scene catalogue')
const data=await res.json()
if(data.version!==1)throw Error('Unsupported scene catalogue')

export const terrainBytes=data.terrainBytes
export const tiles=data.tiles.map(t=>({...t,url:new URL(t.far.path,root)}))
export default data.sites.map(s=>({...s,url:new URL(s.near.path,root),mid:{...s.mid,url:new URL(s.mid.path,root)}}))
