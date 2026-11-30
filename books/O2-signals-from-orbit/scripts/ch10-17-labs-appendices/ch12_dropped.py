# Fig 12.17: BPSK (RRC 0.35, 8 sps) loses 629 samples at symbol 400; Oerder-Meyr in sliding 64-symbol windows.
import numpy as np
from c12 import bpsk
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
sps=8; rng=np.random.default_rng(17)
y,a=bpsk(1200,sps,0.35,rng,mf=True)
y=y+rng.normal(size=len(y))*0.1
y=np.r_[y[:400*sps],y[400*sps+629:]]
W_=64*sps; cen=[];tau=[]
for s0 in range(0,len(y)-W_,4*sps):
    seg=y[s0:s0+W_]; X=np.sum(abs(seg)**2*np.exp(-2j*np.pi*np.arange(W_)/sps))
    tau.append(-np.angle(X)/(2*np.pi)); cen.append((s0+W_/2)/sps)
tau=np.array(tau); cen=np.array(cen)
print("before:",round(np.median(tau[cen<330]),3),"after:",round(np.median(tau[cen>470]),3),"expected after: 1-0.625 =",1-0.625)
fig,ax=plt.subplots(figsize=(W,2.2))
ax.plot(cen,tau,"o-",color=TEAL,ms=2.2,lw=0.9)
ax.axvline(400,color=MAG,ls="--",lw=1)
ax.text(410,-0.3,"629 samples (78.625 symbols,\n8.192 ms) missing here",color=MAG,fontsize=7.5)
ax.set_ylim(-0.6,0.6); ax.set_xlabel("symbol index in the recording"); ax.set_ylabel("timing phase (symbols)")
fig.tight_layout(); save(fig,"ch12_dropped")
