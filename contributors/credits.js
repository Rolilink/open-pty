// SPDX-License-Identifier: CC0-1.0
import {cartography} from './cartography.js'
const $=id=>document.getElementById(id)
const repo='https://github.com/Rolilink/open-pty/'
const file=path=>repo+'blob/main/'+path
function node(tag,cls,text){
  const el=document.createElement(tag)
  if(cls)el.className=cls
  if(text)el.textContent=text
  return el
}
function anchor(url,label){
  const link=node('a','',label)
  link.href=url
  return link
}
function button(text,name,go){
  const b=node('button','',text)
  b.type='button'
  b.setAttribute('aria-label',name)
  b.onclick=go
  return b
}
const format=new Intl.NumberFormat('en')
const normalize=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const weight={yes:'Yes',no:'None reported',unknown:'Unconfirmed',human:'No agent'}
function use(e){
  const a=e.agents
  if(!a.length)return 'human'
  if(a.some(r=>r.openWeights==='yes'))return 'yes'
  return a.some(r=>r.openWeights==='unknown')?'unknown':'no'
}
const tools=a=>a.agent===a.model?a.model:a.agent+' · '+a.model
const role=a=>a.role[0].toUpperCase()+a.role.slice(1)
const agentName=a=>tools(a)+(a.assumed?' (assumed)':'')
function field(dl,term,val){
  const el=node('dd')
  el.append(val)
  dl.append(node('dt','',term),el)
}
function credit(e,m){
  const dl=node('dl')
  field(dl,'Contributor',e.by)
  for(const a of e.agents){
    const known=m.agentSource&&a.assumed?'Codex · ': ''
    const status=e.agents.length>1&&a.openWeights==='yes'?' · open weights':''
    field(dl,role(a),known+agentName(a)+status+(a.scope?' · '+a.scope:''))
  }
  field(dl,'Open weights',weight[use(e)])
  if(e.issue)field(dl,'Mapping issue',anchor(repo+'issues/'+e.issue,'#'+e.issue))
  return dl
}
function proof(e){
  if(e.pr)return anchor(repo+'pull/'+e.pr,'PR #'+e.pr)
  if(e.commit)return anchor(repo+'commit/'+e.commit,e.commit.slice(0,8))
  return anchor(file(e.path),'Change record')
}
function photoGallery(card,photos,m){
  const ids=m.photos
  if(!ids?.length){
    const text=m.kind==='scene'?'No reference photo is registered for this scene.':
      'This geometry comes from the OSM survey. No photo is registered for this feature.'
    card.append(node('p','muted caption',text))
    return
  }
  let index=0
  const row=node('div','photohead'),controls=node('div'),counter=node('span')
  const fig=node('figure')
  counter.setAttribute('aria-live','polite')
  row.append(node('h3','',m.photoContext?'Area photos':'Reference photos'),controls)
  controls.append(counter)
  function show(i){
    index=(i+ids.length)%ids.length
    const pic=photos[ids[index]]
    counter.textContent=(index+1)+' / '+ids.length
    const caption=node('figcaption')
    const title=pic.title.replace(/^File:/,'').replace(/\.(jpe?g|png)$/i,'')
    const source=title.startsWith('Mapillary')?'Mapillary · '+pic.date:title
    if(pic.captureId){
      caption.append(anchor(pic.url,'Open '+(pic.panorama?'360° view':'street photo')+' · '+pic.date),
        ' by ',anchor(pic.profile,pic.creator),' · ',anchor(pic.licenseUrl,pic.license),' · Mapillary')
    }else{
      caption.append(anchor(pic.url,source),' by '+pic.creator+' · ',anchor(pic.licenseUrl,pic.license),' · Wikimedia Commons')
    }
    fig.replaceChildren()
    if(pic.thumbnail){
      const a=anchor(pic.url,'')
      const image=node('img')
      image.alt=title
      image.loading='lazy'
      image.decoding='async'
      image.referrerPolicy='no-referrer'
      image.width=pic.width
      image.height=pic.height
      image.onerror=()=>{a.textContent='Preview unavailable. Open the original photo.'}
      image.src=pic.thumbnail
      a.append(image)
      fig.append(a)
    }
    fig.append(caption)
  }
  if(ids.length>1)controls.append(button('‹','Previous photo',()=>show(index-1)),button('›','Next photo',()=>show(index+1)))
  card.append(row)
  if(m.photoContext)card.append(node('p','caption',m.photoContext))
  card.append(fig)
  show(0)
}
function inspect(m,{photos,edits}){
  const card=$('card')
  card.replaceChildren()
  card.scrollTop=0
  if(!m){
    card.append(node('h2','','No matching work'),node('p','caption','Try a shorter place name or reset the filters. Unconfirmed model records are listed separately.'))
    return
  }
  const edit=edits[m.edits[0]]
  const category=m.streetScene?'Street network':m.frontage?'Partial frontage':m.kind==='tile'?'Survey tile':m.landscape?'Landscape':m.kind==='district'?'District building':'Blender scene'
  const tier=node('div','profile '+m.detail)
  tier.append(node('i'),(m.detail==='quick'?'Quick':'Detailed')+' · '+category)
  const actions=node('div','actions')
  if(m.views){
    const labels=m.landscape&&m.kind==='district'
      ? ['From above','Approach','From the water']
      : ['From above','Street level',m.streetScene?'Street detail':'Façade detail']
    m.views.forEach((id,index)=>actions.append(anchor('../map/#'+id,labels[index])))
  }else if(m.camera)actions.append(anchor('../map/#'+m.camera,'View in 3D'))
  if(m.frontage)actions.append(anchor('./survey.html#'+m.ref,'Street survey'),proof(edits[m.edits.at(-1)]))
  actions.append(proof(edit),anchor(file(m.register||m.asset),m.register?'Sources':'Map data'))
  const point=(8.97-m.z/110601).toFixed(5)+'° N, '+(79.52-m.x/109967).toFixed(5)+'° W'
  const coordinates=node('p','meta',point)
  card.append(tier,node('h2','',m.name),coordinates,actions,credit(edit,m))
  if(edit.summary)card.append(node('p','caption',edit.summary))
  if(m.counts)card.append(node('p','caption',format.format(m.counts.buildings||0)+' building outlines and '+format.format(m.counts.roads||0)+' road segments in the base survey.'))
  photoGallery(card,photos,m)
  const details=node('details')
  details.append(node('summary','','Evidence and history'))
  if(m.ref)details.append(node('p','',m.ref))
  if(m.note)details.append(node('p','',m.note))
  details.append(node('p','',m.id))
  const jump=node('p')
  jump.append(anchor(file(m.asset),'Open the source file'))
  if(m.agentSource)jump.append(' · ',anchor(file(m.agentSource),'Project credit'))
  details.append(jump)
  const list=node('ol')
  for(const key of m.edits){
    const e=edits[key],li=node('li')
    li.append(e.day+' · ',proof(e),' · '+e.by)
    if(e.summary)li.append(node('p','',e.summary))
    if(e.agents.length)li.append(node('p','muted',e.agents.map(a=>role(a)+' by '+agentName(a)+' · open weights '+weight[a.openWeights].toLowerCase()).join(' / ')))
    if(e.correctedIn)li.append(anchor(repo+'pull/'+e.correctedIn,'Correction #'+e.correctedIn))
    if(e.path)li.append(anchor(file(e.path),'See record'))
    list.append(li)
  }
  details.append(list)
  card.append(details)
}

