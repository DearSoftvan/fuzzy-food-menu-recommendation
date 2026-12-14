"""Presentation-only SVG graphics; all membership and inference maths from fuzzy_model."""
from html import escape
from functools import lru_cache
from .fuzzy_model import DOMAINS, OUTPUT_LOW, OUTPUT_HIGH, memberships, calculate, NoActiveRuleError

COLORS = ('#087e8b', '#b56c13', '#6555ba', '#b43c66')


def membership_chart(variable, point, model='example'):
    lo, hi = DOMAINS[variable]
    x = lambda v: 44 + (v-lo)/(hi-lo)*330
    y = lambda v: 151 - v*123
    samples = [lo+(hi-lo)*i/400 for i in range(401)]
    values = [memberships(variable, v, model) for v in samples]
    selected = memberships(variable, point, model)
    parts = [f'<svg viewBox="0 0 400 205" role="img" aria-label="{escape(variable)} membership functions">']
    for v in (0, .25, .5, .75, 1):
        parts.append(f'<path d="M44 {y(v)} H374" stroke="#dbe3eb"/><text x="36" y="{y(v)+4}" text-anchor="end">{v:g}</text>')
    for i in range(5):
        v = lo+(hi-lo)*i/4
        parts.append(f'<text x="{x(v)}" y="167" text-anchor="middle">{v:g}</text>')
    parts.append('<path d="M44 28 V151 H374" fill="none" stroke="#46566a"/>')
    parts.append(f'<path d="M{x(point)} 24 V151" stroke="#36465c" stroke-dasharray="4 4"/>')
    for i, (label, degree) in enumerate(selected.items()):
        color = COLORS[i]
        coords = ' '.join(f'{x(v):.2f},{y(m[label]):.2f}' for v,m in zip(samples,values))
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2.4"/>')
        parts.append(f'<circle cx="{x(point)}" cy="{y(degree)}" r="4" fill="{color}" stroke="white"/>')
        lx = 48 + (i%2)*170; ly = 183 + (i//2)*14
        parts.append(f'<circle cx="{lx}" cy="{ly-4}" r="4" fill="{color}"/><text x="{lx+9}" y="{ly}">{escape(label)}: {degree:.3f}</text>')
    return ''.join(parts) + '</svg>'


@lru_cache(maxsize=8)
def surface_chart(taste, model):
    # 2D heatmap of a decision surface; no independent fuzzy implementation.
    n = 31
    cells = []
    for j in range(n):
        for i in range(n):
            price = 50000*i/(n-1); rating = 100*j/(n-1)
            try:
                z, _, _ = calculate(price, rating, taste, model)
                level = max(0, min(1, (z-OUTPUT_LOW)/(OUTPUT_HIGH-OUTPUT_LOW)))
                color = f'hsl({220-175*level:.1f},65%,{35+35*level:.1f}%)'
            except NoActiveRuleError:
                color = '#cbd5e1'
                z = None
            label = 'undefined' if z is None else f'{z:.2f}'
            cells.append(f'<rect x="{46+i*9}" y="{20+(n-1-j)*6}" width="9" height="6" fill="{color}"><title>Price {price:.0f}, rating {rating:.0f}, Z {label}</title></rect>')
    return ('<svg viewBox="0 0 400 245" role="img" aria-label="Price and rating decision surface">'
            + ''.join(cells) + '<text x="40" y="25" text-anchor="end">100</text><text x="40" y="205" text-anchor="end">0</text>'
            '<text x="46" y="222">0</text><text x="325" y="222" text-anchor="end">50000</text><text x="185" y="239" text-anchor="middle">Price (IDR)</text>'
            '<text transform="translate(12 125) rotate(-90)" text-anchor="middle">Rating</text>'
            '<defs><linearGradient id="scale"><stop stop-color="hsl(220,65%,35%)"/><stop offset="1" stop-color="hsl(45,65%,70%)"/></linearGradient></defs>'
            f'<rect x="343" y="38" width="44" height="9" fill="url(#scale)"/><text x="343" y="60">{OUTPUT_LOW:g}</text><text x="387" y="60" text-anchor="end">{OUTPUT_HIGH:g}</text><text x="365" y="75" text-anchor="middle">Z</text>'
            '<rect x="343" y="97" width="10" height="10" fill="#cbd5e1"/><text x="343" y="121">No rule</text></svg>')
