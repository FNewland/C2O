import re,glob,pathlib
V=pathlib.Path(__file__).resolve().parents[1]
heads=set(); eqs=set()
txt={}
for f in sorted((V/'chapters').glob('*.md')):
    s=f.read_text(); txt[f.name]=s
    for m in re.finditer(r'^#{2,4} ([A-Z0-9]+(?:\.\d+)+)',s,re.M): heads.add(m.group(1))
    for m in re.finditer(r'\\tag\{([^}]+)\}',s): eqs.add(m.group(1))
for n,s in txt.items():
    for m in re.finditer(r'§\s?([A-Z0-9]+(?:\.\d+)+)',s):
        ctx=s[max(0,m.start()-60):m.start()]
        if re.search(r'`|ECSS|CCSDS|manual|NPR|STD|\.md|\.yaml|O1|D1|S\d|HB|Rev|guide|\]|B-\d|Table [^ ]+ of|SOA|RFC|DO-178|NASA',ctx[-45:]): continue
        if m.group(1) not in heads: print(n, m.group(1), '...'+ctx[-50:].replace('\n',' '))
    for m in re.finditer(r'(?:Equation|Eq\.|eq\.) \(?(\d+\.\d+)\)?',s):
        if m.group(1) not in eqs: print('EQ',n,m.group(1))
print(len(heads),'headings',len(eqs),'tags')
