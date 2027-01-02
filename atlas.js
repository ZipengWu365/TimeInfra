'use strict'
const el=(tag,cls,...kids)=>{const n=document.createElement(tag);if(cls)n.className=cls;n.append(...kids);return n}
const link=(url,text)=>{const a=el('a','',text);a.href=url;return a}
const plain=s=>s.normalize('NFKC').toLowerCase().replace(/[-_/·&\s]+/g,' ').trim()

// ---- Top-level 3-mode workspace switching
const modeButtons=[...document.querySelectorAll('[data-view]')]
const modePanels={
  explore:document.getElementById('view-explore'),
  scores:document.getElementById('view-scores'),
  protocols:document.getElementById('view-protocols'),
}
let currentView='explore'
function setView(name,scrollTop=false){
  if(!Object.hasOwn(modePanels,name))name='explore'
  currentView=name
  for(const [k,panel] of Object.entries(modePanels))panel.hidden=k!==name
  for(const btn of modeButtons)btn.setAttribute('aria-selected',String(btn.dataset.view===name))
  if(scrollTop)window.scrollTo(0,0)
}
for(const btn of modeButtons)btn.onclick=()=>{
  setView(btn.dataset.view)
  const target=btn.dataset.view==='explore'?'explore':btn.dataset.view==='scores'?'forecasting-boards':'protocols'
  history.replaceState(null,'','#'+target)
}

// ---- Workspace 1: Task-first Benchmark Directory & Side-by-Side Comparison
const benchData=JSON.parse(document.getElementById('atlas-bench-data').textContent)
const benchCards=[...document.querySelectorAll('.bench-card')]
const scopeButtons=[...document.querySelectorAll('[data-scope]')]
const benchQuery=document.getElementById('bench-query')
const benchReset=document.getElementById('bench-reset')
const benchStatus=document.getElementById('bench-status')
const benchEmpty=document.getElementById('bench-empty')
const forecastCallout=document.getElementById('forecast-callout')
const benchTray=document.getElementById('bench-tray')
const benchTrayCount=document.getElementById('bench-tray-count')
const benchCompareBtn=document.getElementById('bench-compare')
const benchCompareBox=document.getElementById('bench-comparison')
const benchIndex=new Map(benchCards.map(card=>[card,plain(card.dataset.find||'')]))
let activeScope=''
let selectedBenches=[]
let compareOpen=false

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
  if(tag){
    setView('explore')
    setScope(tag.dataset.pickScope)
    document.getElementById('directory').scrollIntoView()
    return
  }
  const quick=ev.target.closest('[data-quick-compare]')
  if(quick){
    selectedBenches=quick.dataset.quickCompare.split(',').filter(id=>Object.hasOwn(benchData,id)).slice(0,4)
    compareOpen=selectedBenches.length>=2
    renderBenchSelection()
    benchCompareBox.focus({preventScroll:true})
    benchCompareBox.scrollIntoView()
  }
})
benchQuery.oninput=filterBenchmarks
document.getElementById('bench-search-form').onsubmit=ev=>{ev.preventDefault();filterBenchmarks()}
benchReset.onclick=()=>{activeScope='';benchQuery.value='';filterBenchmarks();benchQuery.focus()}

