import json,sys,glob,os,math
def walk(a,b,p=""):
    if isinstance(a,dict):
        for k in set(a)|set(b if isinstance(b,dict) else {}):
            if not isinstance(b,dict) or k not in a or k not in b: print("KEY",p+"/"+str(k)); continue
            walk(a[k],b[k],p+"/"+str(k))
    elif isinstance(a,list):
        if not isinstance(b,list) or len(a)!=len(b): print("LEN",p); return
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,p+f"[{i}]")
    elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
        if a!=b and not (abs(a-b)<=1e-9*max(abs(a),abs(b),1e-300)): print("NUM",p,a,b)
    elif a!=b: print("VAL",p,str(a)[:60],str(b)[:60])
for f in sorted(glob.glob(sys.argv[1]+"/*.json")):
    g=os.path.join(sys.argv[2],os.path.basename(f))
    if not os.path.exists(g): print("MISSING",g); continue
    print("==",os.path.basename(f)); walk(json.load(open(f)),json.load(open(g)))
