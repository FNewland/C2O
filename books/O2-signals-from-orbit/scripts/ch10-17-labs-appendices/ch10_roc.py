# Fig 10.3: ROC curves of an energy detector; theory lines, 8000-trial simulation dots (thresholds = quantiles of simulated noise).
import numpy as np
from scipy import stats
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(3)
pf=np.logspace(-5,0,300)
def roc(N,snr): return stats.ncx2.sf(stats.chi2.isf(pf,2*N),2*N,2*N*snr)
def sim(N,snr,pfs,M=8000):
    T0=np.sum(abs(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))**2,1)/2
    s=np.sqrt(snr)*np.exp(1j*rng.uniform(0,2*np.pi,(M,N)))
    T1=np.sum(abs(s+(rng.normal(size=(M,N))+1j*rng.normal(size=(M,N)))/np.sqrt(2))**2,1)
    th=np.quantile(T0,1-np.array(pfs))
    return [np.mean(T1>t) for t in th]
pfs=[1e-3,1e-2,1e-1,0.5]
cols=[GREY,ORANGE,TEAL,MAG]
lss=[(0,(1.2,1.2)),"--","-.","-"]; mks=["v","s","^","o"]   # >3 series: line style and marker as well as colour
fig,(a,b)=plt.subplots(1,2,figsize=(W,2.75),sharey=True)
for snrdb,c,ls,mk in zip([-9,-7,-5,-3],cols,lss,mks):
    snr=10**(snrdb/10); a.semilogx(pf,roc(64,snr),color=c,ls=ls,label=f"{snrdb} dB".replace("-","\u2212"))
    a.plot(pfs,sim(64,snr,pfs),mk,color=c,ms=3)
for N,c,ls,mk in zip([16,64,256,1024],cols,lss,mks):
    snr=10**(-0.9); b.semilogx(pf,roc(N,snr),color=c,ls=ls,label=f"N = {N}")
    b.plot(pfs,sim(N,snr,pfs),mk,color=c,ms=3)
    g=stats.chi2.isf(1e-3,2*N); print(N,"Pd@1e-3",round(stats.ncx2.sf(g,2*N,2*N*snr),4))
for ax in (a,b):
    ax.semilogx(pf,pf,color=LIGHT,lw=1.0,label="chance")
    ax.set_xlim(1e-5,1); ax.set_ylim(0,1.02); ax.set_xticks([1e-5,1e-3,1e-1]); ax.set_xlabel("Pfa (log scale)")
a.set_ylabel("Pd")
a.set_title("N = 64, four per-sample SNRs",fontsize=8); b.set_title("SNR −9 dB, four lengths",fontsize=8)
a.legend(loc="upper center",bbox_to_anchor=(0.5,-0.36),ncol=2,handlelength=1.2,columnspacing=0.8)
b.legend(loc="upper center",bbox_to_anchor=(0.5,-0.36),ncol=2,handlelength=1.2,columnspacing=0.8)
fig.tight_layout(w_pad=0.8); save(fig,"ch10_roc")
