import re,glob,os,sys
VOL=str(__import__('pathlib').Path(__file__).resolve().parents[2])
os.chdir(VOL+'/chapters')
files=sorted(glob.glob('*.md'))
allfig={};alltab={}
for f in files:
    s=open(f).read()
    # images
    for m in re.finditer(r'!\[(Figure [\d.]+)\]\(([^)]+)\)',s):
        p=m.group(2); 
        if not os.path.exists(os.path.join(VOL,p)) and not os.path.exists(p): print(f,'MISSING FILE',p)
    caps=re.findall(r'^\*\*Figure (\d+)\.(\d+)\*\* —',s,re.M)
    tcaps=re.findall(r'^\*\*Table ([A-Z\d]+)\.(\d+)\*\* —',s,re.M)
    imgs=re.findall(r'!\[Figure (\d+)\.(\d+)\]',s)
    if [c for c in caps]!=[i for i in imgs]: print(f,'img/caption mismatch',imgs,caps)
    # order of first reference
    for kind,cap in (('Figure',caps),('Table',tcaps)):
        defined=[f"{a}.{b}" for a,b in cap]
        if defined!=sorted(defined,key=lambda x:[int(y) if y.isdigit() else y for y in x.split('.')]): print(f,kind,'caption order',defined)
        if len(set(defined))!=len(defined): print(f,kind,'duplicate',defined)
        refs=[]
        for m in re.finditer(kind+r's? ([A-Z\d]+\.\d+)',s):
            if m.group(1) not in refs: refs.append(m.group(1))
        own=[r for r in refs if r in defined]
        if own!=[d for d in defined if d in own]: print(f,kind,'first-ref order',own,'vs',defined)
        for d in defined:
            if d not in refs: print(f,kind,d,'never referenced')
        (allfig if kind=='Figure' else alltab).update({d:f for d in defined})
# cross refs anywhere
for f in files:
    s=open(f).read()
    for kind,D in (('Figure',allfig),('Table',alltab)):
        for m in re.finditer(kind+r's? ([A-Z\d]+\.\d+)',s):
            if m.group(1) not in D: print(f,'dangling',kind,m.group(1))
        for m in re.finditer(kind+r's ([A-Z\d]+\.\d+)(?: and|,| to|–) ([A-Z\d]+\.\d+)',s):
            if m.group(2) not in D: print(f,'dangling',kind,m.group(2))
# section refs
secs=set()
for f in files:
    for m in re.finditer(r'^#{2,3} ([A-Z\d]+\.\d+(?:\.\d+)?)',open(f).read(),re.M): secs.add(m.group(1))
for f in files:
    s=open(f).read()
    for m in re.finditer(r'(?:§|Section |Sections )([A-Z\d]+\.\d+(?:\.\d+)?)',s):
        if m.group(1) not in secs: print(f,'dangling section',m.group(1), s[max(0,m.start()-40):m.end()+10].replace('\n',' '))
# equations refs
for f in files:
    s=open(f).read()
    for m in re.finditer(r'Equation \(?([\d.]+)\)?',s): print(f,'eqref',m.group(1))
# headings format
for f in files:
    s=open(f).read().split('\n')
    print(f, s[0][:80])
