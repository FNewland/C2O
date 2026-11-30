# Fig 13.10: average-likelihood classifier (phase known / 20 deg wrong) vs nearest-cumulant-point classifier;
# 256 symbol samples per frame (unit-energy symbols + complex AWGN, genie timing), 400 frames per class and point.
import numpy as np
from scipy.special import logsumexp
from c13 import QAM16
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(37)
C={"BPSK":np.array([1,-1])+0j,"QPSK":np.exp(1j*(np.pi/4+np.pi/2*np.arange(4))),"8PSK":np.exp(1j*np.pi/4*np.arange(8)),"16QAM":QAM16}
names=list(C); theory={"BPSK":(1,2,-2),"QPSK":(0,1,-1),"8PSK":(0,0,-1),"16QAM":(0,0.68,-0.68)}
snr=np.arange(-6,17,1); F=400; K=256
def ll(y,pts,N0): return np.sum(logsumexp(-abs(y[:,None]-pts[None,:])**2/N0,axis=1)-np.log(len(pts)))
acc={"ok":[],"bad":[],"cum":[]}
for s in snr:
    N0=10**(-s/10); hits={"ok":0,"bad":0,"cum":0}
    for ci,c in enumerate(names):
        for f in range(F):
            y=C[c][rng.integers(0,len(C[c]),K)]*np.exp(1j*rng.uniform(0,2*np.pi)*0)+np.sqrt(N0/2)*(rng.normal(size=K)+1j*rng.normal(size=K))
            hits["ok"]+= np.argmax([ll(y,C[d],N0) for d in names])==ci
            yb=y*np.exp(1j*np.radians(20))
            hits["bad"]+= np.argmax([ll(yb,C[d],N0) for d in names])==ci
            yr=y*np.exp(1j*rng.uniform(0,2*np.pi))            # cumulants need no phase: give them a random one
            S=np.mean(abs(yr)**2)-N0; c20=np.mean(yr**2); c40=np.mean(yr**4)-3*c20**2; c42=np.mean(abs(yr)**4)-abs(c20)**2-2*np.mean(abs(yr)**2)**2
            v=np.array([abs(c20)/S,abs(c40)/S**2,c42/S**2])
            hits["cum"]+= np.argmin([np.sum((v-np.array(theory[d]))**2) for d in names])==ci
    for k in acc: acc[k].append(hits[k]/(4*F))
for k in acc: print(k,np.round(acc[k],2))
fig,ax=plt.subplots(figsize=(W,2.6))
ax.plot(snr,acc["ok"],"o-",color=TEAL,ms=2.8,label="average likelihood, phase known (optimal)")
ax.plot(snr,acc["bad"],"s--",color=MAG,ms=2.8,label="average likelihood, phase 20° wrong")
ax.plot(snr,acc["cum"],"^-",color=ORANGE,ms=2.8,label="nearest cumulant point, phase unknown")
ax.axhline(0.25,color=GREY,ls=":",lw=0.8); ax.text(-6,0.225,"chance 1/4",color=GREY,fontsize=7,ha="left",va="top")
ax.set_ylim(0,1.03); ax.set_xlabel("Es/N0 (dB)"); ax.set_ylabel("accuracy, 4 classes")
ax.legend(loc="upper center",bbox_to_anchor=(0.45,-0.31),borderaxespad=0)
fig.tight_layout(); save(fig,"ch13_likelihood")
