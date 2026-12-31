'use strict'
const el=(tag,cls,...kids)=>{const n=document.createElement(tag);if(cls)n.className=cls;n.append(...kids);return n}
const link=(url,text)=>{const a=el('a','',text);a.href=url;return a}
const plain=s=>s.normalize('NFKC').toLowerCase().replace(/[-_/·&\s]+/g,' ').trim()

// ---- Task-first Benchmark Directory (all 45 benchmarks)
const benchCards=[...document.querySelectorAll('.bench-card')]
const scopeButtons=[...document.querySelectorAll('[data-scope]')]
const benchQuery=document.getElementById('bench-query')
const benchReset=document.getElementById('bench-reset')
const benchStatus=document.getElementById('bench-status')
const benchEmpty=document.getElementById('bench-empty')
const forecastCallout=document.getElementById('forecast-callout')
const benchIndex=new Map(benchCards.map(card=>[card,plain(card.dataset.find||'')]))
let activeScope=''

function filterBenchmarks(){
  const words=plain(benchQuery.value).split(' ').filter(Boolean)
  let shown=0
  for(const card of benchCards){
    const scopes=(card.dataset.scopes||'').split(' ').filter(Boolean)
    const matchScope=!activeScope||scopes.includes(activeScope)
    const hay=benchIndex.get(card)
    const matchText=!words.length||words.every(w=>w.length>2?hay.includes(w):(' '+hay).includes(' '+w))
    card.hidden=!(matchScope&&matchText)
    if(!card.hidden)shown++
  }
  for(const btn of scopeButtons)btn.setAttribute('aria-pressed',String(btn.dataset.scope===activeScope))
  const activeLabel=scopeButtons.find(b=>b.dataset.scope===activeScope)?.firstChild?.textContent?.trim()||''
  benchReset.hidden=!activeScope&&!words.length
  forecastCallout.hidden=activeScope!=='task:forecasting'
  benchStatus.textContent=shown===benchCards.length?'Showing all '+shown+' benchmarks':
    shown+(shown===1?' matching benchmark':' matching benchmarks')+(activeScope?' in '+activeLabel:'')
  if(shown===0){
    benchEmpty.replaceChildren('No catalogued benchmark matches this filter yet — ',
      link('resources.html#type=all&q='+encodeURIComponent(benchQuery.value.trim()),'search the full catalog →'))
    benchEmpty.hidden=false
  }else benchEmpty.hidden=true
}
function setScope(scope){
  activeScope=scopeButtons.some(b=>b.dataset.scope===scope)?scope:''
  filterBenchmarks()
}
for(const btn of scopeButtons)btn.onclick=()=>{
  setScope(btn.dataset.scope===activeScope&&activeScope?'':btn.dataset.scope)
}
document.addEventListener('click',ev=>{
  const tag=ev.target.closest('[data-pick-scope]')
  if(!tag)return
  setScope(tag.dataset.pickScope)
  document.getElementById('directory').scrollIntoView()
})
benchQuery.oninput=filterBenchmarks
document.getElementById('bench-search-form').onsubmit=ev=>{ev.preventDefault();filterBenchmarks()}
benchReset.onclick=()=>{activeScope='';benchQuery.value='';filterBenchmarks();benchQuery.focus()}

// ---- Forecasting model picker (FEV-Bench & TIME)
const D=window.ATLAS
const picker=document.getElementById('picker')
const COLUMN={data:2,every:3,ahead:4}
const answer=document.getElementById('answer')
const why=document.getElementById('why')
const picksBox=document.getElementById('picks')
const plural=(n,word)=>n+' '+word+(n===1?'':'s')
const saving=v=>100*(1-Math.exp(v/1000))
const fewer=v=>{const n=Math.round(saving(v));return Math.abs(n)+'% '+(n>=0?'less':'more')+' error'}
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length
const pick=(key,value)=>{const all=[...picker.elements[key]];(all.find(x=>x.value===value)||all[0]).checked=true}
const chosen=()=>Object.fromEntries(Object.keys(COLUMN).map(k=>[k,picker.elements[k].value]))
const matching=(board,want)=>board.tests.map((t,i)=>i).filter(i=>Object.entries(want).every(([k,v])=>!v||board.tests[i][COLUMN[k]]===v))
const sources=(board,ids)=>new Set(ids.map(i=>board.tests[i][1])).size
const total=want=>D.boards.reduce((n,b)=>n+matching(b,want).length,0)

