# Fig 11.14: mean of 300 SNR estimates per point; 835 symbols of constant-envelope signal (1 sample/symbol),
# noise reference 4x as long. M2M4 (blind), on/off with negatives clipped, on/off on the loudest of 50 windows.
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
K=835; R=300; rng=np.random.default_rng(14)
tr=np.arange(-15,11,1.0)
def cn(*s): return (rng.normal(size=s)+1j*rng.normal(size=s))/np.sqrt(2)
m24=[];onoff=[];loud=[]
for sdb in tr:
    s=10**(sdb/10)
    y=np.sqrt(s)*np.exp(1j*rng.uniform(0,2*np.pi,(R,K)))+cn(R,K)       # constant envelope, random phases
    nref=cn(R,4*K)
    M2=np.mean(abs(y)**2,1); M4=np.mean(abs(y)**4,1)
    S=np.sqrt(np.clip(2*M2**2-M4,0,None)); N=M2-S
    m24.append(10*np.log10(np.mean(np.clip(S/N,1e-3,None))))
    Pn=np.mean(abs(nref)**2,1)
    est=np.clip(M2/Pn-1,1e-3,None); onoff.append(10*np.log10(np.mean(est)))
    # 50 candidate windows: one holds the signal, 49 are noise; keep the loudest
    cand=np.mean(abs(cn(R,49,K))**2,2); best=np.maximum(M2,cand.max(1))
    loud.append(10*np.log10(np.mean(np.clip(best/Pn-1,1e-3,None))))
for a,b,c,d in zip(tr,m24,onoff,loud):
    if a in (-15,-12,-9,-6,0): print(a,round(b,2),round(c,2),round(d,2))
fig,ax=plt.subplots(figsize=(W,2.6))
ax.plot(tr,tr,color=INK,lw=0.8,label="truth")
ax.plot(tr,m24,"o-",color=TEAL,ms=2.8,label="M2M4 (blind, burst samples only)")
ax.plot(tr,onoff,"s-",color=ORANGE,ms=2.8,label="on/off, negatives clipped")
ax.plot(tr,loud,"^-",color=MAG,ms=2.8,label="on/off on the loudest of 50 windows")
ax.set_xlabel("true SNR per symbol, Es/N0 (dB)"); ax.set_ylabel("mean estimate (dB)")
ax.set_xlim(-15.5,10.5); ax.set_ylim(-16,11)
ax.legend(loc="upper left",borderaxespad=0.1)
fig.tight_layout(); save(fig,"ch11_snr_bias")
