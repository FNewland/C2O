# Fig 10.5: Pd of an 835-symbol BPSK burst (random carrier phase) at Pfa=1e-3 for four levels of knowledge.
import numpy as np
from scipy import stats, optimize
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
K=835; L=32; pfa=1e-3
es=np.linspace(-30,2,400); s=10**(es/10)
def pd_corr(snr,k,p): return stats.ncx2.sf(stats.chi2.isf(p,2),2,2*k*snr)       # 2|C|^2/sigma^2, 2 dof
def pd_ed(snr): return stats.ncx2.sf(stats.chi2.isf(pfa,2*K),2*K,2*K*snr)        # 1670 dof
rng=np.random.default_rng(5); M=2000
def sim_mf(db):
    snr=10**(db/10); b=rng.choice([-1,1],(M,K)); ph=np.exp(1j*rng.uniform(0,2*np.pi,(M,1)))
    x=np.sqrt(snr)*b*ph+(rng.normal(size=(M,K))+1j*rng.normal(size=(M,K)))/np.sqrt(2)
    C=np.sum(x*b,1); return np.mean(2*abs(C)**2/K>stats.chi2.isf(pfa,2))
def sim_ed(db):
    snr=10**(db/10); b=rng.choice([-1,1],(M,K)); ph=np.exp(1j*rng.uniform(0,2*np.pi,(M,1)))
    x=np.sqrt(snr)*b*ph+(rng.normal(size=(M,K))+1j*rng.normal(size=(M,K)))/np.sqrt(2)
    return np.mean(2*np.sum(abs(x)**2,1)>stats.chi2.isf(pfa,2*K))
curves=[("whole burst known (835 symbols): matched filter",lambda v:pd_corr(v,K,pfa),TEAL,"-"),
        ("nothing known but the cell: energy detector",pd_ed,MAG,"-."),
        ("32-symbol preamble known, start known",lambda v:pd_corr(v,L,pfa),ORANGE,"-"),
        ("preamble known, start searched over 1000 positions",lambda v:pd_corr(v,L,pfa/1000),ORANGE,"--")]
fig,ax=plt.subplots(figsize=(W,2.9))
for lab,f,c,ls in curves:
    ax.plot(es,f(s),color=c,ls=ls,label=lab)
    x90=10*np.log10(optimize.brentq(lambda v:f(v)-0.9,1e-5,10)); print(f"{lab}: Pd=0.9 at {x90:.2f} dB")
mfx=[-22,-21,-20,-19]; edx=[-10,-9,-8,-7]
ax.plot(mfx,[sim_mf(d) for d in mfx],"o",color=TEAL)
ax.plot(edx,[sim_ed(d) for d in edx],"o",color=MAG)
ax.axhline(0.9,color=GREY,ls=":",lw=0.7)
ax.set_xlim(-30,2); ax.set_ylim(-0.02,1.03)
ax.set_xlabel("Es/N0 per symbol (dB)"); ax.set_ylabel(r"Pd at Pfa = 10$^{-3}$")
ax.legend(loc="upper center",bbox_to_anchor=(0.45,-0.31),ncol=1,handlelength=2.2,borderaxespad=0)
fig.tight_layout(); save(fig,"ch10_know")
