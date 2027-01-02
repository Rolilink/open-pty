// SPDX-License-Identifier: CC0-1.0
// Copy only reviewed release output and named gallery assets. Never publish
// the worktree, cached evidence, authoring scenes or third-party media.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {mkdirSync,copyFileSync,existsSync,lstatSync,readFileSync,writeFileSync,
        readdirSync,renameSync,rmSync} from 'node:fs'
import {createHash} from 'node:crypto'
import './zone_docs.mjs'
import {publishRecords} from './credit_map.mjs'

const guard=()=>assert(!existsSync('.cache/PAUSE')&&!existsSync(process.env.OPEN_PTY_PAUSE||'.cache/PAUSE'),'Paused')
guard()
const read=f=>readFileSync(f,'utf8')
const zones=JSON.parse(read('zones/areas.json'))
const film=JSON.parse(read('site/city-film.json'))
const root='.cache/pages'
const tmp=root+'-building'
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const revision=JSON.parse(read('dist/scenes/catalog.json'))
assert(revision.sites.length>0)
assert(!/["']\/(assets|scenes)\//.test(read('dist/index.html')),'Use vite build --base=./')
assert(!lstatSync('.cache').isSymbolicLink())
function removeGenerated(path){
  if(!existsSync(path))return
  assert(!lstatSync(path).isSymbolicLink()&&read(path+'/.nojekyll')==='Open PTY static build\n')
  rmSync(path,{recursive:true})
}
function put(file,text){writeFileSync(tmp+'/'+file,text)}
function copy(file,target){
  assert(lstatSync(file).isFile()&&lstatSync(file).size<98000000,file)
  copyFileSync(file,tmp+'/'+target)
}
removeGenerated(tmp)
mkdirSync(tmp)
put('.nojekyll','Open PTY static build\n')
for(const name of ['media','mini','map','contributors'])mkdirSync(tmp+'/'+name)
for(const path of readdirSync('dist',{recursive:true}).sort()){
  const info=lstatSync('dist/'+path)
  assert(!info.isSymbolicLink()&&!path.split('/').some(k=>k.startsWith('.')))
  if(info.isDirectory())mkdirSync(tmp+'/map/'+path,{recursive:true})
  else{
    assert(/\.(html|css|js|txt|glb|json|bin|gz)$/.test(path),path)
    copy('dist/'+path,'map/'+path)
  }
}
for(const file of ['mark.svg','atlas.js','atlas.css'])copy('site/'+file,file)
copy('site/map.js','map/entry.js')
copy('site/contributors.html','contributors/index.html')
for(const f of ['credits.css','credits.js','cartography.js','survey.html','survey.js'])copy('site/'+f,'contributors/'+f)
const contributions=publishRecords(tmp+'/contributors')
const study=JSON.parse(read(tmp+'/contributors/survey.json')).sites.map(s=>s.id)
assert(study.every(id=>/^[wr][1-9]\d*$/.test(id)))
put('map/index.html',read('dist/index.html')
  .replace('</head>','<meta name="open-pty-contributors" content="../contributors/"><meta name="open-pty-study" content="'+study.join(' ')+'"></head>')
  .replace('</body>',
  '<div id="load-hint" role="status" style="position:fixed;top:45%;left:50%;transform:translate(-50%,-50%);padding:12px 19px;background:#fff;color:#07364b;border-radius:8px;max-width:74vw;font:16px system-ui;z-index:7">Loading nearby blocks…</div><script src="./entry.js"></script></body>'))

const source=process.env.PTY_MEDIA_DIR||'.cache/share/media'
assert(!lstatSync(source).isSymbolicLink())
const files=['open-pty.mp4','plaza-de-francia.mp4','film-cover.jpg','balboa-skyline.jpg','americas-bridge.jpg']
const views=zones.flatMap(z=>z.places.filter(p=>p.preview))
  .sort((a,b)=>Number(b.id===film.id)-Number(a.id===film.id))
const hero=views[0]
assert.equal(hero.id,film.id)
assert.equal(hero.preview,film.short.title)
assert.equal(hero.camera,film.short.camera)
const at=time=>time.split(':').map(Number).reduce((m,s)=>60*m+s)
const duration=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0')
const chapters=film.scenes.filter(s=>s.chapter).map(({chapter,time})=>
  '<button type="button" data-at="'+at(time)+'"><span>'+esc(time)+'</span> '+esc(chapter)+'</button>'
).join('\n')
const featuredZone=zones.find(z=>z.places.includes(hero))
for(const z of zones){
  if(!z.details.length)continue
  assert(/^[a-z-]+$/.test(z.slug))
  files.push(z.slug+'.mp4')
}
for(const v of views)files.push(v.id+'.jpg')
const hashes={}
for(const file of files){
  guard()
  const input=source+'/'+file
  copy(input,'media/'+file)
  hashes[file]=createHash('sha256').update(readFileSync(input)).digest('hex')
  if(file.endsWith('.mp4')){
    const streams=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',input])).streams
    const filmLength=file==='open-pty.mp4'?film.seconds:file==='plaza-de-francia.mp4'?film.short.seconds:0
    const seconds=filmLength||zones.find(z=>z.slug+'.mp4'===file).details.length*3
    assert.equal(streams[0].codec_name,'h264')
    assert.equal(+streams[0].nb_frames,seconds*24)
    assert.equal(streams.length,filmLength?2:1)
    if(filmLength){
      assert.deepEqual([streams[0].width,streams[0].height],[1920,1080])
      assert.equal(streams[0].avg_frame_rate,'24/1')
      assert(streams[1].codec_name==='aac'&&Math.abs(+streams[1].duration-seconds)<.05)
    }
  }else if(/^[A-Z][1-4]\.jpg$/.test(file)){
    execFileSync('ffmpeg',['-nostdin','-loglevel','error','-i',input,'-vf','scale=304:-2','-q:v','4','-frames:v','1',tmp+'/mini/'+file])
  }
}
const rows=views.map(p=>'<a data-id="'+p.id+'" href="#show-'+p.id+'" aria-current="'+(p.id===film.id)+'"><img alt="" src="./mini/'+p.id+'.jpg" width="74" height="48">'+esc(p.preview)+'</a>').join('\n')
const select=zones.map(z=>'<option value="'+z.slug+'">'+esc(z.name)+'</option>').join('')
const notices=read('TERRAIN.md').split('## Credits\n')[1].split('[Product licence]')[0].trim()
assert(notices.includes('WorldDEM-30')&&notices.includes('European Union'))
const districts=JSON.parse(read('research/areas.json')).corregimientos
const names=new Map(districts.map(row=>[row.issue,row.name]))
const catalog=zones.map(z=>({...z,places:z.places.map(p=>({...p,
  districts:p.districts.map(issue=>({issue,name:names.get(issue)}))
}))}))
const data=JSON.stringify(catalog).replaceAll('<','\\u003c')
put('index.html',read('site/atlas.html').replace('%ZONES%',rows).replace('%OPTIONS%',select)
  .replaceAll('%FILM_ID%',film.id).replaceAll('%FILM_DURATION%',duration(film.seconds))
  .replaceAll('%SHORT_DURATION%',duration(film.short.seconds)).replaceAll('%HERO_TITLE%',esc(hero.preview))
  .replace('%CHAPTERS%',chapters)
  .replaceAll('%FILM_TITLE%',esc(film.title)).replaceAll('%FILM_ALT%',esc(film.alt))
  .replace('%FILM_CAMERA%',esc(hero.camera)).replace('%FILM_ZONE%',esc(featuredZone.name))
  .replace('%TERRAIN%',esc(notices)).replace('</body>','<script type="application/json" id="atlas-data">'+data+'</script></body>'))
put('release.json',JSON.stringify({contributions,scenes:revision.sites.length,areas:zones.length,previews:views.map(v=>v.id),media:hashes},null,2)+'\n')
guard()
removeGenerated(root)
renameSync(tmp,root)
console.log('Published files ready at',root,revision.sites.length,'3D scenes,',views.length,'featured views,',files.length,'media files')