function renderBenchCompareTable(){
  const items=selectedBenches.map(id=>benchData[id])
  const head=el('div','compare-head',el('h2','','Benchmark comparison ('+items.length+')'))
  const close=el('button','text-btn','Close ×')
  close.type='button'
  close.onclick=()=>{compareOpen=false;renderBenchSelection()}
  head.append(close)

  const cellWithLink=(text,href,fallbackUrl)=>{
    const frag=document.createDocumentFragment()
    if(text){
      frag.append(text)
      if(href)frag.append(' ',link(href,'Source ↗'))
      return frag
    }
    frag.append('Not yet catalogued · ',link(fallbackUrl,'Check upstream ↗'))
    return frag
  }

  const rows=[
    ['Core tasks',r=>r.tasks.length?r.tasks.join(' · '):'Application-focused'],
    ['Real-world domains',r=>r.apps.length?r.apps.join(' · '):'Cross-domain / general'],
    ['Edition & year',r=>{
      const f=document.createDocumentFragment()
      f.append(r.release_date+' · ',link(r.date_source,r.date_basis+' ↗'))
      return f
    }],
    ['Format',r=>r.format+(r.affiliated?' · ★ Affiliated':'')],
    ['What it evaluates',r=>r.summary],
    ['Archived scores in Atlas',r=>{
      if(!r.board)return 'No archived per-test scores yet'
      const f=document.createDocumentFragment()
      f.append(r.board)
      if(['fev','time-benchmark'].includes(r.id)){
        const a=link('#forecasting-boards','Open leaderboard →')
        a.onclick=ev=>{ev.preventDefault();setView('scores',true);history.replaceState(null,'','#forecasting-boards')}
        f.append(' · ',a)
      }
      return f
    }],
    ['Metric',r=>cellWithLink(r.metric,r.metric_source,r.url)],
    ['Split & protocol',r=>cellWithLink(r.split,r.split_source,r.url)],
    ['Protocol notes',r=>{
      if(!r.protocol_rule&&!r.protocol_id)return '—'
      const f=document.createDocumentFragment()
      if(r.protocol_rule)f.append(r.protocol_rule)
      if(r.protocol_id){
        if(r.protocol_rule)f.append(' ')
        const a=link('#'+r.protocol_id,'Inspect protocol →')
        f.append(a)
      }
      return f
    }],
    ['Official source',r=>{
      const f=document.createDocumentFragment()
      f.append(link(r.url,'Official page ↗'))
      if(r.code&&r.code!==r.url)f.append(' · ',link(r.code,'GitHub ↗'))
      return f
    }],
  ]

  const wrap=el('div','scroll-table bench-compare-wrap')
  wrap.setAttribute('role','region')
  wrap.setAttribute('aria-label','Side-by-side benchmark comparison')
  wrap.tabIndex=0
  const table=document.createElement('table')
  const thead=table.createTHead().insertRow()
  thead.append(el('th','','Dimension'),...items.map(r=>el('th','',r.name)))
  const tbody=table.createTBody()
  for(const [label,fn] of rows){
    const tr=tbody.insertRow()
    tr.append(el('th','',label))
    for(const item of items){
      const td=tr.insertCell()
      td.dataset.label=item.name
      td.append(fn(item))
    }
  }
  wrap.append(table)
  benchCompareBox.replaceChildren(head,wrap)
}
function renderBenchSelection(){
  if(selectedBenches.length<2)compareOpen=false
  benchCompareBox.hidden=!compareOpen
  if(compareOpen)renderBenchCompareTable()
  else benchCompareBox.replaceChildren()
  benchTray.hidden=!selectedBenches.length
  benchTrayCount.textContent=selectedBenches.length+' of 4 · '+selectedBenches.map(id=>benchData[id].name).join(' / ')
  benchCompareBtn.disabled=selectedBenches.length<2
  for(const input of document.querySelectorAll('[data-bench]')){
    input.checked=selectedBenches.includes(input.dataset.bench)
    input.disabled=!input.checked&&selectedBenches.length===4
  }
}
document.addEventListener('change',ev=>{
  const input=ev.target,id=input.dataset?.bench
  if(!id||!Object.hasOwn(benchData,id))return
  if(!input.checked)selectedBenches=selectedBenches.filter(k=>k!==id)
  else if(selectedBenches.length<4&&!selectedBenches.includes(id))selectedBenches.push(id)
  renderBenchSelection()
})
document.getElementById('bench-clear').onclick=()=>{selectedBenches=[];compareOpen=false;renderBenchSelection()}
benchCompareBtn.onclick=()=>{
  if(selectedBenches.length<2)return
  compareOpen=true
  renderBenchSelection()
  benchCompareBox.focus({preventScroll:true})
  benchCompareBox.scrollIntoView()
}

// ---- Workspace 2: Forecasting Model Leaderboards & Cross-Benchmark Matrix
const D=window.ATLAS
const picker=document.getElementById('picker')
const COLUMN={data:2,every:3,ahead:4}
const answer=document.getElementById('answer')
const why=document.getElementById('why')
const picksBox=document.getElementById('picks')
const boardsBox=document.getElementById('boards')
const matrixBox=document.getElementById('score-matrix')
const matrixBody=document.getElementById('matrix-body')
const matrixBoth=document.getElementById('matrix-both')
const matrixBothWrap=document.getElementById('matrix-both-wrap')
const boardModeButtons=[...document.querySelectorAll('[data-board-mode]')]
let boardMode='boards'

