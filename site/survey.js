// SPDX-License-Identifier: CC0-1.0
import {cartography} from './cartography.js'

const $=id=>document.getElementById(id)
const gh='https://github.com/Rolilink/open-pty/'
const clean=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
const label=area=>({Balboa:'Avenida Balboa',Paitilla:'Punta Paitilla'})[area]||area
function el(tag,text,cls){
  const a=document.createElement(tag)
  if(text)a.textContent=text
  if(cls)a.className=cls
  return a
}
function link(url,name){
  const a=el('a',name)
  a.href=url
  return a
}
function field(dl,title,value){
  const data=el('dd')
  data.append(value)
  dl.append(el('dt',title),data)
}
function details(card,m){
  if(!m){
    card.append(el('h2','No matching sites'),el('p','Try another area, remove a filter or check the name.'))
    return
  }
  const ns=m.id.startsWith('w')?'way':'relation'
  const source='https://www.openstreetmap.org/'+ns+'/'+m.id.slice(1)
  const status=el('div',null,'profile '+m.state)
  status.append(el('i'),m.levels===null?'Unknown floor count':m.levels+(m.levels===1?' mapped floor':' mapped floors'))
  card.append(status,el('h2',m.name),el('p',m.areas.map(label).join(' · '),'meta'))
  const dl=el('dl')
  field(dl,'OSM site',link(source,m.id))
  field(dl,'Survey version',link(source+'/history','v'+m.version))
  if(m.owner){
    field(dl,'Linked model',m.modelName)
    field(dl,'Model detail',m.frontage?'Quick · Partial frontage':m.detail==='detailed'?'Detailed':'Quick')
    field(dl,'Last edit by',m.by)
  }else field(dl,'Linked model','None recorded')
  const actions=el('div',null,'actions')
  if(m.owner)actions.append(link('./#'+m.owner,'Credits, photos and 3D'))
  actions.append(link('../map/#block-'+Math.round(m.x)+'_'+Math.round(m.z),'View surroundings'))
  card.append(dl,actions)
  const help=el('div',null,'nextstep')
  const title=m.state==='unknown'?'Check the floors':m.state==='below'?'Below the three-floor threshold':m.owner?'Check the model':'Model this site'
  let guidance=m.state==='unknown'
    ?'Check the current OSM record and look for open photos that show the whole building. Record visible tiers as estimates. A height alone cannot confirm the number of floors.'
    :m.state==='below'?'This building falls outside the current three-floor survey target. Check the mapped parts before proposing a correction.'
    :m.owner?'Check the approach, corners and roof against open photos. Include comparison views in your PR.'
    :'Start from the mapped outline and floor count. Check adjoining walls before adding windows or balconies.'
  if(m.owner&&m.levels===null)guidance+=' This site already links to geometry. Check its record before adding another model.'
  help.append(el('h3',title),el('p',guidance),link(gh+'tree/main/research','Find the barrio issue'),' · ',
    link(gh+'tree/main/.agents/skills/map-open-pty','Open data guide'))
  card.append(help)
}

async function start(){
  const fetchData=async file=>{
    const res=await fetch('./'+file+'.json')
    if(!res.ok)throw Error(file)
    return res.json()
  }
  const [{sites,minimum},tiles]=await Promise.all([fetchData('survey'),fetchData('coast')])
  for(const s of sites){
    s.state=s.levels===null?'unknown':s.levels<minimum?'below':'known'
    s.symbol={known:true,below:'diamond',unknown:false}[s.state]
    s.color={known:'#006978',below:'#606f83',unknown:'#ac511d'}[s.state]
    s.name=s.name||s.modelName||'Building '+s.id
    s.terms=clean([s.id,s.name,s.modelName||'',...s.areas.map(label)].join(' '))
  }
  const lookup=new Map(sites.map(m=>[m.id,m]))
  const linked=()=>lookup.get(location.hash.slice(1))
  let current=linked()||lookup.get('w105559827'),subset=[],scope=[]
  const draw=cartography($('map'),tiles,m=>select(m,false))
  function select(m,focus){
    current=m
    $('results').disabled=$('next').disabled=$('prev').disabled=!m
    if(m)$('results').value=m.id
    $('status').hidden=!!m
    if(!m)$('status').textContent='No matching sites'
    const hash=m?'#'+m.id:''
    if(location.hash!==hash)history.replaceState(null,'',location.pathname+hash)
    draw(subset,m,focus)
    const card=$('card')
    card.replaceChildren()
    card.scrollTop=0
    const summary=el('div',null,'summary')
    const eligible=scope.filter(r=>r.state==='known')
    const missing=scope.filter(r=>r.state==='unknown')
    const n=eligible.filter(r=>r.owner).length
    const known=el('p'),unknown=el('p')
    known.append(el('strong',eligible.length?n+' / '+eligible.length:'None'),
      eligible.length?'3+ floor sites with a model':'Confirmed 3+ floors')
    const button=el('button','Unknown floors')
    button.type='button'
    button.onclick=()=>{
      $('floors').value='unknown'
      $('owner').value=$('query').value=''
      filter()
    }
    unknown.append(el('strong',String(missing.length)),button)
    summary.append(el('p',label($('zone').value)||'All study areas','scope'),known,unknown)
    card.append(summary)
    details(card,m)
  }
  function filter(focus='all'){
    const zone=$('zone').value,state=$('floors').value,owner=$('owner').value
    const words=clean($('query').value.trim()).split(/\s+/)
    scope=sites.filter(s=>!zone||s.areas.includes(zone))
    subset=scope.filter(s=>{
      if(state&&state!==s.state)return false
      if(owner==='yes'&&!s.owner||owner==='no'&&s.owner)return false
      if((owner==='detailed'||owner==='quick')&&s.detail!==owner)return false
      return words.every(w=>s.terms.includes(w))
    }).sort((a,b)=>a.name.localeCompare(b.name,'es',{numeric:true}))
    const filters=[zone,state,owner,...words].filter(Boolean)
    $('toggle').textContent=filters.length?'Filters ('+filters.length+')':'Filters'
    $('count').textContent=subset.length+(subset.length===1?' site':' sites')
    $('results').replaceChildren(...subset.map(s=>new Option(s.name+' · '+(s.levels??'?')+' fl.',s.id)))
    select(subset.includes(current)?current:subset[0],subset.length===1?'zoom':focus)
  }
  const form=$('filters')
  form.onsubmit=e=>e.preventDefault()
  form.onreset=()=>queueMicrotask(()=>{current=lookup.get('w105559827');filter()})
  $('toggle').onclick=()=>$('toggle').setAttribute('aria-expanded',String($('toggle').getAttribute('aria-expanded')!=='true'))
  for(const k of ['zone','owner','floors'])$(k).onchange=()=>filter()
  let timer
  $('query').oninput=()=>{clearTimeout(timer);timer=setTimeout(()=>filter(),120)}
  $('results').onchange=e=>select(lookup.get(e.target.value),'zoom')
  $('all').onclick=()=>draw(subset,current,sites)
  for(const [id,d] of [['next',1],['prev',-1]])$(id).onclick=()=>select(subset[(subset.indexOf(current)+d+subset.length)%subset.length],'zoom')
  window.addEventListener('hashchange',()=>{
    const m=linked()
    if(!m)return
    if(!subset.includes(m)){
      for(const k of ['zone','floors','owner','query'])$(k).value=''
    }
    current=m
    filter('zoom')
  })
  filter(linked()?'zoom':'all')
}
start().catch(error=>{
  console.error(error)
  $('status').hidden=false
  $('status').textContent='Unable to load the survey. Reload or use the download link below.'
})
