"""Line art for the task and application pages, and the opening chart.

One rule holds across every drawing. The series you were given uses the current
text colour. Whatever the method adds or finds uses the accent (class "hit").
"""
from html import escape as e
import json
from math import exp, pi, sin
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEIGHT = 84


def line(points, extra=''):
    return f'<polyline{extra} points="' + ' '.join(f'{x:g},{y:.1f}' for x, y in points) + '"/>'


def curve(f, start, stop, step=4):
    return [(x, f(x)) for x in range(start, stop+1, step)]


def bump(x, centre, width):
    return exp(-((x-centre)/width)**2)


def wander(x):
    """A steady signal with a daily rhythm and some texture."""
    return 44 - 15*sin(x/15) - 6*sin(x/5.3+1) - 3*sin(x/2.9)


def rect(x, y, w, h, extra=''):
    return f'<rect{extra} x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/>'


HIT = ' class="hit"'
SOFT = ' class="soft"'
WASH = ' class="wash"'


def forecasting(width):
    cut = round(width*.62/4)*4
    f = lambda x: wander(x*240/max(width*.55, 240))
    ahead = curve(f, cut, width-4)
    reach = lambda x: 3+19*((x-cut)/(width-cut))**.6 if x > cut else 0
    fan = [(x, y-reach(x)) for x, y in ahead] + [(x, y+reach(x)) for x, y in reversed(ahead)]
    fan = '<polygon class="hit wash" points="' + ' '.join(f'{x:g},{y:.1f}' for x, y in fan) + '"/>'
    return (fan + line(curve(f, 2, cut)) + line(ahead, HIT)
            + f'<path class="soft" stroke-dasharray="2 5" d="M{cut} 4V80"/>')


def classification(width):
    beat = lambda x: 34 - 25*bump(x, 52, 5) + 12*bump(x, 62, 4) - 6*bump(x, 82, 8)
    roll = lambda x: 32 - 16*sin((x-134)/11)
    return (rect(2, 2, 108, 60, WASH) + rect(130, 2, 108, 60, ' class="hit wash"')
            + line(curve(beat, 12, 100, 3)) + line(curve(roll, 140, 228, 3), HIT)
            + '<path stroke-width="7" d="M10 75H46"/><path class="hit" stroke-width="7" d="M138 75H190"/>')


def clustering(width):
    early = lambda k: lambda x: 66 - (38+6*k)*bump(x, 72+5*k, 26) + 2*sin(x/7+k)
    late = lambda k: lambda x: 72 - (34+7*k)*bump(x, 172-5*k, 24) + 2*sin(x/6+k)
    return ''.join(line(curve(early(k), 2, 238), o) + line(curve(late(k), 2, 238), h)
                   for k, o, h in [(0, SOFT, ' class="hit soft"'), (2, SOFT, ' class="hit soft"'), (1, '', HIT)])


def anomaly(width):
    f = lambda x: 56 + (wander(x)-44)*.5 - 42*bump(x, 150, 6)
    return (line(curve(f, 2, 238, 3)) + line(curve(f, 137, 164, 3), HIT)
            + '<circle class="hit open" cx="150" cy="15" r="9"/>')


def imputation(width):
    dots = ''.join(f'<circle class="hit open" cx="{x}" cy="{wander(x):.1f}" r="3.6"/>' for x in range(104, 153, 12))
    return (rect(94, 3, 68, 78, ' class="hit wash"') + line(curve(wander, 2, 92, 3)) + line(curve(wander, 164, 238, 2)) + dots)


def similarity(width):
    motif = lambda x, c: -26*bump(x, c-8, 6) + 20*bump(x, c+6, 5) - 12*bump(x, c+17, 5)
    f = lambda x: 50 + 4*sin(x/6) + 3*sin(x/2.7) + motif(x, 52) + motif(x, 186)
    return (rect(28, 14, 50, 66, ' class="hit wash"') + rect(162, 14, 50, 66, ' class="hit wash"')
            + line(curve(f, 2, 238, 3)) + line(curve(f, 29, 77, 3), HIT) + line(curve(f, 163, 211, 3), HIT)
            + '<path class="hit" stroke-dasharray="2 5" d="M53 10Q120 -4 187 10"/>')