function rank(board,ids){
  return board.models.filter(r=>!picker.elements.open.checked||D.models[r.m].open)
    .map(r=>({...r,score:mean(ids.map(i=>r.r[i]))})).sort((a,b)=>a.score-b.score||a.m-b.m)
}
function places(list){
  const seen=[],out=new Map()
  for(const r of list){
    const f=D.models[r.m].family
    out.set(r.m,seen.length-(seen.includes(f)?1:0))
    if(!seen.includes(f))seen.push(f)
  }
  return out
}
function choose(lists){
  if(!lists.length)return []
  const place=lists.map(places),at=(p,m)=>p.has(m)?p.get(m):Infinity
  const shared=lists[0].map(r=>r.m).filter(m=>place.every(p=>at(p,m)<D.near))
  if(lists.length>1){
    const worst=m=>Math.max(...place.map(p=>p.get(m))),sum=m=>place.reduce((s,p)=>s+p.get(m),0)
    shared.sort((a,b)=>worst(a)-worst(b)||sum(a)-sum(b))
  }
  const seen=new Set()
  return shared.filter(m=>{const f=D.models[m].family;return !seen.has(f)&&seen.add(f)}).slice(0,3)
}
function level(board,ids,list){
  const groups=[...new Set(ids.map(i=>board.tests[i][1]))].map(s=>ids.filter(i=>board.tests[i][1]===s))
  if(groups.length<5)return null
  let seed=7
  const random=()=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}
  const draws=Array.from({length:400},()=>groups.map(()=>Math.floor(random()*groups.length)))
  const size=groups.map(g=>g.length),best=list[0],out=new Set()
  for(const r of list.slice(1)){
    const gap=groups.map(g=>g.reduce((s,i)=>s+r.r[i]-best.r[i],0))
    const means=draws.map(d=>d.reduce((s,g)=>s+gap[g],0)/d.reduce((s,g)=>s+size[g],0)).sort((a,b)=>a-b)
    if(means[9]<=0)out.add(r.m)
  }
  return out
}
function links(m){
  const p=el('p','links')
  if(m.hub)p.append(link('resources.html#type=model&q='+encodeURIComponent(m.hub),'Model details →'))
  if(m.url)p.append(link(m.url,m.url.includes('huggingface.co')?'Weights ↗':m.open?'Code ↗':'Project page ↗'))
  return p
}
const facts=(m,tag)=>[m.size,m.licence,tag,m.open?'':'No public weights'].filter(Boolean).map(x=>el('small','',x))

