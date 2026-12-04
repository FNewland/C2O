import re,glob,os
V=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
keys={}
def rows(f):
    for l in open(f):
        m=re.match(r'\|\s*\*{0,2}([A-Z][A-Z0-9\-]+)\*{0,2}\s*\|(.*)',l)
        if m and m.group(1) not in ('Key',): yield m.group(1), l
for k,l in rows(V+'/SOURCES.md'): keys[k]=l
extra={}
for f in glob.glob(V+'/analysis/SOURCES_ch*.md'):
    for k,l in rows(f): extra.setdefault(k,[]).append(os.path.basename(f))
cited={}
for f in sorted(glob.glob(V+'/chapters/*.md')):
    t=open(f).read()
    for grp in re.findall(r'\[([A-Z][A-Za-z0-9\-]+(?:[;,]\s*[A-Z][A-Za-z0-9\-]+)*)(?:[,;][^\]]*)?\]',t):
        for k in re.split(r'[;,]\s*',grp):
            k=k.strip()
            if re.fullmatch(r'[A-Z][A-Z0-9\-]{2,}',k) and k not in ('ASSUMPTION','EXTENSION','AUTHOR','TBC','RECHECK','NC','EOSAT','SOURCE'):
                cited.setdefault(k,set()).add(os.path.basename(f)[:2])
    for grp in re.findall(r'\[Source: ([^\]]*)\]',t):
        for k in re.findall(r'\b([A-Z][A-Z0-9\-]{3,})\b',grp):
            if k in keys or k in extra: cited.setdefault(k,set()).add(os.path.basename(f)[:2])
print('keys in SOURCES.md:',len(keys),' keys only in per-chapter files:',sorted(set(extra)-set(keys)))
print('cited:',len(cited))
for k in sorted(cited):
    if k not in keys: print('CITED NOT IN SOURCES.md:',k,sorted(cited[k]),'(in per-chapter)' if k in extra else '')
for k in sorted(keys):
    if k not in cited: print('IN SOURCES, NOT CITED:',k)
for k,l in keys.items():
    if re.search(r'unverif|RECHECK|not confirmed|unconfirmed',l,re.I): print('FLAG',k,':',re.search(r'(unverif\w*|RECHECK|not confirmed|unconfirmed)',l,re.I).group(0))
