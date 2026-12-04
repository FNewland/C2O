import re, pathlib
V = pathlib.Path(__file__).resolve().parents[1]
files = sorted((V/'chapters').glob('*.md'))
figs, tabs, eqs = {}, {}, {}
allt = {}
for f in files:
    t = f.read_text(); allt[f.name] = t
    for m in re.finditer(r'!\[Figure ([A-Z0-9]+)\.(\d+)\]\(([^)]+)\)', t):
        k = f'{m.group(1)}.{m.group(2)}'; figs.setdefault(k, []).append((f.name, m.group(3)))
        if not (V/m.group(3)).exists(): print('MISSING FILE', f.name, m.group(3))
    for m in re.finditer(r'^\*\*Figure ([A-Z0-9]+\.\d+)\*\* — ', t, re.M):
        pass
    for m in re.finditer(r'^(?:> )?\*\*Table ([A-Z0-9]+)\.(\d+)\*\*', t, re.M):
        tabs.setdefault(f'{m.group(1)}.{m.group(2)}', []).append(f.name)
    for m in re.finditer(r'\\tag\{([^}]+)\}|^\$\$.*\((\d+\.\d+)\)\s*\$\$', t, re.M):
        pass
for k, v in figs.items():
    if len(v) > 1: print('DUP FIG', k, v)
for k, v in tabs.items():
    if len(v) > 1: print('DUP TAB', k, v)
# per-file numbering & order of first reference
for f in files:
    t = allt[f.name]
    m = re.match(r'(\d+)_', f.name); 
    defs_f = [x for x in re.findall(r'!\[Figure ([A-Z0-9]+\.\d+)\]', t)]
    defs_t = re.findall(r'^(?:> )?\*\*Table ([A-Z0-9]+\.\d+)\*\*', t, re.M)
    for kind, defs in (('Figure', defs_f), ('Table', defs_t)):
        nums = [int(d.split('.')[1]) for d in defs]
        if nums != list(range(1, len(nums)+1)): print('NUMBERING', f.name, kind, defs)
        prefixes = {d.split('.')[0] for d in defs}
        if len(prefixes) > 1: print('PREFIX MIX', f.name, kind, prefixes)
        # first mention (excluding the def/caption) order
        firsts = []
        for d in defs:
            pos = [mm.start() for mm in re.finditer(rf'(?<![\[*]){kind} {re.escape(d)}(?!\d)', t)]
            cap = [mm.start() for mm in re.finditer(rf'\*\*{kind} {re.escape(d)}\*\*', t)]
            pos = [p for p in pos if all(abs(p-c) > 3 for c in cap)]
            if not pos: print('NEVER REFERENCED IN TEXT', f.name, kind, d)
            firsts.append(min(pos) if pos else 10**9)
        if firsts != sorted(firsts): print('ORDER of first ref', f.name, kind, list(zip(defs, firsts)))
    # caption format
    for mm in re.finditer(r'!\[Figure ([A-Z0-9]+\.\d+)\]\([^)]+\)\n\n?(.*)', t):
        if not mm.group(2).startswith(f'**Figure {mm.group(1)}** — '): print('CAPTION FMT', f.name, mm.group(1), mm.group(2)[:60])
    for mm in re.finditer(r'^\*\*Table ([A-Z0-9]+\.\d+)\*\*(.*)\n\n?(.*)', t, re.M):
        if not mm.group(2).startswith(' — '): print('TAB CAPTION FMT', f.name, mm.group(1), mm.group(2)[:40])
        if not mm.group(3).startswith('|'): print('TAB NOT FOLLOWED BY TABLE', f.name, mm.group(1), mm.group(3)[:50])
# references to non-existent figs/tables anywhere
for f in files:
    t = allt[f.name]
    for kind, pool in (('Figure', figs), ('Table', tabs)):
        for mm in re.finditer(rf'{kind}s? ([A-Z0-9]+\.\d+)', t):
            if mm.group(1) not in pool: print('DANGLING', f.name, kind, mm.group(1))
        for mm in re.finditer(rf'{kind}s ([A-Z0-9]+\.\d+)(?:,? (?:and|to|–|-) | ?– ?|, )([A-Z0-9]+\.\d+)', t):
            if mm.group(2) not in pool: print('DANGLING2', f.name, kind, mm.group(2))
print('figs', len(figs), 'tables', len(tabs))
used = {pathlib.Path(p).name for v in figs.values() for _, p in v}
for p in (V/'figures/out').glob('*.png'):
    if p.name not in used: print('UNUSED FIG FILE', p.name)
