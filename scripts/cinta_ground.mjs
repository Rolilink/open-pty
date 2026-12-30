// Sample the same 5 m terrain lattice that Three.js uses. The park
// authoring scripts read this on stdout without saving a second DEM.
import {readFileSync} from 'node:fs'
import {makeTerrain} from '../src/relief.js'
import {cutTerrain} from '../src/centenario.js'
import {nativePads} from '../src/metro.js'

const input=f=>readFileSync(new URL('../public/relief/'+f,import.meta.url))
const bytes=input('heights.bin')
const grid=JSON.parse(input('grid.json'))
const buffer=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)
// Sample the local ground layer only. No landmark meshes, imagery or
// outside files contribute. There are no tunnel cuts beneath this strip.
const base=makeTerrain(grid,buffer,nativePads())
const elevation=cutTerrain(base,[])
const heights=[]
const bay=process.argv.includes('--bay')
const west=bay?-2050:-1850,north=bay?-800:-395,step=5
const east=bay?500:-610,south=bay?1840:1260
for(let z=north;z<=south;z+=step) {
  const row=[]
  for(let x=west;x<=east;x+=step) row.push(+elevation(x,z).toFixed(5))
  heights.push(row)
}
process.stdout.write(JSON.stringify({west,north,step,heights}))
