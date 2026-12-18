'use strict'
const picker = document.getElementById('protocol')
const protocols = Array.from(document.querySelectorAll('.protocol'))
const overview=document.getElementById('atlas-overview')
const originalOverview=overview.textContent
function showProtocol() {
  const active = protocols.find(p=>p.id===location.hash.slice(1)) || document.getElementById('jena_weather-H-short')
  protocols.forEach(p=>p.hidden=p!==active)
  picker.value=active.id
  overview.textContent=active.dataset.section==='wrist'
    ?'Wrist EMG captures muscle activity through electrodes on the skin. Choose a task to check the input, test participants and score.'
    :originalOverview
  document.getElementById('notice').textContent=''
}
picker.onchange=()=>{history.pushState(null,'','#'+picker.value); showProtocol()}
window.addEventListener('hashchange',showProtocol)
showProtocol()
document.addEventListener('click',async event=>{
  const mode=event.target.dataset.copy
  if(!mode)return
  const page=event.target.closest('.protocol')
  const sources=[...new Set([...page.querySelectorAll('a[href^="https:"]')].map(a=>a.href))]
  const note=page.querySelector('.note').textContent
  const tex=x=>x.replace(/[&_#%$]/g,'\\$&')
  const text=mode==='tex'?'\\paragraph{Protocol comparison} '+tex(note)+'\n'+sources.map(u=>'\\url{'+u+'}').join('\n'):
    note+'\n\n'+sources.map((u,i)=>'- [Protocol source '+(i+1)+']('+u+')').join('\n')
  if(mode==='save')return saveFile(page.id+'.md',text)
  try{await navigator.clipboard.writeText(text);document.getElementById('notice').textContent='Copied'}
  catch{window.prompt('Copy protocol note',text)}
})

