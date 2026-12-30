// SPDX-License-Identifier: CC0-1.0
// A lightweight fallback while the same viewer streams at its normal rate.
const city=document.getElementById('city')
const state=document.getElementById('status')
const brand=document.querySelector('.brand')
if(brand){
  const home=document.createElement('a')
  home.href='../'
  home.className=brand.className
  home.style.cssText='color:inherit;text-decoration:none;pointer-events:auto;width:max-content'
  home.setAttribute('aria-label','Return to Open PTY gallery')
  home.append(...brand.childNodes)
  brand.replaceWith(home)
}
const hint=document.getElementById('load-hint')
const show=()=>{
  if(city.dataset.stats){
    hint.hidden=true
    observer.disconnect()
    clearTimeout(timer)
  }
}
const observer=new MutationObserver(show)
observer.observe(city,{attributes:true,attributeFilter:['data-stats']})
const timer=setTimeout(()=>{
  if(!city.dataset.stats){
    hint.replaceChildren('The scene is taking a while. Check WebGL 2 support or ')
    const link=document.createElement('a')
    link.href='../'
    link.textContent='see the lightweight tours'
    hint.append(link,'.')
  }
},16000)
show()
