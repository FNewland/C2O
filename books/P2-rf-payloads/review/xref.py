import re,glob,os
V=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files=sorted(glob.glob(V+'/chapters/*.md'))
secs=set(); 
alltxt={}
for f in files:
    t=open(f).read(); alltxt[f]=t
    for m in re.finditer(r'^#{2,4} ([0-9A-F]+(?:\.[0-9]+)+) ',t,re.M): secs.add(m.group(1))
# figures
for f in files:
    t=alltxt[f]; b=os.path.basename(f)
    for m in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)',t):
        p=os.path.join(V,m.group(2))
        if not os.path.exists(p): print(b,'MISSING FIG FILE',m.group(2))
    caps=[c for c in re.findall(r'^\*\*Figure ([0-9A-F]+\.[0-9]+)\*\*',t,re.M)]
    tcaps=re.findall(r'^\*\*Table ([0-9A-F]+\.[0-9]+)\*\*',t,re.M)
    imgs=re.findall(r'!\[Figure ([0-9A-F]+\.[0-9]+)\]\(([^)]+)\)',t)
    for kind,lst in (('Figure',caps),('Table',tcaps)):
        if len(set(lst))!=len(lst): print(b,'DUP',kind,lst)
        def key(x): a,c=x.split('.'); return int(c)
        if lst!=sorted(lst,key=key): print(b,kind,'caption order',lst)
        # first-reference order (excluding captions)
        body=re.sub(r'^\*\*'+kind+r' [^*]*\*\*.*$','',t,flags=re.M)
        body=re.sub(r'!\[[^\]]*\]\([^)]*\)','',body)
        refs=[]
        for m in re.finditer(kind+r's? ([0-9A-F]+\.[0-9]+)((?:(?:,| and|–|-) ?[0-9A-F]+\.[0-9]+)*)',body):
            ids=[m.group(1)]+re.findall(r'[0-9A-F]+\.[0-9]+',m.group(2))
            for i in ids:
                if i not in refs: refs.append(i)
        chap=b[:2]
        own=[r for r in refs if r in lst]
        if own!=[x for x in lst if x in own]: print(b,kind,'first-ref order',own,'vs captions',lst)
        for x in lst:
            if x not in refs: print(b,kind,x,'never referenced in text')
        for r in refs:
            if r not in lst:
                # look elsewhere
                found=any(re.search(r'^\*\*'+kind+' '+re.escape(r)+r'\*\*',alltxt[g],re.M) for g in files)
                if not found: print(b,kind,r,'referenced but no caption anywhere')
    for fid,path in imgs:
        exp=f"fig_P2_{fid.split('.')[0]}_{fid.split('.')[1]}_"
        if exp not in path: print(b,'fig id/file mismatch',fid,path)
    for m in re.finditer(r'(?:Section|§) ?([0-9A-F]+(?:\.[0-9]+)+)',t):
        if m.group(1).rstrip('.') not in secs: print(b,'bad section ref',m.group(0))
    for m in re.finditer(r'Chapters? (\d+)',t):
        if int(m.group(1))>15: print(b,'bad chapter ref',m.group(0))
    for m in re.finditer(r'Appendix ([A-Z])\b',t):
        if m.group(1) not in 'ABCDEF': print(b,'bad appendix',m.group(0))
# figure files not referenced
used=set(re.findall(r'figures/out/([^)]+)',' '.join(alltxt.values())))
for p in glob.glob(V+'/figures/out/*.png'):
    if os.path.basename(p) not in used: print('UNUSED fig file',os.path.basename(p))
