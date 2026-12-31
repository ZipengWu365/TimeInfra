"""Offline browser regression for benchmark-only paths, shared datasets and Atlas notes."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

cli=argparse.ArgumentParser()
cli.add_argument('site',type=Path)
cli.add_argument('--reviews',type=Path)
args=cli.parse_args()
root=args.site.resolve()
base=root.as_uri()+'/'
if args.reviews:args.reviews.mkdir(exist_ok=True,parents=True)
tests={'meta-gestures':'CLER','meta-handwriting':'Character','meta-wrist':'degrees per second',
       'emg2pose':'angle','emg2qwerty':'Character'}
datasets={'meta-neuromotor-data','emg2pose-data','emg2qwerty-data'}
records={r['id']:r for r in json.loads((root/'catalog_v3.json').read_text())['resources']}
assert {records[k]['dataset'] for k in tests}==datasets
assert all(records[k]['type']=='benchmark' and records[k]['atlas']==k for k in tests)
assert not any(r['type']=='model' and r.get('benchmark_signal') for r in records.values())
errors=[]
def ids(selector):
    return set(page.locator(selector+' .resource:visible').evaluate_all('nodes=>nodes.map(n=>n.dataset.entry)'))

def check():
    assert not errors,errors
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(page.url,page.viewport_size)

def screen(name):
    if args.reviews:
        page.screenshot(path=args.reviews/(name+'.png'))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(reduced_motion='reduce')
    page.on('request',lambda req:errors.append(req.url) if req.url.startswith('http') else None)
    page.on('pageerror',lambda ex:errors.append(str(ex)))
    page.set_default_timeout(3500)
    for width in (1440,1024,768,390,320):
        page.set_viewport_size({'width':width,'height':1024 if width>760 else 850})
        page.goto(base+'applications.html#wearables')
        page.wait_for_selector('#wearables:visible')
        page.click('[data-filter-signal="semg"]')
        page.wait_for_selector('#wearables-semg:visible')
        assert ids('#wearables-benchmarks')==set(tests)
        assert ids('#wearables-datasets')==datasets
        assert page.locator('#wearables-tools:visible').count()==1
        assert page.locator('#wearables-models .signal-models:visible .resource:visible').count()==3
        assert page.locator('#wearables-models .general-models:visible').count()==1
        assert page.locator('#wearables-semg a[href*="topic=semg"]').is_visible()
        assert page.locator('#wearables-models .signal-models [data-model]:visible').count()==7
        assert page.locator('#wearables-benchmarks .resource:visible').first.get_attribute('data-entry')=='meta-gestures'
        page.reload()
        page.wait_for_selector('#wearables-semg:visible')
        if width>=1024:page.wait_for_function('scrollY<5')
        check()
        if width in (1440,390):screen('wrist-emg-'+str(width))
        page.click('#wearables-semg a[href="atlas.html#meta-gestures"]')
        page.wait_for_selector('#meta-gestures:visible')
        assert '25%' in page.inner_text('#meta-gestures')
        if width in (1440,390):screen('gestures-atlas-'+str(width))
        for key,metric in tests.items():
            page.evaluate('key=>{location.hash=key}',key)
            page.wait_for_selector('#'+key+'[open] .detail')
            assert metric in page.inner_text('#'+key),(key,metric)
            assert 'Wearables & HAR' in page.locator('.bench-card:has(#'+key+') .bench-tags').inner_text()
            check()
        page.click('#'+key+' a[href="applications.html#wearables-semg"]')
        page.wait_for_selector('#wearables-semg:visible')
        page.click('#wearables .path-controls a[href$="-datasets"]')
        page.reload()
        page.wait_for_selector('#wearables-semg:visible')
        assert ids('#wearables-datasets')==datasets
        page.click('[data-filter-signal="accelerometer"]')
        page.wait_for_selector('#wearables-accelerometer:visible')
        assert not ids('#wearables-benchmarks')&set(tests)
        assert page.locator('[data-entry=harnet-10]:visible').count()
        page.click('#wearables .signal-heading a')
        page.wait_for_function("document.querySelectorAll('#wearables .signal-guide:not([hidden])').length===0")
        assert {'uci-har-split','wisdm-split'}|set(tests)<=ids('#wearables-benchmarks'),(page.url,ids('#wearables-benchmarks'))
        check()
    for query in ('Meta EMG','sEMG','hand gesture recognition','wrist EMG'):
        page.goto(base+'index.html')
        page.fill('#query',query)
        page.press('#query','Enter')
        page.wait_for_selector('#wearables-semg:visible')
    page.goto(base+'resources.html#type=benchmark&topic=semg')
    assert ids('#results')==set(tests)
    page.select_option('#topic','')
    for name,want in [('sEMG',set(tests)),('Meta EMG',set(tests)),('CLER',{'meta-gestures'}),
                       ('gesture recognition',{'meta-gestures'}),('emg2pose',{'emg2pose'}),
                       ('emg2qwerty',{'emg2qwerty'})]:
        page.fill('#query',name)
        assert ids('#results')==want,(name,ids('#results'))
        assert page.locator('#shortcuts a[href$="#wearables-semg"]').is_visible(),name
    page.goto(base+'resources.html#type=dataset&topic=semg')
    page.wait_for_selector('[data-entry=emg2pose-data]:visible')
    assert ids('#results')==datasets
    check()
    page.goto(base+'resources.html#type=model&topic=semg')
    page.wait_for_selector('[data-model=neuromotor-gestures]:visible')
    assert '3 families · 7 versions' in page.inner_text('#status')
    assert page.locator('#topic option[value=semg]').count()==1
    page.click('#model-intro a')
    assert 'NeuroPose' in page.inner_text('#comparison') and 'starting pose' in page.inner_text('#comparison')
    check()
    for key in tests:
        page.goto(base+'applications.html#wearables-semg')
        page.click('[data-entry="'+key+'"] a[href^="resources.html"]')
        page.wait_for_selector('#types')
        if len(records[key]['trained_models'])==1:
            assert '1 family · 1 version' in page.inner_text('#status'),key
        for m in records[key]['trained_models']:
            assert page.locator('[data-model="'+m+'"]').is_visible(),m
        check()
    plain=browser.new_page(java_script_enabled=False)
    plain.goto(base+'applications.html#wearables-semg')
    assert plain.locator('#wearables-semg').is_visible()
    for key in tests:
        assert plain.locator('#wearables-benchmarks [data-entry="'+key+'"] a[href="atlas.html#'+key+'"]').is_visible()
    browser.close()
    print('Wrist EMG passed · 5 benchmark protocols, 3 datasets, 5 widths, home and hub search, navigation, no JS')

