'use strict'
const form=document.querySelector('.editor')
const resources=window.TI.resources, pick=form.elements.resource, field=form.elements.field
const output=document.getElementById('patch')
for(const [i,r] of resources.entries())pick.add(new Option(r.name,i))
function current(){return resources[Number(pick.value)]}
function choose(){
  const index=resources.findIndex(r=>r.id===location.hash.slice(1))
  pick.value=String(Math.max(0,index))
  field.replaceChildren()
  for(const key of ['summary','context_note','frequency','timezone','group_key','official_split','license','output_head','past_covariates','future_covariates','context','version','url','stronghold']){
    if(Object.hasOwn(current(),key))field.add(new Option(key,key))
  }
  sync()
}
function sync(){
  const r=current()
  document.getElementById('previous').textContent=String(r[field.value]??'No previous value')
  form.elements.proposed.value=''
  form.elements.evidence.value=''
  output.textContent=''
}
pick.onchange=()=>{location.hash=resources[Number(pick.value)].id}
field.onchange=sync
window.addEventListener('hashchange',choose)
choose()
form.oninput=()=>{output.textContent=''}
form.onsubmit=ev=>{
  ev.preventDefault()
  const row=current(), path='/resources/'+pick.value+'/', key=field.value
  let value=form.elements.proposed.value.trim()
  const evidence=form.elements.evidence.value.trim()
  try{
    for(const raw of key==='url'?[value,evidence]:[evidence]){
      const u=new URL(raw)
      if(u.protocol!=='https:'||u.username||u.password||/\/resolve\/|\.(bin|pt|safetensors|ckpt)$/i.test(u.pathname))throw Error()
    }
    if(key==='context'){
      value=Number(value)
      if(!Number.isSafeInteger(value)||value<=0)throw Error()
    }
    if(!value||value===row[key])throw Error()
    const ops=[{op:'test',path:path+'resource_id',value:row.id},
               {op:'test',path:path+key,value:row[key]},
               {op:'replace',path:path+key,value,evidence,affiliation:form.elements.affiliation.value}]
    output.textContent=JSON.stringify(ops,null,2)
    saveFile(row.id+'.patch.json',output.textContent)
  }catch{output.textContent='Provide a changed value and a public HTTPS source. Use a positive integer for context.'}
}
