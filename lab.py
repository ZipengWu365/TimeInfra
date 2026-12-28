"""Static recipes and offline design form."""
from html import escape as e


def pages(by, config, read, shell, js, link):
    contents={'requirements.txt':read('recipes/requirements.txt')}
    checks = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{font:16px/1.5 system-ui;margin:4%;color:#171f3c}pre{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.7}</style>
<title>TimeInfra · Rule replay</title><h1>Offline rule replay</h1>
<p id="result">Enable local JavaScript to replay these checks.</p><pre id="log"></pre>
<script src="rules_engine.js"></script><script>
const fixtures=@@FIXTURES@@
let count=0
for(const test of fixtures){
  const state=evaluateDesign(test.input).find(r=>r.id===test.id)?.state
  const ok=state===test.state
  if(ok)count++
  document.querySelector('#log').textContent+=[ok?'PASS':'FAIL',test.id,test.state,state,JSON.stringify(test.input)].join(' · ').replaceAll('unspecified','not specified')+'\\n'
}
document.querySelector('#result').textContent=count+' / '+fixtures.length+' checks passed.'
</script></html>""".replace('@@FIXTURES@@',js(config['fixtures']))
    cards=''
    for r in config['recipes']:
        script=r['script']
        contents[script]=read('recipes/'+script)
        sources=' · '.join(link(by[i]['url'],by[i]['name']+' ↗') for i in r['resource_ids'])
        archive=link(r['url'],'Official data archive ↗') if r['url'] else 'Generated locally'
        cmd='python '+script+(' '+r['id']+'.zip' if r['url'] else '')
        cards+=f"""<article id="guide-{r['id']}" class="well">
        <div class="eyebrow">{r['status']} · Python 3.11</div>
        <h2>{e(r['title'])}</h2><h3>{e(r['baseline'])}</h3><p>{e(r['steps'])}</p>
        <p class="tip">{e(r['negative'])}</p><p>{sources}</p>
        <div class="buttons"><a href="#{r['id']}" data-preset="{r['id']}">Load design ↑</a>{archive}
        <a href="recipes/{script}" download>Python ↓</a><a href="recipes/requirements.txt" download>Version lock ↓</a></div>
        <pre>python -m pip install -r requirements.txt\n{cmd}\n{e(js(r['output']))}</pre>
        <details><summary>View baseline code</summary><pre>{e(contents[script])}</pre></details></article>"""
    for r in by.values():
        if 'runner' in r:
            name='open_runners/'+r['runner']
            contents[name]=read('recipes/'+name)
    form=''
    for step,title in enumerate(['What you want to test','Preprocessing & inputs','How you split the data','Baseline & scores'],1):
        form+=f'<fieldset><legend>0{step} &nbsp; {e(title)}</legend>'
        for key,item in config['fields'].items():
            if item['step']!=step:
                continue
            opts=''.join(f'<option value="{e(v)}">{e(n)}</option>' for v,n in item['options'].items())
            form+=f'<label>{e(item["name"])}<select name="{key}">{opts}</select></label>'
        if step==2:
            for key,n in [('origin_t','Forecast start'),('available_at','Input available from')]:
                form+=f'<label>{n} · optional UTC<input name="{key}" placeholder="2026-01-01T00:00Z" maxlength="35"></label>'
        if step==4:
            form+='<p id="baseline"></p>'
        form+='</fieldset>'
    markup=f"""<div class="eyebrow">Experiment design</div>
    <h1>Experiment <em>Checker</em></h1>
    <p>Describe your experiment and see what could give a misleading result. Your answers stay in this browser. The checker never opens your data or runs your code.</p>
    <div class="switchbar js-only"><label>Import design <input type="file" id="import" accept=".json"></label>
    <a href="#recipes">Three baseline recipes ↓</a><output id="message"></output></div>
    <div class="workbench lab js-only"><form id="design">{form}</form>
    <aside class="well"><div class="eyebrow">Design review</div><h2 id="diagnosis" role="status"></h2>
    <div class="buttons"><button class="primary" id="bundle">Download design and code ↓</button>
    <a id="focus-recipe" href="#recipes">View reference ↓</a></div>
    <small>The download includes a script for our reference design, not yours. The checks cover only the answers you gave.</small>
    <div id="findings"></div></aside></div>
    <div class="well"><div class="eyebrow">Example with made-up numbers</div>
    <h2>What happens when a result is missing?</h2>
    <p>Models A and B are each scored on two tasks. A has a relative error of 0.5 on one task and no result on the other. B has 0.6 on both, so three of the four results exist. The table shows skill, which is one minus the geometric mean of the errors. Higher is better.</p>
    <table><tr><th>Rule</th><th>A</th><th>B</th><th>Tasks</th></tr><tr><td>Use only the shared task</td><td>50%</td><td>40%</td><td>1/2</td></tr>
    <tr><td>Fill the gap with 1.0</td><td>29.29%</td><td>40%</td><td>2/2 · 1 filled in</td></tr></table></div>
    <div class="eyebrow" id="recipes">Research recipes · reference implementations</div>{cards}"""
    files={'recipes/'+name:text for name,text in contents.items()}
    contents['rules_engine.js']=read('assets/rules_engine.js')
    contents['check_rules.html']=checks
    files['lab_data.js']='window.LAB = '+js(dict(config,contents=contents))+';\n'
    files['lab.html']=shell('Experiment Checker & Starter Recipes',markup,['rules_engine','lab_data','lab'])
    return files
