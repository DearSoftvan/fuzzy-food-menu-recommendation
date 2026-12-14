"""Local web interface. Run: python3 app.py. No additional packages required."""
from argparse import ArgumentParser
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs
from .fuzzy_model import calculate, fuzzify, NoActiveRuleError
from .menu_recommendation import load_menu, recommend, published_experiment, taste_category, conflicting_groups
from .visualization import membership_chart, surface_chart

STYLE = '''
*{box-sizing:border-box}body{margin:0;background:#f1f5f9;color:#18293d;font:15px/1.5 system-ui,sans-serif}main{max-width:1150px;margin:auto;padding:28px}h1{font-size:30px;margin:0 0 5px}h2{font-size:19px;margin:0 0 12px}h3{font-size:16px}p{margin:8px 0}small,.muted{color:#53677b}section{background:white;border:1px solid #dce4ed;border-radius:12px;padding:18px;margin:16px 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px}.grid section{margin:0}form{display:flex;flex-wrap:wrap;gap:14px;align-items:end}label{display:flex;flex-direction:column;gap:4px;font-weight:600;flex:1;min-width:135px}input,select,button,.button{font:inherit;border:1px solid #bbc9d6;border-radius:7px;padding:10px;background:white;color:inherit}button,.button{background:#155e75;color:white;border-color:#155e75;cursor:pointer;text-decoration:none;display:inline-block}a{color:#155e75}.metric{font-size:30px;font-weight:700;color:#155e75}.warn{background:#fff7e6;border-left:4px solid #b7791f;padding:10px 14px}.table-scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:8px;border-bottom:1px solid #e4eaf0;white-space:nowrap}th{color:#42566b}tr.active{background:#ecf7f4}svg{width:100%;max-height:310px;display:block}svg text{font:10px system-ui;fill:#42566b}code{font-size:13px}details summary{cursor:pointer;font-weight:600}footer{font-size:12px;color:#53677b;margin:20px 0}@media(max-width:600px){main{padding:12px}h1{font-size:24px}}
'''


def table(headers, rows):
    head = ''.join(f'<th scope="col">{escape(str(h))}</th>' for h in headers)
    body = ''.join('<tr'+(' class="active"' if active else '')+'>'+''.join(f'<td>{escape(str(v))}</td>' for v in cells)+'</tr>' for cells,active in rows)
    return f'<div class="table-scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def ranking_table(ranked):
    return table(['Rank','Food','Price (IDR)','Taste','Rating','Published Z','Gap'], [
        ((i,r['food'],f"{r['price_idr']:,}",r['taste'],r['rating'],f"{r['preference']:.2f}",f'{gap:.2f}'),False)
        for i,(r,gap) in enumerate(ranked,1)])


