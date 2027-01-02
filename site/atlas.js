// SPDX-License-Identifier: CC0-1.0
const zones=JSON.parse(document.getElementById('atlas-data').textContent)
const byId=id=>document.getElementById(id)
const dialog=document.querySelector('dialog')
const video=dialog.querySelector('video')
const repo='https://github.com/Rolilink/open-pty'
const area=byId('area')
const routes=Array.from(document.querySelectorAll('.routes a'))
const reduce=window.matchMedia('(prefers-reduced-motion: reduce)')
const scene=document.querySelector('.scene')
const {feature,filmTitle,duration,short}=scene.dataset
const featureAlt=byId('image').alt
const featureTitle=byId('title').textContent
let selected=feature
function link(url,label,className=''){
  const a=document.createElement('a')
  a.href=url
  a.textContent=label
  a.className=className
  return a
}

function showTasks(zone){
  const root=repo+'/tree/main/zones/'+zone.slug+'/'
  byId('intro').textContent=zone.intro
  area.value=zone.slug
  const tasks=zone.places.map(place=>{
    const row=document.createElement('article')
    if(place.preview){
      const image=document.createElement('img')
      image.alt='Open '+place.preview+' in 3D'
      image.src='./mini/'+place.id+'.jpg'
      image.loading='lazy'
      const preview=link('./map/#'+place.camera,'')
      preview.append(image)
      row.append(preview)
    }else row.className='plain'
    const content=document.createElement('div')
    const note=document.createElement('p')
    note.textContent=place.task
    content.append(link(root+place.id+'/',place.id+' · '+place.title,'task'),note)
    const districts=document.createElement('div')
    districts.className='districts'
    for(const {issue,name} of place.districts){
      const item=link(repo+'/issues/'+issue,name+' ↗','issue')
      item.setAttribute('aria-label',name+' · #'+issue)
      districts.append(item)
    }
    content.append(districts)
    row.append(content)
    return row
  })
  byId('tasks').replaceChildren(...tasks)
  byId('folder').href=root
  byId('epic').href=repo+'/issues/'+zone.epic
  byId('epic').textContent='Zone epic #'+zone.epic+' ↗'
}
function focusView(id){
  const zone=zones.find(z=>z.places.some(p=>p.preview&&p.id===id))
  if(!zone)return
  selected=id
  const place=zone.places.find(p=>p.id===id)
  for(const row of routes)row.setAttribute('aria-current',String(row.dataset.id===id))
  byId('title').textContent=place.preview
  byId('location').textContent=zone.name
  const isFilm=id===feature
  scene.classList.toggle('is-film',isFilm)
  byId('image').alt=isFilm?featureAlt:place.preview+' in Open PTY'
  byId('image').src='./media/'+id+'.jpg'
  byId('enter').href='./map/#'+place.camera
  const tour=byId('tour')
  tour.href=isFilm?'#film':'#tour-'+zone.slug
  tour.lastChild.textContent=isFilm?' Film · '+duration:' '+zone.details.length*3+'s tour'
  tour.setAttribute('aria-label',isFilm?'Watch '+filmTitle+' · '+duration:'Watch the '+zone.name+' tour')
  showTasks(zone)
}
const bridgeWatch=byId('bridge-watch')
const filmError=byId('film-error')
const chapterBar=byId('chapters')
const stops=Array.from(chapterBar.querySelectorAll('button'))
const alternate=byId('alternate')
function markChapter(){
  if(chapterBar.hidden)return
  const active=stops.filter(stop=>+stop.dataset.at<=video.currentTime).at(-1)
  for(const stop of stops){
    if(stop===active)stop.setAttribute('aria-current','true')
    else stop.removeAttribute('aria-current')
  }
}
video.addEventListener('timeupdate',markChapter)
for(const stop of stops)stop.onclick=()=>{
  video.currentTime=+stop.dataset.at
  markChapter()
  video.play().catch(()=>{})
}
function watch(zone,plaza=false){
  const file=zone?zone.slug:plaza?'plaza-de-francia':'open-pty'
  const title=plaza?featureTitle+' · '+short:filmTitle+' · '+duration
  playFilm({
    title:zone?zone.name+' · '+zone.details.length*3+'s':title,
    url:'./media/'+file+'.mp4',
    poster:'./media/'+(zone?zone.cover:plaza?feature:'film-cover')+'.jpg',
    more:repo+(zone?'/tree/main/zones/'+zone.slug:'/blob/main/zones/FILM.md'),
    label:zone?'Tour stops':'Guide & credits',
    film:zone?null:file
  })
}
function watchBridge(){
  playFilm({
    title:'Puente de las Américas · Gilberto Ramos',
    url:bridgeWatch.dataset.film,
    poster:bridgeWatch.querySelector('img').src,
    credits:byId('bridge-credits').href,
    more:byId('bridge-map').href,
    label:byId('bridge-map').textContent
  })
}
function playFilm({title,url,poster,credits,more,label,film}){
  chapterBar.hidden=film!=='open-pty'
  alternate.hidden=!film
  alternate.href=chapterBar.hidden?'#film':'#plaza-film'
  alternate.textContent=chapterBar.hidden?'City film · '+duration:'Plaza short · '+short
  byId('film-title').textContent=title
  const source=byId('download')
  source.href=credits||url
  source.textContent=credits?'Film and credits on GitHub ↗':'Download MP4'
  source.toggleAttribute('download',!credits)
  byId('transcript').href=more
  byId('transcript').textContent=label
  filmError.hidden=true
  video.hidden=false
  video.onerror=()=>{
    video.hidden=true
    chapterBar.hidden=true
    filmError.textContent=credits
      ? 'The film couldn’t play here. Open the original in Gilberto’s GitHub post below.'
      : 'The video couldn’t play here. Try the MP4 link below.'
    filmError.hidden=false
  }
  video.poster=poster
  video.src=url
  markChapter()
  video.muted=false
  video.setAttribute('aria-label',title)
  if(!dialog.open)dialog.showModal()
  if(!reduce.matches||navigator.userActivation?.isActive)video.play().catch(()=>{})
}
function dismiss(){
  if(dialog.open)dialog.close()
  video.onerror=null
  video.pause()
  video.removeAttribute('src')
  video.load()
}
function route(){
  const hash=location.hash.slice(1)
  if(hash==='film')return watch(null)
  if(hash==='plaza-film')return watch(null,true)
  if(hash==='bridge-film')return watchBridge()
  const zone=zones.find(z=>z.details.length&&hash==='tour-'+z.slug)
  if(zone){
    if(selected===feature||!zone.places.some(p=>p.id===selected))focusView(zone.cover)
    return watch(zone)
  }
  if(dialog.open)dismiss()
  if(hash.startsWith('show-'))focusView(hash.slice(5))
  else if(!hash)focusView(feature)
}
function exit(){
  dismiss()
  const bridge=location.hash==='#bridge-film'
  history.replaceState(null,'',bridge?'#bridge':'#show-'+selected)
  if(bridge)bridgeWatch.focus()
}
byId('close').onclick=exit
dialog.oncancel=e=>{e.preventDefault();exit()}
dialog.onclick=e=>{if(e.target===dialog)exit()}
area.onchange=()=>showTasks(zones.find(z=>z.slug===area.value))
for(const row of routes)row.onclick=e=>{
  if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return
  e.preventDefault()
  history.replaceState(null,'',row.hash)
  focusView(row.dataset.id)
}
window.addEventListener('hashchange',route)
focusView(feature)
route()
