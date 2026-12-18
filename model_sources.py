"""Small, public metadata requests for the private Model Zoo review queue."""
import re
import json
import time
from urllib.parse import urlencode, urlsplit, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from datetime import date

HF="https://huggingface.co/api/models"
WATCH=[("amazon","chronos"),("autogluon","chronos"),("google","timesfm"),
       ("Salesforce","moirai"),("Datadog","Toto"),("NX-AI","TiRex"),
       ("ibm-granite","timeseries"),("thuml","timer"),("paris-noah","mantis"),
       ("AutonLab","MOMENT"),("Maple728","TimeMoE"),("thuml","sundial"),
       ("time-series-foundation-models","Lag-Llama")]
# Specialist releases often omit a time-series pipeline tag.
WATCH.extend([
    ('vandijklab','brainlm'),('zxcvb20001','NeuroSTORM'),('han-ning','Brain-OF'),
    ('brain-bzh','reve'),('weighting666','CBraMod'),('braindecode','eegpt'),
    ('Pan-Junyu','LaBraM'),('PKUDigitalHealth','ECGFounder'),('PKUDigitalHealth','HeartLang'),
    ('wanglab','ecg-fm'),('braindecode','SleepFM'),('yang-ai-lab','OSF'),('zou-research-lab','MoCA')
])
FIELDS=['sha','lastModified','createdAt','gated','private','disabled','tags','pipeline_tag','safetensors']
REPO=re.compile(r'[\w.-]+/[\w.-]+',re.ASCII)
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Check upstream redirect manually')

def fetch(url):
    u=urlsplit(url)
    allowed={
        'huggingface.co': r'/api/models(?:/[\w.-]+/[\w.-]+(?:/revision/[a-f0-9]{40})?)?',
        'pypi.org': r'/pypi/[\w.-]+/json',
        'api.github.com': r'/repos/[\w.-]+/[\w.-]+/(?:releases|commits)',
    }
    if (u.scheme!='https' or u.netloc not in allowed or
        not re.fullmatch(allowed[u.netloc],u.path,re.ASCII) or '..' in u.path):
        raise ValueError('Expected a public metadata endpoint')
    for n in range(3):
        try:
            req=Request(url,headers={'User-Agent':'TimeInfra metadata audit/1.0','Accept':'application/json'})
            with build_opener(NoRedirect).open(req,timeout=18) as r:
                if urlsplit(r.url).netloc!=u.netloc:raise ValueError('Unexpected host')
                body=r.read(16_000_001)
                if len(body)>16_000_000:raise ValueError('Metadata exceeds safety cap')
                return json.loads(body), r.headers.get('Link','')
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or n==2:raise
            delay=e.headers.get('Retry-After','')
            if delay.isdigit() and int(delay)>25:raise
            time.sleep(int(delay) if delay.isdigit() else 2**n)
        except OSError:
            if n==2:raise
            time.sleep(2**n)
def compact(rec):
    name=rec['id']
    if not REPO.fullmatch(name) or not re.fullmatch('[a-f0-9]{40}',rec.get('sha') or ''):raise ValueError('Invalid Hub identity')
    if rec.get('private') is not False or rec.get('disabled') is not False:raise ValueError('Visibility or status requires review')
    return dict(repo=name,revision=rec['sha'],created=rec.get('createdAt'),last_modified=rec.get('lastModified'),
        gated=rec.get('gated','unknown'),license_tags=sorted(t[8:] for t in rec.get('tags',[]) if t.startswith('license:')),
        pipeline=rec.get('pipeline_tag'),stored=(rec.get('safetensors') or {}).get('total'),
        card='https://huggingface.co/'+name+'/blob/'+rec['sha']+'/README.md')