def exploratory(width):
    return (line(curve(lambda x: 62-.18*x-14*sin(x/9.5), 2, 238, 3))
            + '<path class="hit" d="M2 62L238 19"/>')


def wearables(width):
    out = ''
    for k, base in enumerate((16, 42, 68)):
        f = lambda x, k=k, b=base: b + 1.6*sin(x/3+k) - 11*bump(x, 150, 34)*sin(x/(3.6+k*.5)+k)
        out += line(curve(f, 2, 86, 2)) + line(curve(f, 86, 214, 2), HIT) + line(curve(f, 214, 238, 2))
    return out


def energy(width):
    load = lambda x: 58 - 24*bump(x, 82, 26) - 40*bump(x, 188, 24) - 5*sin(x/8)
    sun = lambda x: 80 - 50*max(0, sin(pi*(x-62)/116))
    area = '<polygon class="hit wash" points="62,80 ' + ' '.join(f'{x},{sun(x):.1f}' for x in range(62, 179, 4)) + ' 178,80"/>'
    return area + line(curve(sun, 62, 178), HIT) + line(curve(load, 2, 238)) + '<path class="soft" d="M2 80H238"/>'


def traffic(width):
    p = [(12, 62), (58, 24), (70, 70), (116, 46), (164, 14), (158, 72), (228, 40)]
    roads = [(0, 2), (1, 3), (2, 3), (2, 5), (3, 5), (1, 4), (5, 6)]
    route = [0, 1, 3, 4, 6]
    return (''.join(f'<path class="soft" d="M{p[a][0]} {p[a][1]}L{p[b][0]} {p[b][1]}"/>' for a, b in roads)
            + line([p[i] for i in route], HIT)
            + ''.join(f'<circle class="{"hit " if i in route else ""}open" cx="{x}" cy="{y}" r="5"/>' for i, (x, y) in enumerate(p)))


def healthcare(width):
    def f(x):
        y = 52
        for c in (44, 120, 196):
            y += -6*bump(x, c-20, 5) + 5*bump(x, c-6, 2.4) - 42*bump(x, c, 3) + 14*bump(x, c+6, 2.6) - 9*bump(x, c+24, 7)
        return y
    return line(curve(f, 2, 238, 1)[::2]) + line(curve(f, 108, 134, 1), HIT)


def finance(width):
    out, level = '', 70
    moves = [-12, 8, -17, -9, 14, 10, -21, -13, 11, -14, -10]
    for k, m in enumerate(moves):
        x, top = 12+k*21, min(level, level+m)
        kind = ' class="hit fill"' if m > 0 else ' class="fill"'
        out += (f'<path{HIT if m > 0 else ""} d="M{x+4} {top-6}V{top+abs(m)+7}"/>'
                f'<rect{kind} x="{x}" y="{top}" width="8" height="{abs(m)}" rx="1.5"/>')
        level += m
    return out


DRAWINGS = {
    'forecasting': forecasting, 'classification': classification, 'clustering': clustering,
    'anomaly-detection': anomaly, 'imputation': imputation, 'similarity-search': similarity,
    'exploratory-analysis': exploratory, 'wearables': wearables, 'energy': energy,
    'traffic': traffic, 'healthcare': healthcare, 'finance': finance,
}


