# Fig 10.14 (rev 4 fix): energy window vs correlator for the 32-bit CCSDS ASM 0x1ACFFC1D at Es/N0 = -3 dB, random carrier phase.
# FIX vs rev 3: rev 3 embedded the word in a continuous random BPSK stream but set the threshold (14.5 = ln(1969/1e-3)) for
# noise-only lags. With random data around the word the off-peak statistic has mean 1 + Es/N0 = 1.5 (in N0 units), so that
# threshold is crossed by an off-peak lag in about 28 % of searches, not 0.1 %. Here the word sits alone in noise (the start
# of a burst), where the 14.5 threshold is exactly right.
import numpy as np, sys
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
K=32; n=2000; s=10**-0.3; pos=1200
sw=np.array([int(b) for b in bin(0x1ACFFC1D)[2:].zfill(32)])*2-1
thr=np.log(1969/1e-3)
def run(sd):
    r=np.random.default_rng(sd)
    b=np.zeros(n); b[pos:pos+K]=sw
    x=np.sqrt(s)*b*np.exp(1j*r.uniform(0,2*np.pi))+(r.normal(size=n)+1j*r.normal(size=n))/np.sqrt(2)
    C=np.abs(np.correlate(x,sw.astype(complex),'valid'))**2/K
    E=np.convolve(abs(x)**2,np.ones(K)/K,'valid')
    m=np.ones(len(C),bool); m[pos-K+1:pos+K]=False
    return x,C,E,m
# pick a typical draw: peak near its mean (17), above threshold, no off-peak crossing, energy at the word below its max elsewhere
for sd in range(2000):
    x,C,E,m=run(sd)
    if abs(C[pos]-17)<0.6 and C[m].max()<thr*0.8 and E[pos]<E[m].max() and np.argmax(C)==pos: break
print("seed",sd,"lags",len(C),"thr",round(thr,2),"peak",round(C[pos],2),"E at word",round(E[pos],2),"E max elsewhere",round(E[m].max(),2),"C max elsewhere",round(C[m].max(),2))
fig,(a,b)=plt.subplots(2,1,figsize=(W,2.95),sharex=True)
lag=np.arange(len(C))
for ax in (a,b): ax.axvspan(pos,pos+K,color=MAG,alpha=0.15,lw=0)
a.plot(lag,E,color=GREY,lw=0.6); a.set_ylabel("energy, 32-symbol\nwindow (re N0)")
a.set_title("Energy window: the sync word is invisible at Es/N0 = −3 dB",fontsize=8)
b.plot(lag,C,color=TEAL,lw=0.6); b.axhline(thr,color=MAG,ls="--",lw=0.9)
b.text(30,thr+0.6,"threshold: Pfa 10$^{-3}$ over all 1969 lags",color=MAG,fontsize=7.5)
b.set_ylim(0,20); b.set_ylabel("|correlation|²\n(re noise mean)"); b.set_xlabel("symbol index (lag)")
b.set_title("Correlator with 0x1ACFFC1D: one clear peak",fontsize=8)
fig.tight_layout(h_pad=0.6); save(fig,"ch10_correlator")