def inspect_group(owner,term,since=None):
    query=dict(author=owner,search=term) if owner else dict(filter=term,sort='createdAt',direction=-1)
    url=HF+'?'+urlencode(dict(query,limit=100,expand=FIELDS),doseq=True)
    first=url
    results={}
    last=date.max
    for _ in range(12):
        rows,link=fetch(url)
        if not isinstance(rows,list):raise ValueError('Invalid Hub response')
        for row in rows:
            if since:
                stamp=date.fromisoformat(row['createdAt'][:10])
                if stamp>last:raise ValueError('Unexpected Hub date order')
                if stamp<since:return dict(url=first,records=list(results.values()))
                last=stamp
            if owner and row['id'].split('/')[0].lower()!=owner.lower():raise ValueError('Unexpected publisher')
            if row.get('private') or row.get('disabled'):continue
            item=compact(row)
            key=item['repo'].casefold()
            if key in results and item!=results[key]:raise ValueError('Changing metadata across pages')
            results[key]=item
        nxt=re.search(r'<([^>]+)>\s*;\s*rel="?next"?',link)
        if not nxt:
            if owner and not results:raise ValueError('No hits, verify query before drawing conclusions')
            return dict(url=first,records=list(results.values()))
        url=nxt[1]
        if not url.startswith(HF+'?'):raise ValueError('Unexpected pagination')
    raise ValueError('Truncated discovery scan')
def inspect_pin(repo):
    if not REPO.fullmatch(repo):raise ValueError('Malformed hub ID')
    url=HF+'/'+repo+'?'+urlencode({'expand':FIELDS},doseq=True)
    row,_=fetch(url)
    if row['id'].casefold()!=repo.casefold():raise ValueError('Repository rename, review manually')
    return dict(url=url,records=[compact(row)])
def ver(v):
    if not re.fullmatch(r'[0-9]+(?:\.[0-9]+)*',str(v)):return None
    parts=list(map(int,str(v).split('.')))
    while parts and parts[-1]==0: parts.pop()
    return tuple(parts)
def inspect_pkg(pkg):
    if not re.fullmatch(r'[\w.-]+',pkg): raise ValueError('Invalid package name')
    url='https://pypi.org/pypi/'+quote(pkg)+'/json'
    obj,_=fetch(url)
    def norm(s):return re.sub('[-_.]+','-',s.lower())
    if norm(obj['info']['name'])!=norm(pkg):raise ValueError('Unexpected package')
    v=obj['info']['version']
    stamps=[s.get('upload_time_iso_8601') for s in obj['urls'] if s.get('yanked') is False and s.get('upload_time_iso_8601')]
    return dict(url=url,package=pkg,latest=v,first_file=min(stamps) if stamps else None,
                review=ver(v) is None or not stamps)

def inspect_github(repo):
    if not REPO.fullmatch(repo):raise ValueError('Invalid GitHub repo')
    url='https://api.github.com/repos/'+repo+'/releases?per_page=100'
    rows,_=fetch(url)
    if not isinstance(rows,list):raise ValueError('Invalid GitHub releases')
    releases=[]
    for r in rows:
        if r['prerelease'] or r['draft'] or not r['published_at']:continue
        if not r['html_url'].casefold().startswith(('https://github.com/'+repo+'/releases/').casefold()):
            raise ValueError('Unexpected release URL')
        releases.append(dict(id=r['id'],tag=r['tag_name'],date=r['published_at'],url=r['html_url']))
    return dict(url=url,releases=releases)


def inspect_hashes(repo,revision):
    """Only read the pinned model API response. Never request a weight file."""
    if not REPO.fullmatch(repo) or not re.fullmatch('[a-f0-9]{40}',revision):
        raise ValueError('Expected a pinned model')
    url=HF+'/'+repo+'/revision/'+revision+'?blobs=true'
    obj,_=fetch(url)
    if obj['id'].casefold()!=repo.casefold() or obj['sha']!=revision:
        raise ValueError('Unexpected pinned revision')
    hashes=[]
    for file in obj['siblings']:
        if file['rfilename'].lower().endswith(('.safetensors','.bin','.ckpt','.pt','.pth','.gguf','.onnx','.h5')):
            sha=file.get('lfs',{}).get('sha256','')
            if not re.fullmatch('[a-f0-9]{64}',sha):
                return dict(url=url,hashes=[])
            hashes.append(sha)
    return dict(url=url,hashes=sorted(hashes))


def inspect_github_tip(repo,pin):
    """HARNet and HART publish files in Git, sometimes without a tagged release."""
    if not REPO.fullmatch(repo) or not re.fullmatch('[a-f0-9]{40}',pin):
        raise ValueError('Expected a pinned GitHub model')
    records,_=fetch('https://api.github.com/repos/'+repo+'/commits?per_page=1')
    sha=records[0]['sha']
    if not re.fullmatch('[a-f0-9]{40}',sha):raise ValueError('Invalid commit')
    return dict(head_sha=sha,catalog_pin=pin,url='https://github.com/'+repo+'/commit/'+sha)