function detail(board,ids,r){
  const m=D.models[r.m],box=el('div','more')
  const order=[...ids].sort((a,b)=>r.r[a]-r.r[b])
  const wins=ids.filter(i=>r.r[i]<0).length
  const dots=el('div','tests')
  dots.setAttribute('role','img')
  dots.setAttribute('aria-label','Beat the baseline on '+wins+' of '+plural(ids.length,'test'))
  for(const i of order){
    const dot=el('i',r.r[i]<0?'':'worse')
    dot.title=board.tests[i][0]+' · '+fewer(r.r[i])
    dots.append(dot)
  }
  const worst=order[order.length-1]
  box.append(dots,el('p','','Beat the simple baseline on '+wins+' of '+plural(ids.length,'test')+'. '+
    (ids.length>1?'Weakest on '+board.tests[worst][0]+' ('+fewer(r.r[worst])+').':'')))
  const swapped=(r.o||[]).filter(i=>ids.includes(i)).length,missing=(r.x||[]).filter(i=>ids.includes(i)).length
  if(swapped)box.append(el('p','','Trained on the data in '+plural(swapped,'test')+', so '+(swapped===1?'that score comes':'those scores come')+' from Chronos-Bolt.'))
  if(missing)box.append(el('p','','No result for '+plural(missing,'test')+'. Counted as equal to the baseline.'))
  if(!m.licence)box.append(el('p','','We haven’t checked the licence. Read it on the model’s page.'))
  box.append(links(m))
  return box
}
function row(board,ids,r,i,near){
  const m=D.models[r.m]
  const summary=el('summary','',el('b','',String(i+1)),el('span','who',el('strong','',m.name),...facts(m,r.t),...(near?[el('small','near','Too close to call')]:[])),
    el('span','span'+(r.score>=0?' worse':''),fewer(r.score)))
  const d=el('details','',summary)
  d.dataset.model=r.m
  d.addEventListener('toggle',()=>{if(d.open&&!d.querySelector('.more'))d.append(detail(board,ids,r))})
  return el('li','',d)
}
function drawBoard(board,ids,list){
  const box=document.getElementById('board-'+board.id.toLowerCase()),n=sources(board,ids)
  const items=box.querySelector('.standing'),foot=box.querySelector('.board-foot'),basis=box.querySelector('.basis')
  items.replaceChildren();foot.replaceChildren()
  if(!ids.length){basis.textContent='No tests like this.';return}
  basis.textContent=plural(ids.length,'test')+' from '+plural(n,'dataset')
  if(!list)basis.textContent+='. Too few to rank models fairly.'
  else{
    const near=level(board,ids,list)
    if(!near)basis.textContent+='. Few datasets, so treat the order as a hint.'
    const draw=(from,to)=>items.append(...list.slice(from,to).map((r,i)=>row(board,ids,r,from+i,near&&near.has(r.m))))
    draw(0,8)
    if(list.length>8){
      const all=el('button','','Show all '+list.length)
      all.type='button'
      all.onclick=()=>{draw(8);all.remove()}
      foot.append(all)
    }
  }
  const tests=el('details','used',el('summary','',ids.length===1?'See the test':'See the '+ids.length+' tests'))
  tests.append(el('ul','',...ids.map(i=>el('li','',el('b','',board.tests[i][0]),' '+board.tests[i][6]+', '+plural(board.tests[i][5],'step')+' ahead'))))
  foot.append(tests)
}
function counts(want){
  for(const key of Object.keys(COLUMN))for(const input of picker.elements[key]){
    const n=total({...want,[key]:input.value})
    input.nextElementSibling.querySelector('small').textContent=n
    input.disabled=!n&&!input.checked
  }
}
const tagOf=m=>D.boards.flatMap(b=>b.models).find(r=>r.m===m&&r.t)?.t
function absent(used){
  if(used.length<2)return ''
  for(const [i,u] of used.entries()){
    const other=used[1-i],m=u.list[0].m
    if(!other.list.some(r=>r.m===m))return D.models[m].name+' leads '+u.board.name+', but '+other.board.name+' has no result for it.'
  }
  return ''
}
function draw(){
  const want=chosen(),used=[]
  counts(want)
  for(const board of D.boards){
    const ids=matching(board,want),ok=sources(board,ids)>=D.min,list=ok?rank(board,ids):null
    drawBoard(board,ids,list)
    if(list)used.push({board,ids,list})
  }
  const best=choose(used.map(u=>u.list))
  picksBox.replaceChildren(...best.map(m=>{
    const model=D.models[m]
    return el('article','pick',el('h3','',model.name),el('p','facts',...facts(model,tagOf(m))),
      el('ul','',...used.map(u=>el('li','',el('b','',fewer(u.list.find(r=>r.m===m).score)),' on '+u.board.name))),links(model))
  }))
  document.getElementById('absent').textContent=absent(used)
  const names=used.map(u=>u.board.name),n=total(want)
  if(best.length){
    answer.textContent=best.length===1?'Start with this one':'Start with these'
    why.textContent=(used.length>1?(best.length===1?'It ranks':'They rank')+' near the top on both benchmarks, across '+(n===total({})?'all ':'')+plural(n,'test')+'. '
      :(best.length===1?'It did':'They did')+' best on '+plural(used[0].ids.length,'similar test')+' in '+names[0]+'. The other benchmark has too few tests like yours. ')
      +'Less error means less than repeating the last season, a simple baseline.'
  }else if(used.length){
    answer.textContent='No single favourite'
    why.textContent='No model ranks near the top on both benchmarks for this kind of data. Compare the two lists below.'
  }else{
    answer.textContent='Too few similar tests'
    why.textContent='We need at least '+D.min+' similar datasets in one benchmark to rank models. Try a wider choice:'
    for(const [key,value] of Object.entries(want)){
      if(!value)continue
      const wider={...want,[key]:''},input=[...picker.elements[key]].find(x=>x.value===value)
      const b=el('button','','Any instead of “'+input.nextElementSibling.firstChild.textContent.trim()+'” · '+plural(total(wider),'test'))
      b.type='button'
      b.onclick=()=>{pick(key,'');changed()}
      picksBox.append(b)
    }
  }
}
function changed(){
  const q=new URLSearchParams(Object.entries(chosen()).filter(x=>x[1]))
  if(!picker.elements.open.checked)q.set('open','no')
  history.replaceState(null,'',String(q)?'#'+q:location.pathname+location.search)
  draw()
}
function restore(){
  const q=new URLSearchParams(location.hash.slice(1))
  for(const key of Object.keys(COLUMN))pick(key,q.get(key)||'')
  picker.elements.open.checked=q.get('open')!=='no'
  draw()
}
picker.addEventListener('change',changed)
picker.addEventListener('submit',ev=>ev.preventDefault())
picker.addEventListener('reset',()=>setTimeout(changed))

