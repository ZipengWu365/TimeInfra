'use strict'
const $=id=>document.getElementById(id)
const all=(selector,el=document)=>Array.from(el.querySelectorAll(selector))
const {resources,tasks,applications}=window.TI
const catalog=new Map(resources.map(r=>[r.id,r]))
const models=new Map(resources.filter(r=>r.type==='model').map(r=>[r.id,r]))
const trainingPairs=[...models.values()].filter(r=>r.training_peer&&r.training_data==='Real and synthetic data')
  .sort((a,b)=>a.stored-b.stored)
const pairHref=r=>'#type=model&q=Chronos-3&compare='+r.id+','+r.training_peer
const isTrainingPair=rows=>rows.length===2&&rows[0].training_peer===rows[1].id
const labels={model:'Models',software:'Architectures & tools',benchmark:'Benchmarks',dataset:'Datasets & collections',all:'All groups'}
const paths={...tasks,...applications}
const hub=!!$('types')
const types=r=>r.type==='project'?'dataset':r.type
// Preserve decimal versions and join spelling variants such as Chronos3 and Chronos-3.
// Commit IDs and numbers in prose never establish a model generation.
const normal=s=>s.normalize('NFKC').toLowerCase()
  .replace(/([a-z]{2,})(?=\d)/g,'$1 ')
  .replace(/[-_/‐‑‒–—−·&\s]+/g,' ').trim()
const signals=Object.fromEntries(Object.entries(applications).flatMap(([app,info])=>
  Object.entries(info.signals||{}).map(([slug,s])=>[slug,{...s,app}])))
const benchmarkPaths=Object.fromEntries(Object.entries(applications).flatMap(([app,info])=>
  Object.entries(info.benchmark_paths||{}).map(([slug,b])=>[slug,{...b,app}])))
for(const [key,path] of Object.entries(benchmarkPaths))if(path.compare)signals[key]=path
const isHAR=term=>/^(?:har|human activity recognition)(?: (?:foundation )?models?)?$/.test(term)
function signalQuery(term){
  const phrase=term.replace(/ (?:foundation )?models?$/,'')
  return Object.keys(signals).find(key=>signals[key].aliases.some(name=>normal(name)===phrase))
}
const index=new Map(resources.map(r=>{
  const repos=[r.repo,...(r.alternatives||[]).map(a=>a.repo)].filter(Boolean)
  const names=[r.id,r.name,...r.aliases,...repos].map(normal)
  if(r.type==='model')names.push(normal(r.name+' '+r.reported))
  const tags=normal([r.metric,...(benchmarkPaths[r.benchmark_signal]?.aliases||[]),r.signal_input,r.sampling,r.output_head,r.model_role,
    ...(r.signals||[]).flatMap(key=>signals[key].aliases),r.family,r.org,r.pypi,r.format,r.license,r.license_name,r.group_key,r.official_split,r.atlas,
    ...r.tasks,...r.applications,...r.tasks.concat(r.applications).map(k=>paths[k].name)].join(' '))
  const full=normal([tags,...names,r.algorithms,r.summary].join(' '))
  return [r.id,{names,repos:repos.map(x=>x.toLowerCase()),tags,full}]
}))
function relevance(r,term,raw,signal){
  const {names,repos,tags,full}=index.get(r.id)
  if(!term)return 1
  if(isHAR(term)&&r.type==='model')return r.signals&&r.applications.includes('wearables')?5:0
  if(signal&&r.type==='model'){
    if((r.signals||[]).includes(signal))return 5
    return 0
  }
  if(/^[\w.-]+\/[\w.-]+$/.test(raw))return repos.includes(raw)?6:0
  if(raw===r.id)return 6
  if(names.includes(term))return 5
  const words=term.split(' ')
  if(names.some(n=>{
    const parts=n.split(' ')
    return words.every(w=>parts.includes(w))
  }))return 4
  if(/\d/.test(term)){
    // A package version requires its complete number, including the patch.
    if(r.pypi&&/^\d+(?:\.\d+)+$/.test(r.version)&&[r.name,r.pypi].some(n=>normal(n+' '+r.version)===term))return 5
    return 0
  }
  const has=(s,w)=>w==='har'?s.split(' ').includes(w):s.includes(w)
  if(words.every(w=>names.some(n=>has(n,w))))return 3
  if(words.every(w=>has(tags,w)))return 2
  return words.every(w=>has(full,w))?1:0
}
let locked=false
let selected=[],opened=false,type='model',direction='desc'
const sortLists=order=>{
  direction=order
  for(const btn of all('[data-sort]'))btn.setAttribute('aria-pressed',String(order===btn.dataset.sort))
  for(const list of all('.records')){
    const sorted=Array.from(list.children).sort((a,b)=>a.dataset.date.localeCompare(b.dataset.date)*(order==='desc'?-1:1))
    list.append(...sorted)
    for(const container of all('.variants',list)){
      const lead=catalog.get(container.closest('.resource').dataset.entry)
      const date=v=>v.dataset.pairDate||catalog.get(v.dataset.entry).release_date
      const sortedVersions=all('.variant',container).sort((a,b)=>{
        if(a.dataset.entry===lead.training_peer)return -1
        if(b.dataset.entry===lead.training_peer)return 1
        return date(a).localeCompare(date(b))*(order==='desc'?-1:1)
      })
      container.append(...sortedVersions)
    }
  }
}
for(const btn of all('[data-sort]'))btn.onclick=()=>{
  sortLists(btn.dataset.sort)
  markYears()
  if(hub)save()
}

