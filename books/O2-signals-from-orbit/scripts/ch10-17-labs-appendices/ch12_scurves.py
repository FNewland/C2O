# Fig 12.5: Gardner and Mueller-Muller S-curves, BPSK RRC 0.35 (TX+MF), 6000 symbols; late = positive tau.
import numpy as np
from c12 import bpsk
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
sps=40; Ns=6000; rng=np.random.default_rng(5)
y0,a=bpsk(Ns,sps,0.35,rng,mf=True)
taus=np.linspace(-0.5,0.5,41)
def curves(esn0db):
    if esn0db is None: y=y0
    else:
        # noise through the matched filter: per-symbol-sample variance N0/2 with Es = 1
        from rrc import rrc
        h=rrc(0.35,sps,8); n=rng.normal(size=len(y0))*np.sqrt(sps*10**(-esn0db/10)/2)
        y=y0+np.convolve(n,h,'same')/np.sqrt(sps)
    g=[];mm=[]
    k=np.arange(20,Ns-20)
    for tau in taus:
        off=int(round(tau*sps))
        s=y[k*sps+off]; sm=y[k*sps+off-sps//2]; sp=y[(k-1)*sps+off]
        g.append(np.mean(sm*(sp-s)))
        d=np.sign(s); dp=np.sign(sp); mm.append(np.mean(dp*s-d*sp))
    return np.array(g),np.array(mm)
res={lab:curves(e) for lab,e in (("no noise",None),("Es/N0 10 dB",10),("Es/N0 3 dB",3))}
gn=np.abs(res["no noise"][0]).max(); mn=np.abs(res["no noise"][1]).max()
fig,(a1,a2)=plt.subplots(1,2,figsize=(W,2.5),sharey=True)
for (lab,(g,m)),c in zip(res.items(),[TEAL,ORANGE,MAG]):
    a1.plot(taus,g/gn,"-",color=c,label=lab); a2.plot(taus,m/mn,"-",color=c,label=lab)
for a_,t in ((a1,"Gardner\n2 samples/symbol, no decisions"),(a2,"Mueller–Müller\n1 sample/symbol, decisions")):
    a_.axhline(0,color=GREY,lw=0.6); a_.axvline(0,color=GREY,lw=0.6); a_.set_title(t,fontsize=7.5,fontweight="normal")
    a_.set_xlabel("timing error τ (symbols)\nlate is positive"); a_.set_xlim(-0.5,0.5)
a1.set_ylabel("mean detector output\n(normalised)"); a1.set_ylim(-1.15,1.15)
a2.legend(loc="lower left",borderaxespad=0.1,handlelength=1.2)
fig.tight_layout(w_pad=1.2); save(fig,"ch12_scurves")
