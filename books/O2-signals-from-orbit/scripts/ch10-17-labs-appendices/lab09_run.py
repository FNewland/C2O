"""Run the Lab 9 simulations; writes lab09_results.json (BER points + thresholds)."""
import numpy as np, json, sys
from multiprocessing import Pool
from lab09_sim import *
CASES={
 "BPSK (coherent)":(sim_bpsk,{},np.arange(0,11,1.0)),
 "QPSK (coherent, Gray)":(sim_qpsk,{},np.arange(0,11,1.0)),
 "GMSK BT 0.3 (coherent, ideal sync)":(sim_gmsk_coh,{},np.arange(0,11,1.0)),
 "2-FSK h 1 (non-coherent)":(sim_ncfsk,{},np.arange(4,15,1.0)),
 "GFSK BT 0.5 h 0.5 (1-bit differential)":(sim_gmsk_dd,{"bt":0.5},np.arange(4,18,1.0)),
 "GMSK BT 0.3 (1-bit differential)":(sim_gmsk_dd,{"bt":0.3},np.arange(4,21,2.0)),
}
def point(args):
    name,e,seed=args
    f,kw,_=CASES[name]; rng=np.random.default_rng(seed)
    err=nb=0
    while err<150 and nb<3_000_000:
        ee,nn=f(e,100_000,rng,**kw); err+=ee; nb+=nn
    return name,e,err,nb
def need(es,ber,t):
    es=np.array(es); b=np.array(ber)
    for i in range(len(b)-1):
        if b[i]>=t>b[i+1] and b[i+1]>0:
            x=(np.log10(t)-np.log10(b[i]))/(np.log10(b[i+1])-np.log10(b[i])); return float(es[i]+x*(es[i+1]-es[i]))
    return float('nan')
if __name__=="__main__":
    jobs=[(n,float(e),1000+i*100+j) for i,n in enumerate(CASES) for j,e in enumerate(CASES[n][2])]
    with Pool(8) as p: res=p.map(point,jobs)
    out={}
    for n in CASES:
        pts=sorted((e,err/nb,err,nb) for nn,e,err,nb in res if nn==n)
        es=[q[0] for q in pts]; ber=[q[1] for q in pts]
        out[n]={"es":es,"ber":ber,"err":[q[2] for q in pts],"need_1e3":need(es,ber,1e-3),"need_1e4":need(es,ber,1e-4),"need_5e5":need(es,ber,5e-5)}
        print(f"{n:42s} 1e-3 {out[n]['need_1e3']:6.2f}  1e-4 {out[n]['need_1e4']:6.2f}  5e-5 {out[n]['need_5e5']:6.2f}")
    json.dump(out,open("lab09_results.json","w"),indent=1)
