"""Sample numbers from NUMBERS_ch*.md, check presence in chapter text and in script JSON output."""
import re, json, glob, pathlib, sys
V = pathlib.Path(__file__).resolve().parents[1]
CH = {int(re.match(r'(\d+)_', p.name).group(1)): p for p in (V/'chapters').glob('[01]*.md') if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 16}
def flat(o, acc):
    if isinstance(o, dict): [flat(v, acc) for v in o.values()]
    elif isinstance(o, (list, tuple)): [flat(v, acc) for v in o]
    elif isinstance(o, bool): pass
    elif isinstance(o, (int, float)): acc.append(float(o))
    elif isinstance(o, str):
        for m in re.findall(r'-?\d+(?:\.\d+)?', o): acc.append(float(m))
    return acc
def norm(t):
    t = t.replace(' ', ' ').replace(' ', ' ').replace(' ', ' ')
    t = re.sub(r'(?<=\d) (?=\d{3}\b)', '', t)  # 1 755.4 -> 1755.4
    t = re.sub(r'(?<=\d),(?=\d{3}\b)', '', t)
    return t.replace('−', '-')
res = []; total = 0
for n, chp in sorted(CH.items()):
    nf = V/'analysis'/f'NUMBERS_ch{n:02d}.md'
    if not nf.exists(): continue
    text = norm(chp.read_text())
    jv = []
    for j in glob.glob(str(V/'analysis'/f'ch{n:02d}_*.json')) + [str(V/'analysis'/'00_baseline_check.json')]:
        try: flat(json.load(open(j)), jv)
        except Exception as e: print('JSONERR', j, e)
    for line in nf.read_text().splitlines():
        if not line.startswith('|') or '---' in line: continue
        cells = [c.strip() for c in line.strip('|').split('|')]
        if len(cells) < 3 or cells[0] in ('Quantity', '#'): continue
        val = norm(cells[1]).replace('**', '')
        for tok in re.findall(r'-?\d+(?:\.\d+)?', val):
            if len(tok.strip('-').replace('.', '')) < 2: continue
            total += 1
            x = float(tok); d = len(tok.split('.')[1]) if '.' in tok else 0
            in_text = re.search(r'(?<![\d.])' + re.escape(tok.lstrip('-')) + r'(?![\d])', text) is not None
            in_json = any(abs(v - x) <= 0.5 * 10 ** -d + 1e-9 or abs(abs(v) * 100 - abs(x)) <= 0.5 * 10 ** -d + 1e-9 or abs(v/100 - x) <= 0.5*10**-d for v in jv)
            res.append((n, cells[0][:50], tok, in_text, in_json))
print('tokens checked', total)
for n in sorted({r[0] for r in res}):
    rs = [r for r in res if r[0] == n]
    print(f'ch{n:02d}: {len(rs)} tokens, not-in-text {sum(not r[3] for r in rs)}, not-in-json {sum(not r[4] for r in rs)}')
if '-v' in sys.argv:
    for r in res:
        if not (r[3] and r[4]): print(r)
