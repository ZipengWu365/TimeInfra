"""Domain pages, correction form and reviewed release feed."""
from html import escape as e
import xml.etree.ElementTree as ET

def topic(r):
    return (r['tasks'] or r['applications'])[0].replace('-',' ').title()


def pages(by, read, shell, link):
    files={}
    files['correction.html']=shell('Field correction',"""<div class="split"><div><div class="eyebrow">Community corrections</div>
    <h1>Suggest a <em>field correction</em></h1>
    <p>Choose a field and enter the correct value. Save the change as a small file (a JSON Patch), then email it to the maintainer for review. Nothing is sent until you send the email yourself. Missing a tool, dataset or model? Write to <a href="mailto:zxw365@student.bham.ac.uk?subject=TimeInfra%20suggestion">zxw365@student.bham.ac.uk</a>.</p>
    <div class="buttons"><a href="GOVERNANCE.md">Governance ↗</a><a href="CONTRIBUTING.md">Contributing ↗</a><a href="catalog_v3.json" download>Registry ↓</a></div></div>
    <div>    <form class="editor well js-only">
    <label>Resource<select name="resource"></select></label><label>Field<select name="field"></select></label>
    <p>Current value · <strong id="previous"></strong></p>
    <label>Replacement value<textarea name="proposed" required maxlength="900"></textarea></label>
    <label>Official evidence or commit URL<input name="evidence" type="url" required placeholder="https://…"></label>
    <label>Relationship<select name="affiliation"><option>Independent</option><option>Contributor</option><option>Maintainer</option><option>Other relationship</option></select></label>
    <button class="primary" type="submit">Save JSON Patch ↓</button></form><pre id="patch" role="status"></pre><div class="buttons" id="send-wrap" hidden><a id="send" href="#">Email this patch to the maintainer ↗</a></div></div></div>""",['registry','correction'])
    for n in ('GOVERNANCE.md','CONTRIBUTING.md'):
        files[n]=read(n)
    return files


def feed(issues,by):
    base='https://timeinfra.tech/'
    root=ET.Element('feed',xmlns='http://www.w3.org/2005/Atom')
    ET.SubElement(root,'title').text='TimeInfra Weekly'
    ET.SubElement(root,'id').text=base+'weekly.html'
    ET.SubElement(root,'link',rel='self',href=base+'weekly.atom')
    ET.SubElement(ET.SubElement(root,'author'),'name').text='TimeInfra'
    ET.SubElement(root,'updated').text=max(i['end'] for i in issues)+'T00:00:00Z'
    for issue in issues:
        for r in issue['releases']:
            if r.get('impact')=='Routine':
                continue
            item=ET.SubElement(root,'entry')
            uri=base+'weekly.html#'+r['id']+'-'+r['version']
            ET.SubElement(item,'id').text=uri
            ET.SubElement(item,'title').text=r['title']
            ET.SubElement(item,'updated').text=r['date']+'T00:00:00Z'
            ET.SubElement(item,'link',href=uri)
            ET.SubElement(item,'link',rel='related',href=r['notes'])
            for label in (topic(by[r['id']]),r['impact'],r['parameter']):
                ET.SubElement(item,'category',term=label)
            ET.SubElement(item,'summary').text=r['change']+' '+r['check']
    return ET.tostring(root,encoding='unicode')