def page(query):
    price, rating, taste, model = 14000, 79, 61, 'example'
    error = ''
    try:
        price, rating, taste = (int(query.get(key,[str(default)])[0]) for key,default in [('price',14000),('rating',79),('taste',61)])
        model = query.get('model',['example'])[0]
        degrees = fuzzify(price, rating, taste, model)
    except (ValueError, TypeError) as exc:
        error = f'Invalid input: {exc}'
        price, rating, taste, model = 14000,79,61,'example'
        degrees = fuzzify(price,rating,taste,model)
    form = f'''<form method="get" action="/">
    <label>Price (IDR)<input name="price" type="number" min="0" max="50000" value="{price}" required></label>
    <label>Rating (0–100)<input name="rating" type="number" min="0" max="100" value="{rating}" required></label>
    <label>Taste (0–100)<input name="taste" type="number" min="0" max="100" value="{taste}" required></label>
    <label>Taste model<select name="model"><option value="example" {'selected' if model=='example' else ''}>Example reconstruction</option><option value="literal" {'selected' if model=='literal' else ''}>Literal range variant</option></select></label>
    <button type="submit">Run simulation</button><a class="button" href="/">Reset example</a></form>
    <p class="muted">Taste categories: 0–25 Sour · 26–50 Sweet · 51–75 Spicy · 76–100 Salty.</p>'''
    parts = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fuzzy Food Menu</title><style>', STYLE, '</style></head><body><main>',
             '<h1>Fuzzy Food Menu</h1><p class="muted">Tsukamoto inference simulator · Pranoto et al. (2026) · Academic reproduction</p>',
             '<section><h2>01 · Input parameters</h2>', form, '</section>',
             '<p class="warn">Rating/taste breakpoints are reconstructed hypotheses. Food scores are published Table 3 values, not recalculated. The interface does not claim full independent replication.</p>']
    if error:
        parts.append(f'<p class="warn">{escape(error)} — reference inputs restored.</p>')
    parts.append('<div class="grid">')
    for variable,point in [('Price',price),('Rating',rating),('Taste',taste)]:
        parts.append(f'<section><h2>{variable} memberships</h2>{membership_chart(variable,point,model)}</section>')
    parts.append('</div>')
    try:
        score, degrees, trace = calculate(price,rating,taste,model)
    except NoActiveRuleError as exc:
        parts.append(f'<section><h2>02 · Inference</h2><p class="warn">{escape(str(exc))} No recommendation generated.</p></section>')
    else:
        active = [r for r in trace if r.alpha>0]
        parts.append(f'<section><h2>02 · Tsukamoto inference</h2><div class="grid"><div><small>Calculated user score Z</small><div class="metric">{score:.2f}</div><p>{len(active)}/36 active rules · Taste category: {taste_category(taste)}</p><p>Σα = {sum(r.alpha for r in trace):.6f}<br>Σ(αz) = {sum(r.weighted_z for r in trace):.6f}</p><p>Z = Σ(αz) / Σα</p></div><div>{membership_chart("Output",score,model)}</div></div>')
        headers = ['Rule','Price','Rating','Taste','Consequent','α (MIN)','z','α × z']
        def rule_rows(items):
            return [((f'R{r.number:02}',r.price_set,r.rating_set,r.taste_set,'Recommended' if r.recommended else 'Not recommended',f'{r.alpha:.6f}',f'{r.z:.6f}',f'{r.weighted_z:.6f}'),r.alpha>0) for r in items]
        parts += ['<h3>Active rules</h3>',table(headers,rule_rows(active)), '<details><summary>Show all 36 rules</summary>',table(headers,rule_rows(trace)),'</details></section>']
        rows = load_menu(); ranked,count = recommend(rows,score,taste)
        parts.append(f'<section><h2>03 · Menu recommendations</h2><p>{count} candidates in the strict taste category; sorted by |published food Z − user Z|.</p>{ranking_table(ranked)}</section>')
        if (price,rating,taste)==(14000,79,61):
            parts.append(f'<section><h2>04 · Published experiment (Table 5)</h2><p>Reference user Z = 53.60. Current difference: {abs(score-53.60):.6f}.</p><p class="warn">Ayam Betutu is Salty in Table 3 but included in Table 5. This separate reproduction deliberately retains the published candidate list.</p>{ranking_table(published_experiment(rows,score)[:5])}</section>')
        parts.append(f'<p class="muted">Data audit: {len(rows)} published menu rows; {len(conflicting_groups(rows))} groups share recorded inputs but have different published scores. Numeric food taste values are absent.</p>')
    parts += [f'<section><h2>Decision surface · taste = {taste}</h2><p class="muted">31 × 31 simulated price/rating combinations. Grey indicates no active rule.</p>{surface_chart(taste,model)}</section>',
              '<footer>Model: fuzzy_model.py · Ranking: menu_recommendation.py · Charts: visualization.py · Interface: app.py<br>Source: <a href="https://doi.org/10.29100/jipi.v11i3.10175">10.29100/jipi.v11i3.10175</a></footer></main></body></html>']
    return ''.join(parts)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != '/':
            self.send_error(404); return
        try:
            content = page(parse_qs(url.query)).encode('utf-8')
        except (ValueError, KeyError, OSError) as exc:
            self.send_error(500, str(exc)); return
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Content-Length',str(len(content)))
        self.end_headers(); self.wfile.write(content)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8501)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),Handler) as server:
        print(f'Open http://127.0.0.1:{args.port} (Ctrl+C to stop)',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass


if __name__ == '__main__':
    main()