// ---- Test settings & protocol anchors
const entries=[...document.querySelectorAll('.protocol')]
const settings=document.getElementById('fev-gift')
const rows=[...settings.querySelectorAll('.protocol')]
const find=document.getElementById('find')
const found=document.getElementById('found')
const notice=document.getElementById('notice')
const index=new Map(rows.map(row=>[row,plain(row.dataset.find)]))

function filter(){
  const words=plain(find.value).split(' ').filter(Boolean)
  const has=(text,w)=>w.length>2?text.includes(w):(' '+text).includes(' '+w)
  for(const row of rows)row.hidden=!words.every(w=>has(index.get(row),w))
  const hits=rows.filter(r=>!r.hidden)
  found.replaceChildren()
  if(!words.length)return
  if(hits.length){
    found.textContent=hits.length+(hits.length===1?' match':' matches')
    if(hits.length===1)hits[0].open=true
    return
  }
  found.append('No test settings for this one yet. ',
    link('resources.html#type=all&q='+encodeURIComponent(find.value.trim()),'Search the whole catalog →'))
}
function show(){
  const id=location.hash.slice(1)
  if(!id||id.includes('='))return restore()
  if(id===settings.id){settings.open=true;settings.scrollIntoView();return}
  const row=entries.find(r=>r.id===id)
  if(!row)return
  if(settings.contains(row)){
    settings.open=true
    if(row.hidden){find.value='';filter()}
  }else{
    const host=row.closest('.bench-card')
    if(host&&host.hidden){activeScope='';benchQuery.value='';filterBenchmarks()}
  }
  row.open=true
  row.scrollIntoView()
}
find.oninput=filter
find.form.onsubmit=ev=>{ev.preventDefault();filter()}
for(const row of entries)row.querySelector('summary').addEventListener('click',()=>{
  if(!row.open)history.replaceState(null,'','#'+row.id)
})
window.addEventListener('hashchange',show)
filterBenchmarks()
draw()
show()

let timer
function say(text){
  notice.textContent=text
  clearTimeout(timer)
  timer=setTimeout(()=>{notice.textContent=''},2400)
}
const escapeTex=x=>x.replace(/[&_#%$]/g,'\\$&')
async function copy(text){
  try{await navigator.clipboard.writeText(text);say('Copied')}
  catch{window.prompt('Copy this text',text)}
}
function settingsTable(mode){
  const data=rows.filter(r=>r.dataset.row&&!r.hidden).map(r=>JSON.parse(r.dataset.row).map(String))
  const head=['Dataset','Sampling','FEV-Bench steps','FEV-Bench windows','GIFT-Eval steps','GIFT-Eval windows']
  if(mode==='md')return [head,head.map(()=>'---'),...data].map(r=>'| '+r.join(' | ')+' |').join('\n')
  const line=r=>r.map(escapeTex).join(' & ')+' \\\\'
  return ['\\begin{tabular}{llrrrr}','\\hline',line(head),'\\hline',...data.map(line),'\\hline','\\end{tabular}'].join('\n')
}
document.addEventListener('click',event=>{
  if(event.target.dataset.table)return copy(settingsTable(event.target.dataset.table))
  const mode=event.target.dataset.copy
  if(!mode)return
  const page=event.target.closest('.protocol')
  const sources=[...new Set([...page.querySelectorAll('a[href^="https:"]')].map(a=>a.href))]
  const note=page.querySelector('.note').textContent
  const text=mode==='tex'?'\\paragraph{Protocol comparison} '+escapeTex(note)+'\n'+sources.map(u=>'\\url{'+u+'}').join('\n'):
    note+'\n\n'+sources.map((u,i)=>'- [Protocol source '+(i+1)+']('+u+')').join('\n')
  if(mode==='save')return saveFile(page.id+'.md',text)
  return copy(text)
})
