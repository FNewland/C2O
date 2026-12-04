import re,pathlib
V=pathlib.Path(__file__).resolve().parents[1]
src=(V/'SOURCES.md').read_text()+(V/'analysis/SOURCES_ch07.md').read_text()
entries={}
for line in src.splitlines():
    m=re.match(r'^\| ([A-Z0-9][A-Za-z0-9.\-]+) \| (.*)$',line)
    if m and m.group(1)!='Key': entries[m.group(1)]=line
cites={}
for f in sorted((V/'chapters').glob('*.md')):
    for k in re.findall(r'\[([A-Z][A-Za-z0-9.\-]+(?:[;,] ?[A-Z][A-Za-z0-9.\-]+)*)\]', f.read_text()):
        for kk in re.split(r'[;,] ?',k):
            if re.match(r'^(EXTENSION|ASSUMPTION|Source)',kk) or re.fullmatch(r'[A-Z]-?\d+',kk): continue
            cites.setdefault(kk,set()).add(f.name[:2])
missing=[k for k in cites if k not in entries]
print('cited keys',len(cites),'entries',len(entries))
print('MISSING',sorted((k,sorted(cites[k])) for k in missing))
for k in sorted(cites):
    if k in entries:
        st=entries[k]
        if re.search(r'\bR\b|RECHECK|unverified|not (?:yet )?(?:verified|found)',st.split('|')[-3] if st.count('|')>4 else st, re.I): print('STATUS', k, '|', st.split('|')[-3].strip()[:60])
print('UNCITED', sorted(set(entries)-set(cites)))
