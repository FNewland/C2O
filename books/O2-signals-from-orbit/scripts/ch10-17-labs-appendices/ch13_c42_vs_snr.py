# Fig 13.5: C42/C21^2 of symbol samples vs Es/N0 (60 frames of 256 symbols per point). Left: raw ratio and the (S/(S+N))^2 law.
# Right: noise power (measured on a signal-free stretch of 4x256 samples) subtracted; median and 25-75 % band.
import numpy as np
from c13 import mf_symbols, mf_noise
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(35)
snr=np.arange(-6,21,2.0); cls=[("BPSK",-2,TEAL),("QPSK",-1,ORANGE),("16QAM",-0.68,MAG)]
fig,(l,r)=plt.subplots(1,2,figsize=(W,2.7),sharey=True)
for c,v,cc in cls:
    raw=[];cor=[]
    for s in snr:
        rr=[];cc_=[]
        for k in range(60):
            y=mf_symbols(c,256,s,rng); c21=np.mean(abs(y)**2); c20=np.mean(y**2)
            c42=np.mean(abs(y)**4)-abs(c20)**2-2*c21**2
            N=np.mean(abs(mf_noise(1024,s,rng))**2)
            rr.append(c42/c21**2); cc_.append(c42/(c21-N)**2)
        raw.append(np.mean(rr)); cor.append(np.percentile(cc_,[25,50,75]))
    cor=np.array(cor); S=10**(snr/10)
    l.plot(snr,raw,"o",color=cc,ms=2.8,label=f"{c}")
    sg=np.linspace(-6,20,100); l.plot(sg,v*(10**(sg/10)/(10**(sg/10)+1))**2,color=cc,lw=0.9)
    r.fill_between(snr,cor[:,0],cor[:,2],color=cc,alpha=0.18,lw=0); r.plot(snr,cor[:,1],"o-",color=cc,ms=2.8,lw=1.0,label=c)
    r.axhline(v,color=cc,ls=":",lw=0.7)
l.axhline(0,color=GREY,lw=0.6)
l.set_title("raw: slides to 0 (noise)",fontsize=8); r.set_title("noise power subtracted",fontsize=8)
for a in (l,r): a.set_xlabel("Es/N0 (dB)"); a.set_ylim(-2.6,0.2)
l.set_ylabel("C42 / C21²")
l.legend(loc="lower left",borderaxespad=0.1,title="dots: sim.; lines: law",title_fontsize=7)
fig.tight_layout(w_pad=0.6); save(fig,"ch13_c42_vs_snr")
