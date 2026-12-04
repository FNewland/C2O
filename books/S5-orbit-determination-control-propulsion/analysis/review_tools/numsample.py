import sys
MODE=sys.argv[1] if len(sys.argv)>1 else 'sample'
import re,glob,os,json,random,sys

exec(open(str(__import__('pathlib').Path(__file__).resolve().parent/'numcheck.py')).read().split('def corpus')[0])
VOL=str(__import__('pathlib').Path(__file__).resolve().parents[2])
prov=[]
def walk(o,path,f):
    if isinstance(o,dict):
        for k,v in o.items(): walk(v,path+'.'+str(k),f)
    elif isinstance(o,list):
        for i,v in enumerate(o[:200]): walk(v,path+f'[{i}]',f)
    elif isinstance(o,(int,float)) and not isinstance(o,bool): prov.append((float(o),os.path.basename(f)+':'+path.lstrip('.')))
for f in glob.glob(VOL+'/analysis/*.json'):
    try: walk(json.load(open(f)),'',f)
    except Exception as e: pass
for f in glob.glob(''+str(__import__('pathlib').Path(__file__).resolve().parent/'logs')+'/*.log'):
    t=open(f,errors='ignore').read()
    try: walk(json.loads(t[t.index('{'):t.rindex('}')+1]),'',f); continue
    except Exception: pass
    for i,line in enumerate(t.split('\n')):
        for m in re.finditer(r'-?\d+\.\d+(?:[eE][-+]?\d+)?',line): prov.append((float(m.group(0)),os.path.basename(f)+f' line {i+1}'))
random.seed(20261203)
picked=[]
for f in sorted(glob.glob(VOL+'/chapters/[01][0-9]_*.md')):
    s=open(f).read().split('\n## References')[0]
    if MODE=='summary': s=s.split('\n## Summary')[1].split('\n## Problems')[0] if '\n## Summary' in s else ''
    s='\n'.join(l if not l.startswith('#') else '' for l in s.split('\n'))
    nums=[n for n in parse_text_nums(s) if len(re.sub(r'[^0-9]','',n[3].split('×')[0]).lstrip('0'))>=3]
    smp=random.sample(nums,min(5,len(nums))) if MODE=='sample' else nums
    for v,d,e,txt,pos in smp:
        tol=0.5*10**(-d)*10**e*1.0001
        hits=[p for c,p in prov if abs(abs(c)-abs(v))<=tol]
        if not hits:
            for k,lab in ((1000,'x1e-3'),(0.001,'x1e3'),(100,'%'),(1/86400,'per day'),(86400,'/day'),(1/3.15576e7,'/yr')):
                hits=[p+' ('+lab+')' for c,p in prov if abs(abs(c)/k-abs(v))<=tol] or hits
                if hits: break
        line=s.count('\n',0,pos)+1
        ctx=s[max(0,pos-60):pos+len(txt)+10].replace('\n',' ')
        print(f"| {os.path.basename(f)[:2]}:{line} | {txt.strip()} | {hits[0] if hits else 'NOT FOUND'} | …{ctx}… |")