const plural=(n,word)=>n+' '+word+(n===1?'':'s')
const saving=v=>100*(1-Math.exp(v/1000))
const relParts=v=>{
  const s=saving(v),n=Math.round(s),rel=Math.max(1,Math.round(100-s))
  return {delta:n>=0?'−'+n+'%':'+'+Math.abs(n)+'%',rel,worse:n<0,saving:s}
}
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

function trustTags(r,ids,near){
  const out=[]
  const swapped=(r.o||[]).filter(i=>ids.includes(i)).length
  const missing=(r.x||[]).filter(i=>ids.includes(i)).length
  if(swapped)out.push(el('small','trust-warn',plural(swapped,'overlap')))
  if(missing)out.push(el('small','trust-muted',missing+' missing'))
  if(near)out.push(el('small','near','Too close to call'))
  return out
}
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
  box.append(dots,el('p','','Beat Seasonal Naive on '+wins+' of '+plural(ids.length,'test')+'. '+
    (ids.length>1?'Weakest on '+board.tests[worst][0]+' ('+fewer(r.r[worst])+').':'')))
  const swapped=(r.o||[]).filter(i=>ids.includes(i)).length,missing=(r.x||[]).filter(i=>ids.includes(i)).length
  if(swapped){
    const p=el('p','','Trained on the data in '+plural(swapped,'test')+', so '+(swapped===1?'that score comes':'those scores come')+' from Chronos-Bolt. ')
    p.append(link('lab.html#contamination','See overlap details →'))
    box.append(p)
  }
  if(missing)box.append(el('p','','No result for '+plural(missing,'test')+'. Counted as equal to the baseline (100).'))
  if(!m.licence)box.append(el('p','','We haven’t checked the licence. Read it on the model’s page.'))
  box.append(links(m))
  return box
}
function row(board,ids,r,i,near){
  const m=D.models[r.m]
  const {delta,rel,worse}=relParts(r.score)
  const scoreCell=el('span','score-cell',el('strong','span'+(worse?' worse':''),delta),el('small','rel-sub',rel+' vs 100'))
  const summary=el('summary','',el('b','',String(i+1)),el('span','who',el('strong','',m.name),...facts(m,r.t),...trustTags(r,ids,near)),scoreCell)
  const d=el('details','',summary)
  d.dataset.model=r.m
  d.addEventListener('toggle',()=>{if(d.open&&!d.querySelector('.more'))d.append(detail(board,ids,r))})
  return el('li','',d)
}
function drawBoard(board,ids,list,near){
  const box=document.getElementById('board-'+board.id.toLowerCase()),n=sources(board,ids)
  const items=box.querySelector('.standing'),foot=box.querySelector('.board-foot'),basis=box.querySelector('.basis')
  items.replaceChildren();foot.replaceChildren()
  if(!ids.length){basis.textContent='No tests like this.';return}
  basis.textContent=plural(ids.length,'test')+' from '+plural(n,'dataset')+' · '+board.metric
  if(!list)basis.textContent+='. Too few to rank models fairly.'
  else{
    if(!near)basis.textContent+='. Few datasets, so treat the order as a hint.'
    const drawRows=(from,to)=>items.append(...list.slice(from,to).map((r,i)=>row(board,ids,r,from+i,near&&near.has(r.m))))
    drawRows(0,8)
    if(list.length>8){
      const allBtn=el('button','','Show all '+list.length)
      allBtn.type='button'
      allBtn.onclick=()=>{drawRows(8);allBtn.remove()}
      foot.append(allBtn)
    }
  }
  const tests=el('details','used',el('summary','',ids.length===1?'See the test':'See the '+ids.length+' tests'))
  tests.append(el('ul','',...ids.map(i=>el('li','',el('b','',board.tests[i][0]),' '+board.tests[i][6]+', '+plural(board.tests[i][5],'step')+' ahead'))))
  foot.append(tests)
}
function renderMatrix(boardStates){
  const [fevState,timeState]=boardStates
  document.getElementById('matrix-fev-meta').textContent=fevState.list?plural(fevState.ids.length,'test'):'Not enough tests'
  document.getElementById('matrix-time-meta').textContent=timeState.list?plural(timeState.ids.length,'test'):'Not enough tests'
  const byModel=new Map()
  for(const st of boardStates){
    if(!st.list)continue
    const maxSave=Math.max(1,...st.list.map(r=>saving(r.score)))
    st.list.forEach((r,idx)=>{
      const slot=byModel.get(r.m)||{m:r.m,fev:null,time:null,bestRank:999,sumRank:0,count:0}
      const entry={r,idx,ids:st.ids,near:st.near&&st.near.has(r.m),maxSave}
      if(st.board.id==='FEV')slot.fev=entry
      else slot.time=entry
      slot.bestRank=Math.min(slot.bestRank,idx)
      slot.sumRank+=idx
      slot.count++
      byModel.set(r.m,slot)
    })
  }
  let rows=[...byModel.values()]
  if(matrixBoth.checked)rows=rows.filter(x=>x.fev&&x.time)
  rows.sort((a,b)=>(b.count-a.count)||(a.sumRank/a.count-b.sumRank/b.count)||a.bestRank-b.bestRank)
  matrixBody.replaceChildren()
  if(!rows.length){
    const tr=matrixBody.insertRow()
    const td=tr.insertCell()
    td.colSpan=3
    td.className='matrix-empty'
    td.textContent=matrixBoth.checked?'No models were tested on both boards for this filter. Uncheck “Tested on both boards only” to view all ranked models.':'Not enough datasets in this filter to rank models.'
    return
  }
  const makeCell=(entry,boardName)=>{
    const td=document.createElement('td')
    td.dataset.label=boardName
    if(!entry){
      td.className='m-cell na'
      td.textContent='Not tested'
      return td
    }
    const {delta,rel,worse,saving:s}=relParts(entry.r.score)
    const levelIdx=worse?0:s<=0?1:Math.min(4,Math.max(1,Math.ceil(s/entry.maxSave*4)))
    td.className='m-cell '+(worse?'bad':'l'+levelIdx)
    const top=el('div','m-top',el('strong','',delta),el('span','',rel+' vs 100 · #'+String(entry.idx+1)))
    td.append(top)
    const flags=trustTags(entry.r,entry.ids,entry.near)
    if(entry.r.t)flags.unshift(el('small','',entry.r.t))
    if(flags.length){
      const meta=el('div','m-flags',...flags)
      td.append(meta)
    }
    return td
  }
  for(const item of rows){
    const m=D.models[item.m]
    const tr=matrixBody.insertRow()
    const th=document.createElement('th')
    th.scope='row'
    const nameEl=m.hub?link('resources.html#type=model&q='+encodeURIComponent(m.hub),m.name+' →'):
      m.url?link(m.url,m.name+' ↗'):el('span','',m.name)
    th.append(el('div','m-name',nameEl))
    const sub=facts(m,'')
    if(sub.length)th.append(el('div','m-facts',...sub))
    tr.append(th,makeCell(item.fev,'FEV-Bench · SQL'),makeCell(item.time,'TIME · Normalised CRPS'))
  }
}
function syncBoardMode(){
  boardsBox.hidden=boardMode!=='boards'
  matrixBox.hidden=boardMode!=='matrix'
  matrixBothWrap.hidden=boardMode!=='matrix'
  for(const b of boardModeButtons)b.setAttribute('aria-pressed',String(b.dataset.boardMode===boardMode))
}
for(const b of boardModeButtons)b.onclick=()=>{boardMode=b.dataset.boardMode;syncBoardMode()}
matrixBoth.onchange=()=>draw()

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
  const want=chosen(),used=[],boardStates=[]
  counts(want)
  for(const board of D.boards){
    const ids=matching(board,want),ok=sources(board,ids)>=D.min,list=ok?rank(board,ids):null
    const near=list?level(board,ids,list):null
    drawBoard(board,ids,list,near)
    boardStates.push({board,ids,list,near})
    if(list)used.push({board,ids,list})
  }
  renderMatrix(boardStates)
  const best=choose(used.map(u=>u.list))
  picksBox.replaceChildren(...best.map(m=>{
    const model=D.models[m]
    const barBlocks=used.map(u=>{
      const r=u.list.find(x=>x.m===m)
      const {delta,rel,worse}=relParts(r.score)
      const w=Math.min(100,Math.max(4,rel))
      const swapped=(r.o||[]).filter(i=>u.ids.includes(i)).length
      const head=el('div','pick-board-head',el('span','',u.board.name),el('strong',worse?'worse':'',delta))
      if(swapped)head.append(el('small','trust-warn',plural(swapped,'overlap')))
      const baseFill=el('em','');baseFill.style.width='100%'
      const modFill=el('em','model'+(worse?' worse':''));modFill.style.width=w+'%'
      const relBars=el('div','rel-bars',
        el('div','rel-row',el('span','','Baseline'),el('i','',baseFill),el('b','','100')),
        el('div','rel-row',el('span','','Model'),el('i','',modFill),el('b','',String(rel)))
      )
      relBars.setAttribute('aria-label','Seasonal Naive 100, '+model.name+' '+rel)
      return el('div','pick-board',head,relBars,el('small','pick-scope',plural(u.ids.length,'test')+' · '+u.board.metric))
    })
    return el('article','pick',el('h3','',model.name),el('p','facts',...facts(model,tagOf(m))),el('div','pick-boards',...barBlocks),links(model))
  }))
  document.getElementById('absent').textContent=absent(used)
  const names=used.map(u=>u.board.name),n=total(want)
  if(best.length){
    answer.textContent=best.length===1?'Start with this one':'Start with these'
    why.textContent=(used.length>1?(best.length===1?'It ranks':'They rank')+' near the top on both benchmarks, across '+(n===total({})?'all ':'')+plural(n,'test')+'. '
      :(best.length===1?'It did':'They did')+' best on '+plural(used[0].ids.length,'similar test')+' in '+names[0]+'. The other benchmark has too few tests like yours. ')
      +'Relative error compares each model against Seasonal Naive (100).'
  }else if(used.length){
    answer.textContent='No single favourite'
    why.textContent='No model ranks near the top on both benchmarks for this kind of data. Switch to the Cross-benchmark matrix or compare the two lists below.'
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
  history.replaceState(null,'',String(q)?'#'+q:'#forecasting-boards')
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

// ---- Workspace 3: Protocols & FEV-Bench vs GIFT-Eval lookup
const entries=[...document.querySelectorAll('.protocol')]
const settings=document.getElementById('fev-gift')
const rows=[...settings.querySelectorAll('.protocol')]
const find=document.getElementById('find')
const found=document.getElementById('found')
const notice=document.getElementById('notice')
const index=new Map(rows.map(row=>[row,plain(row.dataset.find)]))
const ruleFind=document.getElementById('rule-find')
const ruleRows=[...document.querySelectorAll('#other-tasks .protocol.rule')]
const ruleIndex=new Map(ruleRows.map(r=>[r,plain(r.dataset.find||'')]))

function filterPairs(){
  const words=plain(find.value).split(' ').filter(Boolean)
  const has=(text,w)=>w.length>2?text.includes(w):(' '+text).includes(' '+w)
  for(const row of rows)row.hidden=!words.every(w=>has(index.get(row),w))
  const hits=rows.filter(row=>!row.hidden)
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
function filterRules(){
  const words=plain(ruleFind.value).split(' ').filter(Boolean)
  for(const r of ruleRows)r.hidden=!words.every(w=>ruleIndex.get(r).includes(w))
  for(const g of document.querySelectorAll('#other-tasks .group')){
    g.hidden=![...g.querySelectorAll('.protocol.rule')].some(r=>!r.hidden)
  }
}
if(ruleFind){
  ruleFind.oninput=filterRules
  document.getElementById('rule-search-form').onsubmit=ev=>{ev.preventDefault();filterRules()}
}
function show(){
  const id=location.hash.slice(1)
  if(!id||id==='explore'||id==='directory'){setView('explore');return}
  if(id.includes('=')){setView('scores');restore();return}
  if(id==='scores'||id==='forecasting-boards'||id==='board-fev'||id==='board-time'){
    setView('scores')
    if(id==='board-fev'||id==='board-time')document.getElementById(id)?.scrollIntoView()
    return
  }
  if(id==='protocols'||id==='other-tasks'||id===settings.id){
    setView('protocols')
    if(id===settings.id){settings.open=true;settings.scrollIntoView()}
    else if(id==='other-tasks')document.getElementById('other-tasks')?.scrollIntoView()
    return
  }
  const row=entries.find(r=>r.id===id)
  if(!row)return
  setView('protocols')
  if(settings.contains(row)){
    settings.open=true
    if(row.hidden){find.value='';filterPairs()}
  }else if(row.hidden&&ruleFind){
    ruleFind.value='';filterRules()
  }
  row.open=true
  row.scrollIntoView()
}
find.oninput=filterPairs
find.form.onsubmit=ev=>{ev.preventDefault();filterPairs()}
for(const row of entries)row.querySelector('summary').addEventListener('click',()=>{
  if(!row.open)history.replaceState(null,'','#'+row.id)
})
window.addEventListener('hashchange',show)
filterBenchmarks()
renderBenchSelection()
syncBoardMode()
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
