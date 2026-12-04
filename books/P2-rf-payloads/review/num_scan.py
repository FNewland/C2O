"""Scripted number cross-check: chapter numbers vs analysis JSON outputs and NUMBERS_ch*.md."""
import json,glob,re,os,sys,math,random
V=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
vals=[]
def flat(x):
    if isinstance(x,dict):
        for v in x.values(): yield from flat(v)
    elif isinstance(x,list):
        for v in x[:2000]: yield from flat(v)
    elif isinstance(x,bool): return
    elif isinstance(x,(int,float)): yield float(x)
    elif isinstance(x,str):
        for m in re.findall(r'-?\d+\.?\d*(?:e-?\d+)?',x):
            try: yield float(m)
            except: pass
for f in glob.glob(V+'/analysis/*.json'):
    vals+=list(flat(json.load(open(f))))
# logs (stdout of scripts)
for f in glob.glob(V+'/review/logs/*.log'):
    for m in re.findall(r'-?\d+\.\d+(?:e-?\d+)?|-?\d+',open(f).read()):
        try: vals.append(float(m))
        except: pass
vals=[v for v in vals if math.isfinite(v)]
avals=sorted(set(abs(v) for v in vals))
import bisect
def matches(x,dec):
    tol=0.5*10**(-dec)*1.0001
    cands=[x]
    # allow unit scalings
    for s in (1,1e3,1e-3,1e6,1e-6,1e9,1e-9,100,0.01,1e2):
        y=x*s; t=tol*s
        i=bisect.bisect_left(avals,y-t)
        if i<len(avals) and avals[i]<=y+t: return True
    return False
num_re=re.compile(r'(?<![\w.\-/])(\d{1,3}(?:[ ,]\d{3})+|\d+)(\.\d+)?(?![\w])')
res={}
for ch in sorted(sorted(glob.glob(V+"/chapters/[01]*.md"))+(sorted(glob.glob(V+"/analysis/NUMBERS_ch*.md")) if "--numbers" in sys.argv else [])):
    if '00_front' in ch: continue
    txt=open(ch).read()
    txt=re.sub(r'!\[.*?\]\(.*?\)','',txt)
    tot=hit=0; miss=[]
    for line in txt.split('\n'):
        if line.startswith('#') : continue
        for m in num_re.finditer(line):
            ip=m.group(1).replace(' ','').replace(',',''); fp=m.group(2) or ''
            s=ip+fp
            sig=len(s.replace('.','').lstrip('0'))
            if sig<3: continue
            x=float(s)
            if 1900<=x<=2030 and not fp: continue  # years
            dec=len(fp)-1 if fp else 0
            tot+=1
            if matches(x,dec): hit+=1
            else: miss.append((s,line[max(0,m.start()-50):m.end()+30]))
    res[os.path.basename(ch)]=(tot,hit,miss)
    print(f"{os.path.basename(ch):45s} numbers>=3sf {tot:4d} matched {hit:4d} ({100*hit/max(tot,1):.0f}%)")
if len(sys.argv)>1:
    for k,(t,h,m) in res.items():
        if sys.argv[1] in k:
            for s,c in m: print(s,'|',c.replace('\n',' '))