// Label the first visible entry of each year and end the rail at the visible entries.
function markYears(){
  for(const list of all('.records')){
    let year=''
    const rows=[...list.children].filter(row=>!row.hidden)
    for(const row of rows){
      row.classList.toggle('first',row===rows[0])
      row.classList.toggle('last',row===rows.at(-1))
      const next=row.dataset.date.slice(0,4)
      row.classList.toggle('turn',next!==year)
      year=next
    }
  }
}
const dots=all('[data-dot]')

function viewPath() {
  const paths=all('.path')
  const hash=location.hash.slice(1)
  const match=hash.match(/^(wearables|energy|traffic|healthcare|finance)-([a-z-]+)-(datasets|benchmarks|models|tools|updates)$/)
  const guide=match&&$(match[1]+'-'+match[2])
  const target=guide?.dataset.signal?$(match[1]+'-'+match[3]):$(hash)
  const active=target?.closest('.path')||paths[0]
  for(const p of paths)p.hidden=p!==active
  for(const a of all('.path-side a')) {
    if(a.hash==='#'+active.id)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
  }
  const signal=guide?.dataset.signal||target?.dataset.signal||''
  const activeGuide=signal?$(active.id+'-'+signal):null
  const catName=activeGuide?.dataset.name||''
  if(active.querySelector('.signal-menu')){
    for(const section of ['datasets','benchmarks']){
      const track=$(active.id+'-'+section)
      if(!track)continue
      const heading=track.querySelector('h2')
      if(!heading.dataset.title)heading.dataset.title=heading.textContent
      heading.textContent=signal?catName+' · '+(section==='datasets'?'Datasets':'Benchmarks'):heading.dataset.title
      let visible=0
      for(const item of all('.records > .resource',track)){
        const cats=(item.dataset.categories||'').split(' ').filter(Boolean)
        item.hidden=Boolean(signal&&!cats.includes(signal))
        if(!item.hidden)visible++
      }
      const empty=track.querySelector('.empty-track')
      if(empty){
        if(signal&&visible===0){
          const custom=section==='datasets'?activeGuide?.dataset.datasetNote:activeGuide?.dataset.benchmarkNote
          if(custom)empty.textContent=custom
          else if(section==='datasets'){
            empty.replaceChildren('No standalone dataset is catalogued for '+catName+' yet — ',link('correction.html','suggest a dataset →'))
          }else{
            empty.replaceChildren('No standalone benchmark protocol is catalogued for '+catName+' yet — see the datasets and pretrained models below, or ',link('correction.html','suggest a benchmark →'))
          }
          empty.hidden=false
        }else empty.hidden=true
      }
    }
    const specWrap=active.querySelector('.signal-models')
    if(specWrap){
      let visibleModels=0
      for(const row of all('.resource',specWrap)){
        const cats=(row.dataset.categories||'').split(' ').filter(Boolean)
        row.hidden=Boolean(signal&&!cats.includes(signal))
        if(!row.hidden)visibleModels++
        const fold=row.querySelector('.variants')
        if(fold)fold.open=Boolean(signal&&!row.hidden&&fold.querySelectorAll('.variant').length<=2)
      }
      const sub=specWrap.querySelector('h3.subgroup')
      if(sub)sub.textContent=signal?'Pretrained weights for '+catName:sub.dataset.defaultTitle
      specWrap.hidden=Boolean(signal&&visibleModels===0)
    }
    for(const a of all('.path-controls>div:first-child a',active)){
      const section=a.hash.split('-').pop()
      a.href='#'+active.id+'-'+(signal?signal+'-':'')+section
    }
    for(const a of all('.signal-guide [data-jump-track]',active)){
      const slug=a.closest('.signal-guide').dataset.signal
      a.href='#'+active.id+'-'+slug+'-'+a.dataset.jumpTrack
    }
  }
  for(const item of all('[data-signal]',active))item.hidden=item.dataset.signal!==signal
  for(const button of all('[data-filter-signal]',active)){
    if(button.dataset.filterSignal===signal)button.setAttribute('aria-current','true')
    else button.removeAttribute('aria-current')
  }
  markYears()
  const title=active.querySelector('h1').textContent
  document.title=(catName?catName+' · ':'')+title+' · TimeInfra'
  if(target?.classList.contains('track')||target?.classList.contains('application-example'))target.scrollIntoView()
  else window.scrollTo(0,0)
  for(const a of all('.dropdown a'))if(a.hash==='#'+active.id)a.setAttribute('aria-current','page')
    else a.removeAttribute('aria-current')
}
function element(name,text){
  const el=document.createElement(name)
  if(text!==undefined)el.textContent=text
  return el
}
function link(href,text){
  const a=element('a',text)
  a.href=href
  return a
}
function compareTable(box){
  const data=selected.map(id=>models.get(id))
  const paired=isTrainingPair(data)
  const rows=[
   ['Family',r=>r.family],['Organisation',r=>r.org],['Date',r=>r.release_date+' · '+r.date_basis],
   ['Access',r=>r.access],['Size',r=>r.reported],['Context',r=>r.context_note],
   ['Output',r=>r.output_head],['Past inputs',r=>r.past_covariates],['Known future',r=>r.future_covariates],
   ['Licence',r=>link(r.license_source,r.license_name||r.license)],
   ['Model',r=>link(r.url,'Source ↗')],['Version',r=>{
      const rev=r.revision||r.github_revision
      return rev?link(r.url+'/tree/'+rev,rev.slice(0,9)+' ↗'):link(r.url,r.version||'Release ↗')
   }],
   ['Interface',r=>link(r.spec_source,'Documentation ↗')],['Affiliated',r=>r.affiliated?'Yes':'No'],
   ['Draft runner',r=>r.runner?link('recipes/open_runners/'+r.runner,r.runner_api):'No adapter'],
   ['Runner input',r=>r.runner_input||'—'],['Runner output',r=>r.runner_output||'—']
  ]
  const specialized=data.some(r=>r.signals)
  if(specialized){
    const only=data.every(r=>r.signals)
    rows[4][0]='Size or edition'
    rows[5][0]=only?'Window':'Window or context'
    if(only)rows.splice(7,2)
    rows.splice(5,0,['Use',r=>r.model_role||'General model'],
      ['Signal',r=>r.signals?.map(s=>signals[s].name).join(' / ')||'General time series'],
      ['Input',r=>r.signal_input||r.past_covariates],
      ['Sampling',r=>r.sampling||'—'])
    rows.splice(rows.findIndex(([k])=>k==='Licence'),0,['Before use',r=>r.summary])
    if(!data.some(r=>r.runner))rows.splice(rows.findIndex(([k])=>k==='Draft runner'))
    rows.push([data.some(r=>r.package_name)?'Model file or setting':'Model file',r=>r.checkpoint?link(r.checkpoint_url,r.checkpoint):'—'])
    const priority=['Input','Sampling','Window','Window or context','Output','Use','Before use','Signal']
    const rank=([name])=>priority.includes(name)?priority.indexOf(name):priority.length
    rows.sort((a,b)=>rank(a)-rank(b))
  }else if(data.some(r=>r.sampling))rows.splice(6,0,['Sampling',r=>r.sampling||'—'])
  if(data.some(r=>r.training_data)){
    rows.unshift(['Training data',r=>r.training_source?link(r.training_source,r.training_data+' ↗'):'—'])
  }
  if(paired){
    rows.splice(1,0,...[['FEV-Bench · SQL','fev_sql'],['GIFT-Eval · WQL','gift_wql'],['TIME · WQL','time_wql']]
      .map(([name,key])=>[name,r=>r.reported_skill[key].toFixed(1)+'%']))
    if(!data.some(r=>r.runner))rows.splice(rows.findIndex(([key])=>key==='Draft runner'))
  }
  const heading=element('div'), close=element('button','Close ×')
  heading.className='compare-head'
  close.className='text-btn'
  close.id='close'
  close.onclick=()=>{opened=false;save();renderSelection();$('compare').focus()}
  heading.append(element('h2',paired?'Chronos-3 vs. Chronos-3-Synth':'Model comparison'),close)
  const wrap=element('div'), table=element('table')
  wrap.className=specialized?'scroll-table portal signal-table':'scroll-table'
  wrap.setAttribute('aria-label','Comparison by version')
  wrap.setAttribute('role','region')
  wrap.tabIndex=0
  const top=table.createTHead().insertRow()
  top.append(element('th','Version'),...data.map(r=>element('th',r.name)))
  const body=table.createTBody()
  for(const [key,value] of rows){
    const tr=body.insertRow()
    tr.append(element('th',key))
    for(const r of data){
      const cell=tr.insertCell()
      cell.dataset.label=r.name
      cell.append(value(r))
    }
  }
  wrap.append(table)
  box.replaceChildren(heading)
  if(paired){
    const sizes=element('div')
    sizes.className='training-sizes'
    sizes.setAttribute('role','group')
    sizes.setAttribute('aria-label','Compare the same model size')
    for(const r of trainingPairs.filter(r=>r.family===data[0].family)){
      const a=link(pairHref(r),r.name.split(' ').at(-1)+' · '+r.reported)
      a.className='compare-training'
      if(selected.includes(r.id))a.setAttribute('aria-current','true')
      sizes.append(a)
    }
    const note=element('p')
    note.className='training-note'
    note.append(link(data[0].reported_skill.source,'Amazon’s reported scores ↗'),
      ' show how much each model reduces forecast error compared with repeating the last season. Higher is better. Compare scores within each row.')
    wrap.classList.add('portal','training-table')
    box.append(sizes,note)
  }
  box.append(wrap)
}
function renderSelection(){
  if(selected.length<2)opened=false
  if(hub){
    $('comparison').hidden=!opened
    if(opened)compareTable($('comparison'))
    else $('comparison').replaceChildren()
  }
  document.querySelector('.tray').hidden=!selected.length
  $('trayCount').textContent=selected.length+' of 3 · '+selected.map(id=>models.get(id).name).join(' / ')
  $('compare').disabled=selected.length<2
  for(const input of all('[data-model]')) {
    input.checked=selected.includes(input.dataset.model)
    input.disabled=!input.checked&&selected.length===3
  }
}
document.addEventListener('change',ev=>{
  const input=ev.target,id=input.dataset.model
  if(!models.has(id))return
  if(!input.checked)selected=selected.filter(k=>k!==id)
  else if(selected.length<3&&!selected.includes(id))selected.push(id)
  renderSelection()
  if(hub)save()
})
$('clear').onclick=()=>{selected=[];renderSelection();if(hub)save()}
$('compare').onclick=()=>{
  if(!hub){location.href='resources.html#type=model&compare='+selected.join(',');return}
  opened=true;save();renderSelection()
  $('comparison').focus({preventScroll:true})
  $('comparison').scrollIntoView()
}

