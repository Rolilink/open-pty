// SPDX-License-Identifier: CC0-1.0
const zones=JSON.parse(document.getElementById('atlas-data').textContent)
const byId=id=>document.getElementById(id)
const dialog=document.querySelector('dialog')
const video=dialog.querySelector('video')
const repo='https://github.com/Rolilink/open-pty'
const area=byId('area')
const routes=Array.from(document.querySelectorAll('.routes a'))
const reduce=window.matchMedia('(prefers-reduced-motion: reduce)')
let selected='C1'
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
  byId('image').alt=place.preview+' in Open PTY'
  byId('image').src='./media/'+id+'.jpg'
  byId('enter').href='./map/#'+place.camera
  const tour=byId('tour')
  tour.href='#tour-'+zone.slug
  tour.lastChild.textContent=' '+zone.details.length*3+'s tour'
  showTasks(zone)
}
function watch(zone){
  const file=zone?zone.slug:'open-pty'
  const title=zone?zone.name+' · '+zone.details.length*3+'s':'Panama City in 3D · 36s'
  const url='./media/'+file+'.mp4'
  byId('film-title').textContent=title
  byId('download').href=url
  byId('transcript').href=repo+(zone?'/tree/main/zones/'+zone.slug:'/blob/main/zones/FILM.md')
  byId('transcript').textContent=zone?'Tour stops':'Transcript and music'
  video.poster='./media/'+(zone?zone.cover:'film-cover')+'.jpg'
  video.src=url
  video.muted=false
  video.setAttribute('aria-label',title)
  if(!dialog.open)dialog.showModal()
  if(!reduce.matches||navigator.userActivation?.isActive)video.play().catch(()=>{})
}
function dismiss(){
  if(dialog.open)dialog.close()
  video.pause()
  video.removeAttribute('src')
  video.load()
}
function route(){
  const hash=location.hash.slice(1)
  if(hash==='film')return watch(null)
  const zone=zones.find(z=>z.details.length&&hash==='tour-'+z.slug)
  if(zone){
    if(!zone.places.some(p=>p.id===selected))focusView(zone.cover)
    return watch(zone)
  }
  if(dialog.open)dismiss()
  if(hash.startsWith('show-'))focusView(hash.slice(5))
  else if(!hash)focusView('C1')
}
function exit(){
  dismiss()
  history.replaceState(null,'','#show-'+selected)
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
focusView('C1')
route()
