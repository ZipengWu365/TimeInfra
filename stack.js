'use strict'
document.documentElement.classList.add('interactive')
function saveFile(name, content) {
  const anchor=document.createElement('a')
  anchor.download=name
  anchor.href=URL.createObjectURL(content instanceof Blob?content:new Blob([content],{type:'text/plain;charset=utf-8'}))
  anchor.click()
  setTimeout(()=>URL.revokeObjectURL(anchor.href),3000)
}
const menus=document.querySelectorAll('.dropdown')
function reveal(){
  const item=document.getElementById(location.hash.slice(1))
  if(item?.closest('.about details')){
    item.closest('details').open=true
    item.scrollIntoView({block:'start'})
  }
}
document.addEventListener('click',ev=>{
  for(const menu of menus)if(!menu.contains(ev.target)||ev.target.closest('a'))menu.open=false
})
document.addEventListener('keydown',ev=>{
  if(ev.key==='Escape')for(const m of menus)if(m.open){m.open=false;m.querySelector('summary').focus()}
})
window.addEventListener('hashchange',reveal)
reveal()
