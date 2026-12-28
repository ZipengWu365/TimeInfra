"""Optional browser QA. Requires Playwright only on the review machine."""
import argparse
import json
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

cli=argparse.ArgumentParser()
cli.add_argument('site',type=Path)
cli.add_argument('--reviews',type=Path)
args=cli.parse_args()
site=args.site.resolve()
if args.reviews:
    args.reviews.mkdir(exist_ok=True,parents=True)
ET.parse(site/'weekly.atom')
base=site.as_uri()+'/'
errors=[]
def check(p):
    p.set_default_timeout(3600)
    p.on('pageerror',lambda err: errors.append(str(err)))
    p.on('request',lambda req: errors.append(req.url) if req.url.startswith('http') else None)

def capture(name):
    if args.reviews:
        page.screenshot(path=args.reviews/(name+'.png'))

def download(selector):
    with page.expect_download() as result:
        page.click(selector)
    file=result.value
    if args.reviews:
        file.save_as(args.reviews/file.suggested_filename)
    return file.path()

with sync_playwright() as engine:
    b=engine.chromium.launch()
    page=b.new_page()
    check(page)
    import re
    jargon=re.compile(r'\b(?:(?<!Timer-)(?<!Timer )S1(?:\.\d+)?|S[2-4](?:\.\d+)?|X0|[GACTP]0[12]|unknown|unlisted)\b', re.I)
    data=json.loads((site/'catalog_v3.json').read_text())
    def scan(tab):
        words=tab.evaluate("""() => document.body.textContent+' '+Array.from(document.querySelectorAll('[title],[aria-label],[placeholder]')).map(x=>[x.title,x.getAttribute('aria-label'),x.placeholder].join(' ')).join(' ')""")
        assert not jargon.search(words), (tab.url,jargon.findall(words)[:5])
        width=tab.viewport_size['width']
        if tab.evaluate('document.documentElement.scrollWidth')>width:
            errors.append((width,tab.url.split('/')[-1],'overflow',tab.evaluate("Array.from(document.querySelectorAll('body *')).filter(x=>x.getBoundingClientRect().right>innerWidth+2).slice(0,6).map(x=>x.tagName+x.className)")))
    def chronological(selector,desc):
        lists=page.locator(selector+' .records').evaluate_all('ls=>ls.map(l=>Array.from(l.children,t=>t.dataset.date))')
        assert len(lists)>=3 and all(len(a)>=2 and sorted(a,reverse=desc)==a for a in lists),(selector,desc)
    def go(url):
        page.goto(base+url)
        if url.split('.')[0] in ('domains','wearables','energy','physiology','streams'):
            page.wait_for_url('**/applications.html*')
            page.wait_for_selector('.path:visible')
        if '#' in url and url.split('.')[0] in ('tasks','applications'):
            page.wait_for_selector('#'+url.split('#')[1]+':visible')
    routes=[cat+'.html#'+key for cat in ('tasks','applications') for key in data[cat]]
    paths=sorted(p.name for p in site.glob('*.html'))+routes+['resources.html#type=model&compare=chronos-2,timesfm-2-5-200m,moirai-2-0-small','resources.html#type=software','resources.html#type=dataset','resources.html#type=benchmark']
    paths.append('resources.html#type=model&q=Chronos-3&compare=chronos-3-base,chronos-3-synth-base')
    for width in [320,390,768,1280,1440,1728,1920]:
        page.set_viewport_size({'width':width,'height':940})
        for file in paths:
            go(file)
            assert page.locator('h1:visible').count(),file
            scan(page)
            if width==1440 and file.split('.')[0] in ['index','atlas','lab','resources','weekly','applications','tasks']:
                if '#' not in file:capture(file[:-5])
                elif 'compare=' in file:capture('compare-training' if 'synth' in file else 'compare')
    print('Views',len(paths)*7,errors[:5])
    if (site/'explore.html').is_file():
        projects = [
            ('detime','detime-toolkit','exploratory-analysis','decomposition','https://timeinfra.tech/detime/','systems-mechanobiology/DeTime'),
            ('echotime','echotime','similarity-search','similarity','https://timeinfra.tech/echotime/','ZipengWu365/EchoTime'),
        ]
        def check_project(container,primary,docs,repo):
            assert container.locator(primary).get_attribute('href')==docs
            star=container.locator('a.github-star')
            assert star.is_visible() and star.get_attribute('href')=='https://github.com/'+repo
            assert star.get_attribute('rel')=='noopener noreferrer'
        for width in (320,768,1440):
            page.set_viewport_size({'width':width,'height':940})
            for anchor,uid,task,guide,docs,repo in projects:
                go('index.html#'+anchor)
                check_project(page.locator('#'+anchor),'a:first-child',docs,repo)
                scan(page)
                for route in ['tasks.html#'+task,'resources.html#q='+anchor]:
                    go(route)
                    check_project(page.locator(f'[data-entry="{uid}"]:visible'),'h4 a',docs,repo)
                    scan(page)
                go('tools.html#'+guide)
                check_project(page.locator('#'+guide+' .identity[data-affiliated]'),'strong a',docs,repo)
                scan(page)
            go('applications.html#wearables')
            featured=page.locator('#wearables > [data-entry="wearable"]')
            assert page.locator('#wearables [data-entry="wearable"]').count()==1
            assert featured.bounding_box()['y'] < page.locator('#wearables .path-controls').bounding_box()['y']
            check_project(featured,'h4 a','https://wearable.timeinfra.tech/','ZipengWu365/awesome-wearable-ai')
            scan(page)
            if width==1440:capture('wearable-guide')
    go('index.html')
    assert page.locator('.task-grid a').count()==7 and page.locator('.app-grid a').count()==5
    for width in (320,1440):
        page.set_viewport_size({'width':width,'height':940})
        for menu,target in enumerate(('tasks.html#imputation','applications.html#traffic')):
            go('index.html')
            trigger=page.locator('.dropdown summary').nth(menu)
            trigger.click()
            scan(page)
            page.keyboard.press('Escape')
            assert page.locator('.dropdown[open]').count()==0
            trigger.click()
            page.locator('.dropdown a[href="'+target+'"]').click()
            page.wait_for_selector('#'+target.split('#')[1]+':visible')
            assert page.url.endswith(target)
    if (site/'explore.html').is_file():
        go('index.html#ziptime')
        assert page.locator('#ziptime').is_visible()
    go('index.html')
    page.click('#pause')
    page.wait_for_function("document.querySelector('#motion img').currentSrc.endsWith('Sphere.svg')")
    page.click('#pause')
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_function("document.querySelector('#motion img').currentSrc.endsWith('Sphere.svg')")
    for item in page.locator('.concepts details').all():
        item.locator('summary').click()
        assert item.locator('p').first.is_visible()
    for term,landing in [('Imputation','imputation'),('Anomaly','anomaly-detection'),('ECG','healthcare'),('HAR','wearables')]:
        go('index.html')
        page.fill('#query',term)
        page.press('#query','Enter')
        page.wait_for_selector('#'+landing+':visible')
        scan(page)
    for term,entry in [('TSLib','time-series-library'),('PyPOTS','pypots'),('MANTIS','mantis-v2'),('Chronos-2','chronos-2'),('Energy-Arena','energy-arena')]:
        go('index.html')
        page.fill('#query',term)
        page.press('#query','Enter')
        page.wait_for_selector('[data-entry="'+entry+'"]:visible')
        scan(page)
    for route in routes:
        slug=route.split('#')[1]
        go('index.html')
        page.locator('.path-card[href="'+route+'"]').click()
        page.wait_for_selector('#'+slug+':visible')
        assert page.locator('.path:visible').count()==1
        sel='#'+slug
        chronological(sel,True)
        page.click(sel+' [data-sort=asc]')
        chronological(sel,False)
        page.click(sel+' [data-sort=desc]')
        chronological(sel,True)
        scan(page)
    go('tasks.html#forecasting')
    page.click('.inline-atlas a[href="atlas.html"]')
    page.wait_for_selector('#picker')
    go('tasks.html#forecasting')
    for family in ('chronos-3-base','timesfm-3-0'):
        page.click('#forecasting .resource[data-entry="'+family+'"] .variants > summary')
    for key in ('chronos-2','timesfm-2-5-200m','moirai-2-0-small'):
        page.check('#forecasting [data-model="'+key+'"]')
    page.click('#compare')
    page.wait_for_selector('#comparison table')
    scan(page)
    go('resources.html')
    page.wait_for_selector('[data-kind=model]:visible')
    assert page.locator('.resource[data-entry="chronos-3-base"] .variant').count()==21
    assert page.locator('.variant:visible').count()==0
    for term,expected in [('UCI HAR','human-activity-recognition-using-smartphones'),('patient','ptb-xl'),('DTW','tslearn'),('STL','statsmodels'),('FEV','fev'),('rolling origin','sktime'),('group split','ptb-xl'),('TSLib','time-series-library'),('Energy-Arena','energy-arena'),('MANTIS','mantis-v2'),('PyPOTS','pypots'),('Chronos-2','chronos-2'),('Chronos-T5 Tiny','chronos-t5-tiny')]:
        page.fill('#query',term)
        assert page.locator('[data-entry="'+expected+'"]:visible').count(),term
        scan(page)
    def result_ids():
        return set(page.locator('.resource h4:visible').evaluate_all("nodes=>nodes.map(h=>h.closest('[data-entry]').dataset.entry)"))
    sizes=('tiny','mini','small','base','large')
    synth3={'chronos-3-synth-'+s for s in sizes}
    gen3={'chronos-3-'+s for s in sizes}|synth3
    for term,want in [('Chronos-3',gen3),('chronos 3',gen3),('chronos3',gen3),('CHRONOS‑3',gen3),
                      ('Chronos-3-Synth',synth3),('Chronos 3 synth',synth3),('Chronos3Synth',synth3),
                      ('amazon/chronos-3-synth-tiny',{'chronos-3-synth-tiny'}),('Chronos-3-Synth Mini',{'chronos-3-synth-mini'}),
                      ('Chronos-3 25M',{'chronos-3-tiny','chronos-3-synth-tiny'}),
                      ('Chronos-3 Tiny',{'chronos-3-tiny'}),('amazon/chronos-3-tiny',{'chronos-3-tiny'}),
                      ('amazon/chronos-2',{'chronos-2'}),('autogluon/chronos-2',{'chronos-2'}),
                      ('Chronos-2',{'chronos-2','chronos-2-small','chronos-2-synth'}),
                      ('TimesFM 3.0',{'timesfm-3-0'}),('timesfm3',{'timesfm-3-0'}),
                      ('TimesFM 2.5',{'timesfm-2-5-200m'}),('TTM R3',{'granite-ttm-r3'}),
                      ('Timer-S1',{'timer-s1'}),('chronos-forecasting 3.0.0',{'chronos-forecasting'}),
                      ('Chronos-30',set()),('Chronos 3.1',set()),('TimesFM 3.9',set()),('Kronos 3',set())]:
        page.fill('#query',term)
        assert result_ids()==want,(term,result_ids(),want)
        assert not page.locator('#shortcuts').is_visible()
    page.fill('#query','Cronos 3')
    assert not result_ids()
    page.get_by_text('Did you mean Chronos-3?').click()
    page.wait_for_function("document.getElementById('query').value==='Chronos-3'")
    assert result_ids()==gen3
    assert '1 family · 10 versions' in page.inner_text('#status')
    assert 'Related software' in page.inner_text('#related')
    page.reload()
    assert result_ids()==gen3
    page.select_option('#access',label='Public weights')
    page.fill('#query','TimesFM 3.0')
    assert result_ids()=={'timesfm-3-0'} and page.input_value('#access')=='Public weights'
    page.click('#reset')
    page.fill('#query','Jena weather')
    assert page.locator('#shortcuts a[href="atlas.html#jena_weather-H-short"]').is_visible()
    page.fill('#query','Chronos-900')
    page.click('#missing-model summary')
    page.fill('#suggest-model input','https://example.org/official')
    assert json.loads(download('#suggest-model button').read_text())['name']=='Chronos-900'
    for term,want in [('Chronos-3',gen3),('TimesFM 3.0',{'timesfm-3-0'})]:
        go('index.html')
        page.fill('#query',term)
        page.press('#query','Enter')
        page.wait_for_selector('#related:visible')
        assert result_ids()==want
    page.click('#reset')
    page.click('[data-type=model]')
    page.click('.resource[data-entry=chronos-3-base] .variants summary')
    page.check('[data-model=chronos-t5-tiny]')
    page.check('[data-model=chronos-bolt-mini]')
    page.check('[data-model=chronos-2]')
    page.click('#compare')
    page.reload()
    page.wait_for_selector('#comparison table')
    for title in ('Chronos-T5 Tiny','Chronos-Bolt Mini','Chronos-2'):
        assert title in page.inner_text('#comparison')
    page.click('#clear')

    page.goto(base+'resources.html#type=model')
    page.click('#model-searches a:first-of-type')
    page.wait_for_function("document.getElementById('query').value==='Chronos-3'")
    assert result_ids()==gen3
    for order in ('asc','desc'):
        page.click('[data-sort='+order+']')
        listed=page.locator('.resource h4:visible').evaluate_all("nodes=>nodes.map(h=>h.closest('[data-entry]').dataset.entry)")
        for size in sizes:
            assert listed[listed.index('chronos-3-'+size)+1]=='chronos-3-synth-'+size
    assert page.locator('.training-data.synth:visible').all_text_contents()==['Trained on synthetic data only']*5
    assert page.locator('.training-data.mixed:visible').all_text_contents()==['Trained on real and synthetic data']*5
    page.click('#model-intro a')
    assert page.locator('.training-sizes a[aria-current]').inner_text()=='Base · 473M'
    by={r['id']:r for r in data['resources']}
    for index,size in enumerate(sizes):
        page.locator('.training-sizes a').nth(index).click()
        pair=[by[prefix+size] for prefix in ('chronos-3-','chronos-3-synth-')]
        assert page.locator('#comparison thead th').all_text_contents()==['Version']+[r['name'] for r in pair]
        assert page.locator('.training-note a').get_attribute('href')==pair[1]['reported_skill']['source']
        rows=page.locator('.training-table tbody tr')
        assert rows.first.locator('a').all_text_contents()==['Real and synthetic data ↗','Synthetic data only ↗']
        for n,key in enumerate(('fev_sql','gift_wql','time_wql'),1):
            assert rows.nth(n).locator('td').all_text_contents()==[f"{r['reported_skill'][key]:.1f}%" for r in pair]
    page.reload()
    assert page.locator('.training-sizes a[aria-current]').inner_text()=='Large · 1.5B'
    page.click('#clear')
    page.fill('#query','Chronos-3-Synth')
    assert result_ids()==synth3
    page.click('[data-entry=chronos-3-synth-mini] a.compare-training')
    assert page.locator('.training-sizes a[aria-current]').inner_text()=='Mini · 46M'
    page.click('#clear')
    go('resources.html#type=model')
    page.wait_for_function("document.getElementById('query').value===''")
    page.click('#model-intro a')
    assert 'TimesFM Non-Commercial' in page.inner_text('#comparison')
    assert not page.locator('.training-sizes').count()
    assert 'Chronos-3 Base' in page.inner_text('#comparison')
    assert page.locator('#comparison table').is_visible()
    page.click('#close')
    page.reload()
    assert not page.is_visible('#comparison')
    page.click('[data-type=dataset]')
    page.click('[data-type=model]')
    page.click('#compare')
    assert '3 of 3' in page.inner_text('#trayCount')
    if (site/'explore.html').is_file():
        go('resources.html#type=model&compare=zip-5m,chronos-3-base')
        assert '1–8,192 observations' in page.inner_text('#comparison')
        assert 'one row per hour' in page.inner_text('#comparison')
    page.goto(base+'atlas.html')
    for key in page.locator('.protocol').evaluate_all('a=>a.map(o=>o.id)'):
        page.evaluate('key=>{location.hash=key}',key)
        page.wait_for_selector('#'+key+'[open] .detail')
    page.goto('about:blank')
    page.goto(base+'atlas.html#fev-gift')
    for term,want in [('ETTh1','ett1-H-short'),('ett1/H','ett1-H-short'),('jena hourly','jena_weather-H-short')]:
        page.fill('#find',term)
        assert page.locator('#fev-gift .protocol:visible').evaluate_all('a=>a.map(o=>o.id)')==[want],term
        assert page.locator('#'+want+' .detail').is_visible()
    page.fill('#find','no such dataset')
    assert not page.locator('#fev-gift .protocol:visible').count()
    assert page.locator('#found a').get_attribute('href').endswith('q=no%20such%20dataset')
    page.goto(base+'atlas.html#hospital-M-short')
    page.wait_for_selector('#hospital-M-short[open]')
    assert 'unresolved' in download('#hospital-M-short [data-copy=save]').read_text()
    page.goto(base+'lab.html')
    for key in ('har','bike','signal'):
        page.select_option('[name=goal]', key)
        if key=='har':
            page.select_option('[name=split]','random')
            assert 'Subject split required · Revise' in page.inner_text('#findings')
            page.select_option('[name=split]','subject')
        if key=='bike':
            page.select_option('[name=runners]','chronos-2')
            with ZipFile(download('#bundle')) as sample:
                assert [s for s in sample.namelist() if s.startswith('open_runners/')] == ['open_runners/chronos-2.py']
            page.select_option('[name=runners]','all')
            page.select_option('[name=components]','same')
            assert 'Target components · Revise' in page.inner_text('#findings')
            page.select_option('[name=components]','none')
        scan(page)
        with ZipFile(download('#bundle')) as arc:
            assert arc.testzip() is None
            assert not jargon.search(arc.read('blueprint.md').decode())
            obj=arc.read('experiment_blueprint.json')
            assert json.loads(obj)['design']['goal']==key
            assert 'blueprint.md' in arc.namelist() and 'requirements.txt' in arc.namelist()
            with TemporaryDirectory() as folder:
                for fname in ['check_rules.html','rules_engine.js']:
                    arc.extract(fname,folder)
                report=b.new_page()
                check(report)
                report.goto((Path(folder)/'check_rules.html').as_uri())
                assert report.inner_text('#result')=='27 / 27 checks passed.'
                scan(report)
                report.close()
            for path in arc.namelist():
                if path.endswith('.py'):
                    compile(arc.read(path),path,'exec')
        page.select_option('[name=goal]','energy')
        page.set_input_files('#import',dict(name='blueprint.json',mimeType='application/json',buffer=obj))
        page.wait_for_function("document.querySelector('#message').textContent.startsWith('Imported')")
        assert page.input_value('[name=goal]')==key
    page.goto(base+'correction.html#ptb-xl')
    page.fill('[name=proposed]','Updated description')
    page.fill('[name=evidence]','https://physionet.org/content/ptb-xl/1.0.3/')
    patch=json.loads(download('button[type=submit]').read_text())
    assert patch[0]['value']=='ptb-xl' and patch[2]['op']=='replace'
    plain=b.new_page(java_script_enabled=False)
    check(plain)
    for filename,selector,count in [('resources','[data-entry]',len(data['resources'])),('index','.path-card',12),('tasks','.path',7),('applications','.path',5),('atlas','.protocol',30),('lab','[id^=guide-]',3)]:
        plain.goto(base+filename+'.html')
        assert plain.locator(selector).count()>=count
        scan(plain)
        for path in plain.locator('.path').all():
            assert path.is_visible() and path.locator('.track').count()>=3
            for listing in path.locator('.records').all():
                assert listing.locator('.resource:visible').count()>=2
    b.close()
    assert not errors,errors
    print('Offline navigation, search, Atlas, imports, downloads, patch and no-JS checks passed.')

