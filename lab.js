'use strict'
const plain=s=>s.normalize('NFKC').toLowerCase().replace(/[-_/·&\s]+/g,' ').trim()

// ---- Contamination table search & dataset pill filters
const leakRows=[...document.querySelectorAll('[data-leak-row]')]
const leakQuery=document.getElementById('leak-query')
const leakReset=document.getElementById('leak-reset')
const leakStatus=document.getElementById('leak-status')
const leakEmpty=document.getElementById('leak-empty')
const dsPills=[...document.querySelectorAll('[data-leak-filter]')]
const leakIndex=new Map(leakRows.map(row=>[row,plain(row.dataset.find||'')]))
const defaultStatus=leakStatus?.textContent||''

function filterContamination(){
  if(!leakQuery)return
  const raw=leakQuery.value.trim()
  const words=plain(raw).split(' ').filter(Boolean)
  let shown=0
  for(const row of leakRows){
    const hay=leakIndex.get(row)
    const hit=!words.length||words.every(w=>hay.includes(w))
    row.hidden=!hit
    if(hit)shown++
  }
  for(const pill of dsPills){
    pill.setAttribute('aria-pressed',String(plain(pill.dataset.leakFilter)===plain(raw)&&Boolean(raw)))
  }
  leakReset.hidden=!raw
  leakEmpty.hidden=shown>0
  leakStatus.textContent=raw?shown+(shown===1?' matching model':' matching models')+' for “'+raw+'”':defaultStatus
}
if(leakQuery){
  leakQuery.oninput=filterContamination
  document.getElementById('leak-search-form').onsubmit=ev=>{ev.preventDefault();filterContamination()}
  leakReset.onclick=()=>{leakQuery.value='';filterContamination();leakQuery.focus()}
  for(const pill of dsPills){
    pill.onclick=()=>{
      const next=plain(leakQuery.value)===plain(pill.dataset.leakFilter)?'':pill.dataset.leakFilter
      leakQuery.value=next
      filterContamination()
    }
  }
}

// ---- Anti-leakage playbook category filter
const pitfallCards=[...document.querySelectorAll('.pitfall-card')]
const pitfallButtons=[...document.querySelectorAll('[data-pitfall]')]
let activePitfall=''

function filterPlaybook(){
  for(const card of pitfallCards){
    card.hidden=Boolean(activePitfall&&card.dataset.pitfallGroup!==activePitfall)
  }
  for(const btn of pitfallButtons){
    btn.setAttribute('aria-pressed',String(btn.dataset.pitfall===activePitfall))
  }
}
for(const btn of pitfallButtons){
  btn.onclick=()=>{
    activePitfall=btn.dataset.pitfall===activePitfall&&activePitfall?'':btn.dataset.pitfall
    filterPlaybook()
  }
}

function revealAnchor(){
  const id=location.hash.slice(1)
  if(!id)return
  const el=document.getElementById(id)
  if(el?.classList.contains('pitfall-card')&&el.hidden){
    activePitfall=''
    filterPlaybook()
    el.scrollIntoView()
  }
}
window.addEventListener('hashchange',revealAnchor)
revealAnchor()
