"""Domain pages, correction form and reviewed release feed."""
from html import escape as e
import xml.etree.ElementTree as ET

def topic(r):
    return (r['tasks'] or r['applications'])[0].replace('-',' ').title()


def pages(by, read, shell, link):
    files={}
    files['contribute.html']=shell('Contribute',"""<div class="contrib-page">
    <div class="eyebrow">Community contributions</div>
    <h1>Help build <em>TimeInfra</em></h1>
    <p class="definition">Pick whichever path takes the least time. No coding needed to suggest a model, tool, benchmark or dataset, or to flag a mistake.</p>
    <div class="links-row"><a href="#paths">3 ways to contribute ↓</a><a href="#needed">What we need ↓</a><a href="#rules">Review &amp; credit ↓</a><a href="correction.html">Offline JSON Patch tool →</a></div>
    <section id="paths" aria-labelledby="paths-heading">
      <h2 id="paths-heading" class="subgroup">Choose your path</h2>
      <div class="contrib-grid">
        <article class="contrib-card contrib-card-primary" id="suggest">
          <span class="step-num">01 · No code (1 minute)</span>
          <h3>Open a GitHub form</h3>
          <p>Best for researchers, authors, and readers who want to list a release or report a mistake without editing JSON.</p>
          <ol>
            <li>Pick the matching form below.</li>
            <li>Paste an official public HTTPS link.</li>
            <li>Submit — maintainers handle the JSON and checks.</li>
          </ol>
          <div class="buttons">
            <a class="primary" href="https://github.com/ZipengWu365/TimeInfra/issues/new?template=suggest-resource.yml">Suggest a resource ↗</a>
            <a id="fix" href="https://github.com/ZipengWu365/TimeInfra/issues/new?template=fix-entry.yml">Report an error ↗</a>
            <a href="https://github.com/ZipengWu365/TimeInfra/issues/new?template=collaborate.yml">Weekly, guides or UI ↗</a>
          </div>
        </article>
        <article class="contrib-card" id="pr">
          <span class="step-num">02 · Developers (2 minutes)</span>
          <h3>Edit one file &amp; open a PR</h3>
          <p>Comfortable with Git, JSON, or Python? Update the registry directly and let the offline checks validate your diff.</p>
          <ul class="contrib-files">
            <li><code>data/catalog_v3.json</code> — models, tools, benchmarks, datasets</li>
            <li><code>data/protocols_atlas.json</code> — split &amp; metric comparisons</li>
            <li><code>issues.json</code> — TimeInfra Weekly release notes</li>
            <li><code>recipes/</code> — starter scripts &amp; leakage examples</li>
          </ul>
          <pre class="contrib-cmd"><code>python3 -B build.py
python3 -B build.py --check
python3 -B tests/test_public.py
python3 -B tests/offline.py
node tests/rules.cjs</code></pre>
          <div class="buttons">
            <a href="https://github.com/ZipengWu365/TimeInfra">Open repository ↗</a>
            <a href="https://github.com/ZipengWu365/TimeInfra/blob/main/docs/maintaining.md">Maintainer guide ↗</a>
          </div>
        </article>
        <article class="contrib-card" id="email">
          <span class="step-num">03 · No GitHub account</span>
          <h3>Email the maintainer</h3>
          <p>Send a plain-English note with three lines: the official HTTPS link, what to add or change, and your relationship to the project.</p>
          <ol>
            <li>Copy the official repo, model card, PyPI, or dataset URL.</li>
            <li>Briefly state what to list or fix and any affiliation.</li>
            <li>Or generate a structured single-field JSON Patch in your browser first.</li>
          </ol>
          <div class="buttons">
            <a href="mailto:zxw365@student.bham.ac.uk?subject=TimeInfra%20submission">Email maintainer ↗</a>
            <a href="correction.html">JSON Patch tool →</a>
          </div>
        </article>
      </div>
    </section>
    <section id="needed" aria-labelledby="needed-heading">
      <h2 id="needed-heading" class="subgroup">What we are looking for right now</h2>
      <div class="contrib-checklist">
        <div><h3>New open releases</h3><p>Pretrained foundation model weights/configs (Hugging Face or GitHub), maintained Python libraries (PyPI/GitHub), public datasets, and evaluation benchmarks. Standalone papers, citation rankings, pay-for-placement, and mirrored weights are out of scope — if your work accompanies a paper, share the usable artifact link.</p></div>
        <div><h3>Accuracy &amp; link fixes</h3><p>Broken or moved links, outdated package versions, corrected context lengths, sampling rates, covariate flags, licences, split rules, or missing search aliases.</p></div>
        <div><h3>Weekly release tips</h3><p>Notable software or model releases that change defaults, APIs, or benchmark comparability. Include the release notes URL and a quick check readers can run.</p></div>
        <div><h3>Guides, recipes &amp; UI</h3><p>CPU-runnable leak-free Python examples, benchmark protocol notes, accessibility or layout improvements, and bilingual (EN/ZH) documentation polish.</p></div>
      </div>
    </section>
    <section id="rules" class="guard contrib-rules" aria-labelledby="rules-heading">
      <h2 id="rules-heading">Review rules &amp; contributor credit</h2>
      <div class="contrib-rules-grid">
        <p><b>Same rules for every project.</b> Affiliated projects carry a visible label. Contributors disclose their relationship to a project and cannot approve their own change.</p>
        <p><b>Evidence-first checks.</b> Every link must be an official public HTTPS source — no private records, credentials, or direct weight-file URLs. Unverifiable details stay unconfirmed, and unexecuted examples stay in draft.</p>
        <p><b>Independent review.</b> One independent reviewer checks source, version, scope, and example. Contested decisions, protocol judgements, and affiliated recommendations require two independent reviews. No automated publishing.</p>
        <p><b>Credit &amp; cadence.</b> Submissions are reviewed alongside TimeInfra Weekly updates. Merged contributors are credited on the GitHub issue or pull request, with optional recognition in the site credits.</p>
      </div>
      <div class="links-row">
        <a href="https://github.com/ZipengWu365/TimeInfra/blob/main/GOVERNANCE.md">Full GOVERNANCE.md ↗</a>
        <a href="https://github.com/ZipengWu365/TimeInfra/blob/main/CONTRIBUTING.md">Full CONTRIBUTING.md ↗</a>
        <a href="GOVERNANCE.md">Local Markdown copy</a>
        <a href="index.html">Back to TimeInfra →</a>
      </div>
    </section>
    </div>""")
    files['correction.html']=shell('Field correction',"""<div class="split"><div><div class="eyebrow">Community corrections</div>
    <h1>Suggest a <em>field correction</em></h1>
    <p>Choose a field and enter the correct value. Save the change as a small file (a JSON Patch), then email it to the maintainer for review. Nothing is sent until you send the email yourself.</p>
    <p>Prefer a 1-minute GitHub form or want to add a brand-new resource? <a href="contribute.html">See all ways to contribute →</a></p>
    <div class="buttons"><a class="primary" href="https://github.com/ZipengWu365/TimeInfra/issues/new?template=fix-entry.yml">Use GitHub form ↗</a><a href="contribute.html">Contribute guide →</a><a href="catalog_v3.json" download>Registry ↓</a></div></div>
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

