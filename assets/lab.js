'use strict'
// Small uncompressed, UTF-8 ZIP. No third-party dependencies or network requests.
function archive(files){
  const parts=[], central=[], encoder=new TextEncoder()
  let position=0
  const little=(...values)=>new Uint8Array(values.flatMap(([number,size])=>
    Array.from({length:size},(_,i)=>(number>>>(8*i))&255)))
  for(const [filename,text] of Object.entries(files)){
    const data=encoder.encode(text), name=encoder.encode(filename)
    let crc=-1
    for(const byte of data){
      crc^=byte
      for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)
    }
    const fields=little([20,2],[2048,2],[0,2],[0,2],[33,2],[~crc,4],[data.length,4],[data.length,4],[name.length,2],[0,2])
    parts.push(little([0x04034b50,4]),fields,name,data)
    central.push(little([0x02014b50,4],[20,2]),fields,little([0,2],[0,2],[0,2],[0,4],[position,4]),name)
    position+=30+name.length+data.length
  }
  const count=Object.keys(files).length
  const end=little([0x06054b50,4],[0,4],[count,2],[count,2],[central.reduce((s,a)=>s+a.length,0),4],[position,4],[0,2])
  return new Blob([...parts,...central,end],{type:'application/zip'})
}
const form=document.getElementById('design'), el=id=>document.getElementById(id)
form.onsubmit=event=>event.preventDefault()
const {presets,fields,recipes,contents}=window.LAB
const displayState=s=>({conflict:'Revise',unspecified:'Needs information',aligned:'Consistent'})[s]
const safe=(o,k)=>Object.hasOwn(o,k)
function readDesign(){
  return Object.fromEntries([...new FormData(form)].filter(([k,v])=>v!==''))
}
function renderDesign(){
  for(const k of ['weather','components','runners','overlap','origin_t','available_at']){
    const active=['components','runners'].includes(k)?form.elements.goal.value==='bike':k==='overlap'?['patient','har'].includes(form.elements.goal.value):['bike','energy','intra','stream'].includes(form.elements.goal.value)
    form.elements[k].parentElement.hidden=!active
    form.elements[k].disabled=!active
  }
  const x=readDesign(), findings=evaluateDesign(x), box=el('findings')
  const open=findings.filter(r=>r.state!=='aligned')
  const bad=open.filter(r=>r.state==='conflict').length
  el('diagnosis').textContent=bad+(bad===1?' conflict':' conflicts')+' · '+(open.length-bad)+' to verify'
  box.replaceChildren()
  for(const {state,id,repair} of [...open,...findings.filter(r=>r.state==='aligned')]){
    const item=document.createElement('details')
    item.open=state!=='aligned'
    item.className=state
    const head=document.createElement('summary'), p=document.createElement('p')
    head.textContent=id+' · '+displayState(state)
    p.textContent=repair
    item.append(head,p);box.append(item)
  }
  const recipe=recipes.find(r=>r.id===x.goal)
  el('baseline').textContent=recipe?.baseline||'Design checklist only'
  el('bundle').textContent=recipe?'Export blueprint & baseline ↓':'Export design review ↓'
  el('focus-recipe').hidden=!recipe
  if(recipe)el('focus-recipe').href='#guide-'+recipe.id

}
function populate(x){
  for(const k of Object.keys(fields))form.elements[k].value=x[k]||(k==='runners'?'reference':'unspecified')
  for(const k of ['origin_t','available_at'])form.elements[k].value=x[k]||''
  renderDesign()
}
function preset(){
  const k=location.hash.slice(1)
  if(safe(presets,k)||!k)populate(presets[k||'har'])
}
form.addEventListener('input',ev=>{
  el('message').textContent=''
  if(ev.target.name==='goal'){
    history.replaceState(null,'','#'+ev.target.value)
    preset()
  }else renderDesign()
})
window.addEventListener('hashchange',preset)
document.querySelectorAll('[data-preset]').forEach(a=>a.onclick=ev=>{
  ev.preventDefault()
  history.pushState(null,'','#'+a.dataset.preset)
  preset()
  window.scrollTo(0,0)
})
populate(presets.har)
preset()
el('import').onchange=async ev=>{
  const f=ev.target.files[0]
  if(!f)return
  el('message').textContent='Reading design…'
  el('bundle').disabled=true
  ev.target.disabled=true
  try{
    if(f.size>32768)throw Error()
    const obj=JSON.parse(await f.text()), x=obj.design||obj
    // Older exports used the previous missing-value label.
    for(const k of Object.keys(x))if(x[k]==='unknown')x[k]='unspecified'
    for(const [key,value] of Object.entries(x)){
      if(typeof value!=='string')throw Error()
      if(['origin_t','available_at'].includes(key)){
        if(!/^[0-9T:+.Z-]{10,35}$/.test(value)||!Number.isFinite(Date.parse(value)))throw Error()
      }else if(!safe(fields,key)||!safe(fields[key].options,value))throw Error()
    }
    if(!safe(presets,x.goal))throw Error()
    history.replaceState(null,'','#'+x.goal)
    populate(x)
    el('message').textContent='Imported locally. Checks recalculated.'
  }catch{el('message').textContent='Use a blueprint JSON with a known goal and supported fields, up to 32 KB.'}
  el('bundle').disabled=false
  ev.target.disabled=false
  ev.target.value=''
}
el('bundle').onclick=()=>{
  const design=readDesign(), checks=evaluateDesign(design), recipe=recipes.find(r=>r.id===design.goal)
  const record={schema:'timeinfra/blueprint/1',design,checks,coverage:design.coverage,sensitivity:sensitivity(),baseline:recipe||null}
  const selected=Object.entries(design).map(([key,value])=>'- '+(fields[key]?.name||key)+' — '+(fields[key]?.options[value]||value))
  const lines=['# TimeInfra · Experiment blueprint','Declared design only. No raw data audit. Resolve conflicts and missing evidence before reporting results.','## Design',...selected,'## Checklist',
    ...checks.map(r=>'- [ ] '+r.id+' · '+displayState(r.state)+' — '+r.repair),
    '## Missing-result sensitivity','Synthetic illustration only. Observed 3/4. Common task A 50%, B 40%. One baseline substitution A 29.29%, B 40%.']
  const files={'experiment_blueprint.json':JSON.stringify(record,null,2)}
  for(const name of ['check_rules.html','rules_engine.js'])files[name]=contents[name]
  lines.push('## Replay the rule tests','Extract the ZIP and open check_rules.html beside rules_engine.js in a browser. Expect 27 / 27 checks, covering a conflict, an aligned case and a missing detail for each rule. Each line shows the input and the expected and observed states. No network is required.')
  if(recipe){
    lines.push('## Fixed reference baseline',recipe.baseline,recipe.steps,'The bundled reference is fixed. It does not execute unsafe or custom choices from the declaration.',
      'Use Python 3.11 in a fresh virtual environment. Run pip install -r requirements.txt.')
    if(recipe.url)lines.push('Save the official archive as '+recipe.id+'.zip from '+recipe.url)
    lines.push('Run python '+recipe.script+(recipe.url?' '+recipe.id+'.zip':''),'Expected smoke output',JSON.stringify(recipe.output),'Counterexample',recipe.negative)
    for(const name of [recipe.script,'requirements.txt'])files[name]=contents[name]
    if(recipe.id==='bike' && design.runners!=='reference'){
      lines.push('Optional open model runners are drafts. Use a separate official environment and a verified local snapshot. Supply a finite channels × time .npy history at each origin and match the horizon. No weights are included.')
      lines.push('Each history-YYYY-MM-DD.npy is the 168-hour input at that midnight. Use 24 forecast steps and save forecast.npz under a unique origin and model name after each call. Compare against bike_steps.csv only on identical origins and steps. Abort on missing predictions or incompatible context lengths.')
      for(const name of Object.keys(contents)){
        if(!name.startsWith('open_runners/'))continue
        if(design.runners!=='all' && name!=='open_runners/'+design.runners+'.py')continue
        files[name]=contents[name]
        lines.push('Draft example for the first origin',contents[name].split('\n')[1].replace('python ','python open_runners/').replace('history.npy','history-2012-12-08.npy'))
      }
    }
  }
  files['blueprint.md']=lines.join('\n\n')+'\n'
  saveFile('timeinfra-'+design.goal+'.zip',archive(files))
}

