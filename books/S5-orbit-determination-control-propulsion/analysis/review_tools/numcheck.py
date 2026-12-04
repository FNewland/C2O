import re,glob,os,json,sys,random
VOL=str(__import__('pathlib').Path(__file__).resolve().parents[2])
sup={'⁰':'0','¹':'1','²':'2','³':'3','⁴':'4','⁵':'5','⁶':'6','⁷':'7','⁸':'8','⁹':'9','⁻':'-'}
def parse_text_nums(s):
    out=[]
    s2=re.sub(r'(Figure|Figures|Table|Tables|Chapter|Chapters|Section|Sections|§§?|Problem|Problems|Worked example|Worked Example|Rev\.|Appendix|Equation|version|Version|\bv)\s*[A-Z]?[\d.]+(?:[–-][\d.]+)?','',s)
    s2=re.sub(r'\b(19|20)\d\d-\d\d(-\d\d)?','',s2)
    s2=re.sub(r'`[^`]*`','',s2)
    s2=re.sub(r'\[[A-Z][^\]]*\]','',s2)
    s2=re.sub(r'\*\*\d+\.\d+\*\*','',s2)
    for m in re.finditer(r'(?<![\w.])(-|−)?(\d{1,3}(?:[  ]\d{3})+|\d+)\.(\d+)(?:\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+))?',s2):
        sign=-1 if m.group(1) else 1
        ip=m.group(2).replace(' ','').replace(' ','')
        txt=ip+'.'+m.group(3)
        exp=0
        if m.group(4): exp=int(''.join(sup[c] for c in m.group(4)))
        v=sign*float(txt)*10**exp
        out.append((v,len(m.group(3)),exp,m.group(0),s.find(m.group(0).strip())))
    return out
def corpus():
    vals=[]
    files=glob.glob(VOL+'/analysis/*.json')+glob.glob(''+str(__import__('pathlib').Path(__file__).resolve().parent/'logs')+'/*.log')+glob.glob(VOL+'/analysis/NUMBERS_ch*.md')+[VOL+'/NUMBERS.md']
    for f in files:
        t=open(f,errors='ignore').read()
        for m in re.finditer(r'-?\d+\.?\d*(?:[eE][-+]?\d+)?',t):
            try: vals.append(float(m.group(0)))
            except: pass
        for v,_,_,_,_ in parse_text_nums(t): vals.append(v)
    return vals
C=corpus()
import bisect
Cs=sorted(set(C+[abs(x) for x in C]))
def match(v,dec,exp):
    tol=0.5*10**(-dec)*10**exp*1.0001
    for target in (v,abs(v)):
        i=bisect.bisect_left(Cs,target-tol)
        if i<len(Cs) and Cs[i]<=target+tol: return True
        # percent/scale: x100, /1000, *1000
        for k in (100,0.01,1000,0.001,60,1/60,86400,1/86400,3600,1/3600,365.25,1/365.25):
            t=target/k; tl=tol/k
            j=bisect.bisect_left(Cs,t-tl)
            if j<len(Cs) and Cs[j]<=t+tl: return 'scaled'
    return False
tot=0;ok=0;unm={}
for f in sorted(glob.glob(VOL+'/chapters/[01]*.md'))+sorted(glob.glob(VOL+'/chapters/9[1-6]*.md')):
    s=open(f).read()
    # drop references section
    s=s.split('\n## References')[0]
    nums=parse_text_nums(s); n=len(nums); k=0; u=[]
    for v,d,e,txt,pos in nums:
        r=match(v,d,e)
        if r: k+=1
        else:
            line=s.count('\n',0,pos)+1
            u.append((line,txt))
    tot+=n; ok+=k
    print(os.path.basename(f), n, 'numbers', k,'matched', len(u),'unmatched')
    unm[os.path.basename(f)]=u
json.dump(unm,open(''+str(__import__('pathlib').Path(__file__).resolve().parent/'unmatched.json')+'','w'),indent=0)
print('TOTAL',tot,ok)