def drawing(key, width=240):
    return (f'<svg class="wave" viewBox="0 0 {width} {HEIGHT}" preserveAspectRatio="xMinYMid meet" fill="none" stroke="currentColor" '
            f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{DRAWINGS[key](width)}</svg>')


# The opening chart draws one column of dots per hour, coloured by height like the
# rows of the TimeInfra sphere. Counts come from the UCI Bike Sharing dataset.
ROWS = 18
ROW_COLOURS = ['#AFABE2']*4 + ['#919EDF']*5 + ['#6E85C9']*5 + ['#465598']*4
SEEN_HOURS = 168


def opening_chart():
    rows = json.loads((ROOT/'data/opening_chart.json').read_text(encoding='utf-8'))
    counts = [r['cnt'] for r in rows]
    if len(counts) != 192 or rows[0]['t'] != '2012-12-03T00:00':
        raise ValueError('Unexpected opening chart data')
    unit = max(counts)/ROWS
    heights = [max(1, round(c/unit)) for c in counts]
    levels = []
    for level in range(ROWS):
        y, d, x = (ROWS-level)*10-5, '', 0
        while x < len(heights):
            if heights[x] <= level:
                x += 1
                continue
            first = x
            while x < len(heights) and heights[x] > level:
                x += 1
            # Round dashes of zero length become evenly spaced dots.
            d += f'M{first*10+5} {y}h{(x-first-1)*10+1}'
        levels.append(d)
    everything = ''.join(levels)
    size = f'viewBox="0 0 {len(counts)*10} {ROWS*10}" aria-hidden="true"'
    seen = ''.join(f'<path stroke="{c}" d="{d}"/>' for c, d in zip(ROW_COLOURS, levels))
    days = ''.join(f'<span>{e(name)} <b>{day}</b></span>'
                   for day, name in enumerate('Mon Tue Wed Thu Fri Sat Sun Mon'.split(), 3))
    return f"""<figure class="strip" id="strip">
<div class="strip-key" aria-hidden="true"><span>What the model can see</span><span>What it has to predict</span></div>
<div class="strip-view"><div class="strip-plot"><svg class="seen" {size}>{seen}</svg><svg class="ahead" {size}><path d="{everything}"/><path d="{everything}"/></svg>
<i class="cut" aria-hidden="true"></i><input type="range" id="cutoff" min="24" max="186" value="{SEEN_HOURS}" aria-label="Forecast start" hidden>
<div class="days" aria-hidden="true">{days}</div></div></div>
<figcaption>Bikes rented each hour in Washington, D.C., 3–10 December 2012. <span class="hint">Drag the line to move the forecast start.</span> <a href="resources.html#type=dataset&amp;q=Bike%20Sharing">Data: UCI Bike Sharing, CC BY 4.0</a></figcaption>
</figure>"""


def release_dots(records):
    """One dot per model version, stacked by release month."""
    months = {}
    for r in sorted(records, key=lambda r: (r['release_date'], r['id'])):
        year, month = (int(x) for x in r['release_date'][:7].split('-'))
        months.setdefault(year*12+month-1, []).append(r['id'])
    start, end = min(months)//12*12, max(months)
    tall = max(len(ids) for ids in months.values())
    dots = ''
    for month, ids in months.items():
        for level, key in enumerate(ids):
            colour = ROW_COLOURS[min(level*ROWS//tall, ROWS-1)]
            dots += (f'<circle data-dot="{e(key)}" cx="{(month-start)*10+5}" cy="{(tall-level)*10-5}" r="4" fill="{colour}"/>')
    width = (end-start+1)*10
    years = ''.join(f'<span style="left:{(y*12-start)*1000/width:.2f}%">{y}</span>' for y in range(start//12, end//12+1))
    return (f'<figure class="releases"><svg viewBox="0 0 {width} {tall*10}" aria-hidden="true">{dots}</svg>'
            f'<div class="years" aria-hidden="true">{years}</div>'
            f'<figcaption>{len(records)} model versions by month. Each dot is one version.</figcaption></figure>')


def week_dots(start, dates):
    """Seven columns, Monday to Sunday, with one dot per release."""
    days = ''
    for offset, name in enumerate('MTWTFSS'):
        day = start.fromordinal(start.toordinal()+offset).isoformat()
        days += '<span>' + '<i></i>'*dates.count(day) + f'<b>{name}</b></span>'
    return f'<div class="week" aria-hidden="true">{days}</div>'