async function start(){
  async function get(name){
    const r=await fetch('./'+name+'.json')
    if(!r.ok)throw Error(name)
    return r.json()
  }
  const [data,tiles]=await Promise.all([get('register'),get('coast')])
  const {places,edits}=data
  const current=m=>edits[m.edits[0]]
  const pickById=new Map(places.map(m=>[m.id,m]))
  const fromHash=()=>pickById.get(location.hash==='#scene/americasarco'?'scene/americas':location.hash.slice(1))
  const first=fromHash()||pickById.get('scene/princesa')||places.find(m=>m.kind==='scene')
  const names=new Set(),agents=new Set()
  for(const m of places){
    const e=current(m)
    names.add(e.by)
    e.agents.forEach(a=>{agents.add(a.agent);agents.add(a.model)})
    m.search=normalize([m.name,m.id,m.district,m.ref,e.by,e.summary,e.pr&&'#'+e.pr,...e.agents.map(tools)].join(' '))
  }
  for(const [key,values] of [['by',names],['agent',agents]]){
    for(const v of [...values].sort())$(key).add(new Option(v,v))
  }
  let selected=first,results=[]
  const draw=cartography($('map'),tiles,m=>choose(m,false))
  function choose(m,focus='zoom'){
    selected=m
    if(m)$('results').value=m.id
    $('results').disabled=$('next').disabled=$('prev').disabled=!m
    $('status').hidden=!!m
    if(!m)$('status').textContent='No results for these filters'
    const hash=m?'#'+m.id:''
    if(location.hash!==hash)history.replaceState(null,'',hash||location.pathname)
    draw(results,m,focus)
    inspect(m,data)
  }
  function filter(initial=false){
    const terms=normalize($('query').value.trim()).split(/\s+/)
    const tier=$('tier').value,agent=$('agent').value,by=$('by').value,weights=$('weights').value
    results=places.filter(m=>{
      const e=current(m)
      if(tier==='tile'?m.kind!=='tile':m.kind==='tile'||tier&&tier!==m.detail)return false
      if(agent&&!e.agents.some(a=>a.agent===agent||a.model===agent))return false
      if(by&&by!==e.by||weights&&weights!==use(e))return false
      return terms.every(v=>m.search.includes(v))
    }).sort((a,b)=>a.name.localeCompare(b.name,'es'))
    $('count').textContent=format.format(results.length)+(tier==='tile'?' survey tiles':results.length===1?' model':' models')
    const changed=[tier,agent,by,weights,...terms].filter(Boolean).length
    $('toggle').textContent=changed?'Filters ('+changed+')':'Filters'
    $('results').replaceChildren(...results.map(m=>new Option(m.name,m.id)))
    const known=results.includes(selected)
    const chosen=known?selected:results[0]
    choose(chosen,initial?false:results.length===1?'zoom':terms[0]||!known||changed?'all':false)
  }
  function jump(){
    const m=fromHash()
    if(!m)return
    selected=m
    if(!results.includes(m)){
      for(const k of ['query','by','weights','agent','tier'])$(k).value=''
      if(m.kind==='tile')$('tier').value='tile'
      filter(true)
    }
    choose(m,'zoom')
  }
  $('filters').onsubmit=e=>e.preventDefault()
  $('filters').onreset=()=>queueMicrotask(()=>{selected=pickById.get('scene/princesa')||first;filter(true);$('city').click()})
  $('toggle').onclick=()=>$('toggle').setAttribute('aria-expanded',String($('toggle').getAttribute('aria-expanded')!=='true'))
  let timer
  $('query').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>filter(),140)}
  for(const k of ['by','agent','tier','weights'])$(k).onchange=()=>filter()
  $('results').onchange=e=>choose(pickById.get(e.target.value))
  for(const [id,d] of [['next',1],['prev',-1]])$(id).onclick=()=>choose(results[(results.indexOf(selected)+d+results.length)%results.length])
  window.addEventListener('hashchange',jump)
  const linked=!!fromHash()
  if(first.kind==='tile')$('tier').value='tile'
  filter(true)
  if(linked)draw(results,selected,'zoom')
}
start().catch(e=>{
  console.error(e)
  $('status').hidden=false
  $('status').textContent='Could not load the register. Reload this page or download the records below.'
})
