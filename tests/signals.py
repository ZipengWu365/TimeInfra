"""Exercise signal routes, filters, versions and comparisons against a static local build."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

cli=argparse.ArgumentParser()
cli.add_argument('site',type=Path)
cli.add_argument('--reviews',type=Path)
args=cli.parse_args()
if args.reviews:args.reviews.mkdir(exist_ok=True,parents=True)
root=args.site.resolve()
base=root.as_uri()+'/'
data=json.loads((root/'catalog_v3.json').read_text())
by={r['id']:r for r in data['resources']}
routes={slug:(app,signal) for app,info in data['applications'].items()
        for slug,signal in info.get('signals',{}).items()}
assert {'fmri','eeg','ecg','sleep','imu','accelerometer'}<=set(routes)
errors=[]
def check():
    assert not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),(page.url,page.viewport_size)

def save(name):
    if args.reviews:page.screenshot(path=args.reviews/(name+'.png'))

def expected(key):
    return {r['id'] for r in by.values() if key in r.get('signals',[])}

def results():
    return set(page.locator('.hub-group[data-kind=model]:visible .resource:not([hidden]) [data-model]').evaluate_all(
        'items=>items.filter(n=>!n.closest("[hidden]")).map(n=>n.dataset.model)'))

def selected(key):
    page.wait_for_selector('.signal-guide[data-signal="'+key+'"]:visible')
    assert page.locator('.signal-guide:visible').count()==1
    assert page.locator('.general-models:visible').count()>=1
    got=set(page.locator('.signal-models .resource:visible [data-model]').evaluate_all('ns=>ns.map(n=>n.dataset.model)'))
    assert got==expected(key),(key,got,expected(key))
    check()

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(reduced_motion='reduce')
    page.set_default_timeout(4000)
    page.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
    page.on('pageerror',lambda err:errors.append(str(err)))
    for width in (1440,1280,768,390,320):
        page.set_viewport_size(dict(width=width,height=980 if width>800 else 850))
        for key,(app,s) in routes.items():
            page.goto(base+'applications.html#'+app)
            page.wait_for_selector('#'+app+':visible')
            check()
            if width==1440:
                save(app)
                visible=page.locator('#'+app+' .resource:visible')
                initial=visible.evaluate_all('rows=>rows.map(row=>row.dataset.entry).sort()')
            page.click('[data-filter-signal="'+key+'"]')
            selected(key)
            if width in (1440,390):
                page.reload()
                selected(key)
                page.wait_for_function('window.scrollY<5')
                save(key+'-'+str(width))
            if width==1440:
                page.click('#'+app+' .path-controls a[href$="-models"]')
                page.wait_for_url('**#'+app+'-'+key+'-models')
                page.reload()
                selected(key)
                page.go_back()
                selected(key)
            guide=page.locator('.signal-guide:visible')
            assert guide.locator('a').last.get_attribute('href')==by[s['dataset']]['url']
            guide.locator('a').first.click()
            page.wait_for_selector('#comparison table')
            assert results()==expected(key),(key,results())
            assert page.locator('#comparison thead th').all_text_contents()[1:]==[by[i]['name'] for i in s['compare']]
            rows=page.locator('#comparison tbody th').all_text_contents()
            assert {'Use','Input','Output','Sampling','Window','Model file','Licence'}<=set(rows)
            check()
            if width in (1440,390) and key in ('ecg','imu','sleep'):save('compare-'+key+'-'+str(width))
            if width==1440:
                page.goto(base+'applications.html#'+app+'-'+key)
                selected(key)
                page.click('#'+app+' .signal-heading a')
                page.wait_for_url('**/applications.html#'+app)
                page.wait_for_selector('#'+app+' .signal-guide[data-signal]:visible',state='hidden')
                assert not page.locator('.signal-guide:visible').count()
                assert visible.evaluate_all('rows=>rows.map(row=>row.dataset.entry).sort()')==initial
        print('Signal routes and comparisons OK at',width)
    page.set_viewport_size(dict(width=1440,height=980))
    for query,slug in [('EEG','healthcare-eeg'),('fMRI models','healthcare-fmri'),('ECG','healthcare-ecg'),
                       ('Sleep signals','healthcare-sleep'),('PSG','healthcare-sleep'),('IMU','wearables-imu'),
                       ('HAR foundation models','wearables'),('accelerometer','wearables-accelerometer')]:
        page.goto(base+'index.html')
        page.fill('#query',query)
        page.press('#query','Enter')
        page.wait_for_url('**/applications.html#'+slug)
        if '-' in slug:selected(slug.split('-')[-1])
        else:page.wait_for_selector('#wearables:visible')
    page.goto(base+'resources.html#type=model')
    for q,want in [(s,expected(s)) for s in routes]+[
        ('HAR',expected('accelerometer')|expected('imu')|expected('semg')),('PSG',expected('sleep')),('EKG',expected('ecg')),
        ('12 lead ECG',{'ecgfounder-12','ecg-fm'}),('single lead ECG',{'ecgfounder-1'}),
        ('ECGFounder 1-lead',{'ecgfounder-1'}),('SleepFM Stager',{'sleepfm-stager'}),
        ('HARNet 10s',{'harnet-10'}),('electroencephalography',expected('eeg'))]:
        page.fill('#query',q)
        assert results()==want,(q,results(),want)
    page.fill('#query','EEG')
    page.click('#model-intro a')
    assert results()==expected('eeg')
    check()
    plain=browser.new_page(java_script_enabled=False)
    plain.goto(base+'applications.html')
    for slug in routes:
        assert plain.locator('[data-signal="'+slug+'"]').is_visible()
    for i,r in by.items():
        if r.get('signals'):assert r['signal_input'] in plain.locator('[data-entry="'+i+'"]').first.text_content()
    browser.close()
    print('Home shortcuts, search, version matching, no-script reading and offline checks OK')