function choices(id,options,initial=''){
  const field=$(id)
  field.replaceChildren(new Option('All',''),...options.map(([value,text])=>new Option(text,value)))
  field.value=options.some(([value])=>initial===value)?initial:''
  field.parentElement.hidden=id!=='topic'&&type!=='model'
}
function selectType(next,p=new URLSearchParams()){
  type=Object.hasOwn(labels,next)?next:'model'
  const topics=Object.entries(paths).map(([id,r])=>[id,r.name])
  if(type==='model'||type==='all')for(const [key,s] of Object.entries(signals))topics.push([key,s.name])
  if(['benchmark','dataset','all'].includes(type))for(const [key,s] of Object.entries(benchmarkPaths))if(!topics.some(([id])=>key===id))topics.push([key,s.name])
  choices('topic',topics,p.get('topic'))
  for(const [id,k] of [['licence','license'],['access','access']]){
    const values=Array.from(new Set([...models.values()].map(r=>r[k])))
    choices(id,values.map(v=>[v,k==='license'?[...models.values()].find(r=>r.license===v)?.license_name||v:v]),p.get(id))
  }
}
function save(){
  const params=new URLSearchParams({type})
  if($('query').value.trim())params.set('q',$('query').value.trim())
  for(const id of ['access','licence','topic'])if($(id).value)params.set(id,$(id).value)
  if(direction==='asc')params.set('order','asc')
  if(selected.length){params.set('compare',selected.join(','));params.set('open',opened?'1':'0')}
  history.replaceState(null,'','#'+params.toString().replaceAll('%2C',','))
}
function render(){
  const raw=$('query').value.trim().toLowerCase(),term=normal(raw)
  const [topic,licence,access]=['topic','licence','access'].map(id=>$(id).value)
  const querySignal=signalQuery(term)
  // A named specialist edition wins over mentions in another edition's advice.
  const edition=term&&[...models.values()].find(r=>
    (r.benchmark_id&&r.id===raw)||((r.signals||r.training_peer)&&normal(r.name)===term&&normal(r.family)!==term))
  const score=new Map(resources.map(r=>[r.id,edition&&r.type==='model'&&edition!==r?0:relevance(r,term,raw,querySignal)]))
  const matches=resources.filter(r=>score.get(r.id)&&(!topic||r.tasks.includes(topic)||r.applications.includes(topic)||r.signals?.includes(topic)||r.benchmark_signal===topic))
  const found=new Set(matches.filter(r=>(!licence||(r.license||'').split(' OR ').includes(licence)||r.license===licence)&&(!access||r.access===access)).map(r=>r.id))
  const intro=$('model-intro').querySelector('a')
  const picked=querySignal||(Object.hasOwn(signals,topic)?topic:null)
  const namedTrack=term&&matches.find(r=>r.benchmark_signal&&(
    score.get(r.id)>=4||benchmarkPaths[r.benchmark_signal].aliases.map(normal).includes(term)))
  const track=Object.hasOwn(benchmarkPaths,topic)?topic:namedTrack?.benchmark_signal
  const route=signals[picked]
  intro.textContent=route?.featured?'Compare hand pose models →':route?'Compare '+route.name+' models →':intro.dataset.defaultText
  intro.setAttribute('href',route?'#type=model&topic='+picked+'&compare='+route.compare.join(','):intro.dataset.defaultLink)
  const comparable=term&&!route&&['model','all'].includes(type)
    ?trainingPairs.filter(r=>found.has(r.id)||found.has(r.training_peer)):[]
  if(comparable.length&&matches.every(r=>r.type!=='model'||r.training_peer)){
    const r=comparable.find(r=>r.main)||comparable[0]
    intro.textContent='Compare Chronos-3 and Synth · '+r.reported+' →'
    intro.setAttribute('href',pairHref(r))
  }
  intro.hidden=Boolean((route?.featured&&!['model','all'].includes(type))||!route&&(track||topic==='healthcare'||topic==='wearables'||isHAR(term)||
    (term&&matches.some(r=>r.signals||r.walkthrough)&&!matches.some(r=>r.type==='model'&&!r.signals&&!r.walkthrough))))
  $('model-searches').hidden=Boolean(term||topic||licence||access||!['model','all'].includes(type))
  for(const btn of $('types').children){
    const t=btn.dataset.type
    btn.setAttribute('aria-pressed',String(t===type))
    const items=matches.filter(r=>t==='all'||types(r)===t)
    btn.querySelector('span').textContent=t==='model'?new Set(items.map(r=>r.family)).size:items.length
  }
  const quick=$('shortcuts')
  quick.replaceChildren()
  if(term)for(const [slug,info] of Object.entries(paths)){
    if(normal(info.name).includes(term))quick.append(link((tasks[slug]?'tasks':'applications')+'.html#'+slug,info.name+' →'))
  }
  if(picked&&!benchmarkPaths[picked]){
    const s=signals[picked]
    quick.append(link('applications.html#'+s.app+'-'+picked,'Choose a model for '+s.name+' →'))
  }
  if(track){
    const b=benchmarkPaths[track]
    quick.append(link('applications.html#'+b.app+'-'+track,'Explore '+b.name+' benchmarks →'))
    if(type!=='model'&&b.compare)quick.append(link('#type=model&topic='+track,'See trained models →'))
  }
  if(isHAR(term))quick.append(link('applications.html#wearables','Choose an activity model →'))
  if(term==='jena weather')quick.append(link('atlas.html#jena_weather-H-short','Compare Jena weather forecasts →'))
  const typo=/^cronos (2|3)(?: (tiny|mini|small|base|large|synth))?$/.exec(term)
  if(typo&&matches.length===0){
    const suggestion='Chronos-'+typo[1]+(typo[2]?' '+typo[2][0].toUpperCase()+typo[2].slice(1):'')
    quick.append(link('#type=model&q='+encodeURIComponent(suggestion),'Did you mean '+suggestion+'?'))
  }
  quick.hidden=!quick.childElementCount
  let count=0,versions=0,families=0
  const shown=new Set()
  for(const section of all('.hub-group')){
    let n=0
    for(const row of all('.resource',section)){
      const variants=all('.variant',row)
      const hits=variants.filter(v=>found.has(v.dataset.entry))
      const main=found.has(row.dataset.entry)
      row.dataset.rank=String(Math.max(main?score.get(row.dataset.entry):0,...hits.map(v=>score.get(v.dataset.entry))))
      row.hidden=!main&&!hits.length
      if(row.hidden)continue
      if(variants.length){
        const fold=row.querySelector('.variants')
        fold.open=!main||hits.some(v=>selected.includes(v.dataset.entry))||Boolean(term&&hits.length<variants.length)
        for(const item of variants)item.hidden=!found.has(item.dataset.entry)
        fold.hidden=hits.length===0
        for(const child of row.children[1].children)if(child!==fold)child.hidden=!main
        row.querySelector('.when').hidden=!main
        row.classList.toggle('variant-only',!main)
        fold.querySelector('summary').firstChild.nodeValue=(main&&hits.length===variants.length?'All ':'Matching ')+(hits.length+Number(main))+' version'+(hits.length+Number(main)>1?'s ':' ')
        for(const pill of all('.variants summary .pill',row))pill.hidden=!found.has(pill.dataset.version)
      }
      n++
      versions+=section.dataset.kind==='model'?hits.length+Number(main):0
    }
    section.hidden=n===0||!(type==='all'||type===section.dataset.kind)
    if(!section.hidden){
      count+=n
      if(section.dataset.kind==='model')families=n
      const list=section.querySelector('.records')
      const sorted=[...list.children].sort((a,b)=>b.dataset.rank-a.dataset.rank||
        a.dataset.date.localeCompare(b.dataset.date)*(direction==='desc'?-1:1))
      list.append(...sorted)
      for(const row of sorted)if(!row.hidden)shown.add(catalog.get(row.dataset.entry).family)
      section.dataset.rank=sorted[0]?.dataset.rank||0
    }else section.dataset.rank=0
  }
  markYears()
  for(const dot of dots)dot.classList.toggle('off',!found.has(dot.dataset.dot))
  const groups=all('.hub-group')
  const order=['model','software','benchmark','dataset']
  groups.sort((a,b)=>b.dataset.rank-a.dataset.rank||order.indexOf(a.dataset.kind)-order.indexOf(b.dataset.kind))
  $('results').append(...groups)
  const filtered=topic||licence||access
  $('missing-model').hidden=Boolean(track||count||!term||typo||filtered||!['model','all'].includes(type))
  const related=$('related')
  related.replaceChildren()
  if(term&&families)for(const [family,id] of [['Chronos','chronos-forecasting'],['TimesFM','timesfm']]){
    if(term.includes(normal(family))&&shown.has(family)&&!(type==='all'&&found.has(id))){
      const pkg=catalog.get(id)
      related.append('Related software · ',link(pkg.url,pkg.pypi+' '+pkg.version+' ↗'))
    }
  }
  related.hidden=!related.childElementCount
  $('status').textContent=count&&families===count?
    count+(count===1?' family · ':' families · ')+versions+(versions===1?' version':' versions')+' · Compare up to three':
    count?count+(count===1?' matching entry':' matching entries'):
    !$('missing-model').hidden?'No matching entry in the catalog.':'No matches. Try another group or reset the filters.'
  $('reset').hidden=!(topic||licence||access||term||!count)
  renderSelection()
}
function readState(){
  if(!hub){viewPath();renderSelection();return}
  if((location.hash==='#main'||location.hash==='#top')&&$('topic').options.length)return
  const p=new URLSearchParams(location.hash?location.hash.slice(1):location.search)
  $('query').value=(p.get('q')||'').slice(0,120)
  selected=[...new Set((p.get('compare')||'').split(',').filter(k=>models.has(k)))].slice(0,3)
  opened=selected.length>=2&&p.get('open')!=='0'
  locked=p.has('type')
  selectType(p.get('type')||($('query').value?'all':'model'),p)
  sortLists(p.get('order')==='asc'?'asc':'desc')
  render()
}
if(hub){
  for(const [k,name] of Object.entries(labels)){
    const btn=element('button',name)
    btn.dataset.type=k
    btn.append(element('span'))
    btn.onclick=()=>{locked=true;selectType(k);save();render()}
    $('types').append(btn)
  }
  $('query').oninput=()=>{
    if(!locked&&$('query').value&&type!=='all')selectType('all')
    $('missing-model').open=false
    render();save()
  }
  document.querySelector('.finder').onsubmit=e=>{e.preventDefault();render();save()}
  for(const key of ['topic','licence','access'])$(key).onchange=()=>{locked=true;render();save()}
  const form=$('suggest-model'),field=form.querySelector('input')
  field.oninput=()=>field.setCustomValidity('')
  form.onsubmit=e=>{
    e.preventDefault()
    const url=new URL(field.value)
    if(url.protocol!=='https:'||url.username||url.password||/\/resolve\/|\.(pt|bin|safetensors|ckpt)$/i.test(url.pathname)){
      field.setCustomValidity('Use a public HTTPS project page without credentials or weight files.')
      field.reportValidity()
      return
    }
    saveFile('model-suggestion.json',JSON.stringify({name:$('query').value.trim(),official_page:url.href},null,2))
  }
  $('reset').onclick=()=>{locked=false;$('query').value='';selectType('all');render();save();$('query').focus()}
  const intro=$('model-intro').querySelector('a')
  intro.dataset.defaultText=intro.textContent
  intro.dataset.defaultLink=intro.getAttribute('href')
  document.addEventListener('click',e=>{
    const action=e.target.closest('#model-intro a,a.compare-training')
    if(!action||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button!==0)return
    e.preventDefault()
    history.pushState(null,'',action.hash)
    readState()
    $('comparison').focus({preventScroll:true})
    $('comparison').scrollIntoView()
  })
}
window.addEventListener('hashchange',readState)
window.addEventListener('load',()=>{
  if(!hub)requestAnimationFrame(()=>{
    if($(location.hash.slice(1))?.matches('.path,.signal-guide'))window.scrollTo(0,0)
  })
  if(hub&&opened&&(selected.some(id=>models.get(id).signals)||isTrainingPair(selected.map(id=>models.get(id)))))$('comparison').scrollIntoView()
})
readState()
