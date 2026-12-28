// Optional local interactive preview. Exit with Ctrl-C.
import {existsSync} from 'node:fs'
import {pack} from './pack.mjs'
import {serve} from './server.mjs'
if(existsSync('.cache/PAUSE'))throw Error('Paused')
const mode=process.argv[2]??'adaptive'
if(!['base','adaptive'].includes(mode))throw Error('Choose base or adaptive')
const adaptive=mode==='adaptive'
const {url}=await serve(adaptive,adaptive?pack().assets:undefined,adaptive?4183:4182)
console.log(mode,url+'#long')
