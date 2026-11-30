# Fig 13.13: P(correct label) of the average-likelihood classifier (points, 200 frames per class and point, 256 symbols,
# phase and N0 known) against P(error-free uncoded 256-symbol frame) from the SER formulas (dashed).
import numpy as np
from scipy.special import logsumexp
from scipy.stats import norm
from c13 import QAM16
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(38)
C={"BPSK":np.array([1,-1])+0j,"QPSK":np.exp(1j*(np.pi/4+np.pi/2*np.arange(4))),"8PSK":np.exp(1j*np.pi/4*np.arange(8)),"16QAM":QAM16}
names=list(C); K=256; F=200; snr=np.arange(-12,9,1.0)
def ll(y,pts,N0): return np.sum(logsumexp(-abs(y[:,None]-pts[None,:])**2/N0,axis=1)-np.log(len(pts)))
rec={c:[] for c in names}
for s in snr:
    N0=10**(-s/10)
    for ci,c in enumerate(names):
        h=0
        for f in range(F):
            y=C[c][rng.integers(0,len(C[c]),K)]+np.sqrt(N0/2)*(rng.normal(size=K)+1j*rng.normal(size=K))
            h+= np.argmax([ll(y,C[d],N0) for d in names])==ci
        rec[c].append(h/F)
Q=norm.sf
def ser(c,es):
    if c=="BPSK": return Q(np.sqrt(2*es))
    if c=="QPSK": p=Q(np.sqrt(es)); return 2*p-p*p
    if c=="8PSK": return 2*Q(np.sqrt(2*es)*np.sin(np.pi/8))
    if c=="16QAM": p=1.5*Q(np.sqrt(es/5)); return 1-(1-p)**2
sg=np.linspace(-12,22,600)
def x90(xs,ys):
    i=np.argmax(np.array(ys)>=0.9); return xs[i-1]+(0.9-ys[i-1])*(xs[i]-xs[i-1])/(ys[i]-ys[i-1])
cols=dict(zip(names,[TEAL,ORANGE,GREY,MAG]))
mks=dict(zip(names,["o","s","^","D"]))   # >3 series: marker as well as colour
fig,ax=plt.subplots(figsize=(W,2.9))
for c in names:
    pf=(1-ser(c,10**(sg/10)))**K
    ax.plot(snr,rec[c],"-",marker=mks[c],color=cols[c],ms=2.8,lw=0.9,label=f"{c}: label correct")
    ax.plot(sg,pf,"--",color=cols[c],lw=1.0,label=f"{c}: frame error-free")
    print(f"{c}: 90% label at {x90(snr,rec[c]):+.1f} dB, 90% frame at {x90(sg,pf):+.1f} dB")
ax.axhline(0.9,color=GREY,ls=":",lw=0.7)
ax.set_xlabel("Es/N0 (dB)"); ax.set_ylabel("probability"); ax.set_ylim(-0.02,1.03); ax.set_xlim(-12,21)
ax.legend(loc="upper center",bbox_to_anchor=(0.45,-0.27),ncol=2,fontsize=7,columnspacing=1.0,handlelength=1.8)
fig.tight_layout(); save(fig,"ch13_classify_vs_decode")
