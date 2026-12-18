"""Build the static guide and the homepage's task links. No network or packages needed."""
import re
from html import escape
from string import Template
from urllib.parse import urlsplit
from timeline import github_star


def render(catalog, home, template, by):
    tools = catalog["tools"]
    tasks = {t["id"]: t for t in catalog["tasks"]}
    
    if len(tasks) != len(catalog["tasks"]) or "all" in tasks:
        raise ValueError("Task IDs must be unique. 'all' is reserved.")
    if set(tools) != {k for task in tasks.values() for k in task["choices"]}:
        raise ValueError("Every tool needs a task and every task entry needs a tool.")
    
    def href(url):
        if not ((urlsplit(url).scheme == "https" and urlsplit(url).netloc) or url == "explore.html#forecast"):
            raise ValueError(url)
        return escape(url)
    
    def home_url(anchor):
        if not re.fullmatch("[a-z0-9-]+", anchor) or ('id="' + anchor + '"') not in home:
            raise ValueError("Missing homepage anchor " + anchor)
        return "index.html#" + anchor
    
    def release(name):
        return by[tools[name]['resource_id']]['release_date']

    def identity(name):
        info = tools[name]
        resource = by[info['resource_id']]
        origin = 'Community'
        if info.get("local"):
            origin = f'<a href="{home_url(info["local"])}">TimeInfra</a>'
        repo = href(info["repo"])
        owner = escape(info["owner"])
        label = escape(name)
        title = f'<a href="{href(resource["url"])}">{label} docs ↗</a>' if resource.get('documentation') else label
        marker = ' data-affiliated' if resource['affiliated'] else ''
        action = github_star(resource) or f'<a class="source" href="{repo}" aria-label="{label} repository, {owner}">{owner} ↗</a>'
        return (f'<div class="identity"{marker}><strong>{title}</strong><span>{release(name)[:4]} · {origin}</span>'
                f'{action}</div>')
    
    def task_panel(t):
        task_id = t["id"]
        rows = []
        for name in sorted(t["choices"], key=release, reverse=True):
            reason, method, url = t["choices"][name]
            arrow = "↗" if url.startswith("https:") else "→"
            rows.append(f'<tr><th scope="row">{identity(name)}</th><td>{escape(reason)}</td>'
                        f'<td><a class="method" href="{href(url)}">{escape(method)}&nbsp;{arrow}</a></td></tr>')
        related = ""
        return f"""<article class="panel" id="{task_id}">
            <h2>{escape(t["title"])}</h2>
            <p class="example">{escape(t["example"])}</p>
            <table aria-label="{escape(t['name'])}">
              <thead><tr><th scope="col">Tool &amp; source</th><th scope="col">When to use it</th><th scope="col">Start here</th></tr></thead>
              <tbody>{''.join(rows)}</tbody>
            </table>
            <div class="check"><strong>Research note</strong><p>{escape(t["note"])}</p>{related}</div>
          </article>"""
    
    def index_row(name):
        links, terms = [], [name, tools[name]["owner"], "TimeInfra" if tools[name].get("local") else "community"]
        for key, task in tasks.items():
            if name in task["choices"]:
                reason, method, guide = task["choices"][name]
                arrow = "↗" if guide.startswith("https:") else "→"
                links.append(f'<div><a href="#{key}">{escape(task["name"])} →</a>'
                             f'<a class="direct" href="{href(guide)}">{escape(method)}&nbsp;{arrow}</a></div>')
                terms.extend([key, task["name"], reason, method])
        return (f'<li data-terms="{escape(" ".join(terms))}">{identity(name)}'
                f'<div class="uses">{"".join(links)}</div></li>')
    
    links, options = [], []
    for key, task in tasks.items():
        if not re.fullmatch("[a-z][a-z0-9-]*", key):
            raise ValueError(key)
        name = escape(task["name"])
        links.append(f'<a href="#{key}">{name} <span>{len(task["choices"])}</span></a>')
        options.append(f'<option value="{key}">{name}</option>')
    
    n_local = sum("local" in value for value in tools.values())
    page = Template(template).substitute(
        tool_count=len(tools), outside_count=len(tools)-n_local, inside_count=n_local,
        reviewed=escape(catalog["reviewed"]), task_links="\n        ".join(links),
        options="".join(options), panels="\n      ".join(map(task_panel, tasks.values())),
        index_rows="\n".join(map(index_row, sorted(tools, key=release, reverse=True))))
    return page
