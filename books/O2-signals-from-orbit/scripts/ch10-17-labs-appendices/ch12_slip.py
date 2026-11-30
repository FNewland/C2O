# Fig 12.15: a 180 deg cycle slip in a BPSK DD Costas loop, Es/N0 0 dB, BnT 0.05, offset 0.0005 cycle/symbol, 4000 symbols.
# The seed is chosen (first seed from 0) so that exactly one slip occurs between symbols 1000 and 3000.
import numpy as np
from c12 import costas
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
N=4000
def run(seed):
    rng=np.random.default_rng(seed)
    a=rng.choice([-1.,1.],N); n=np.arange(N); th=2*np.pi*0.0005*n
    r=a*np.exp(1j*th)+(rng.normal(size=N)+1j*rng.normal(size=N))*np.sqrt(0.5)
    est=costas(r,0.05); e=np.unwrap(th-est)
    return a,r,est,e
for seed in range(200):
    a,r,est,e=run(seed)
    k=np.round(e/np.pi).astype(int)          # which stable point (multiples of 180 deg)
    ch=np.where(np.diff(k)!=0)[0]
    # require settled at 0 for the first 1000 and one lasting change
    ks=np.convolve(k,np.ones(50)/50,'same')
    if np.all(abs(ks[50:1000])<0.2):
        jumps=np.where(np.diff(np.round(ks[25:-25]))!=0)[0]+25
        if len(jumps)==1 and 1000<jumps[0]<3000: break
sl=jumps[0]
y=r*np.exp(-1j*est); dec=np.sign(y.real)
pre=np.mean(dec[50:sl-20]!=a[50:sl-20]); post=np.mean(dec[sl+50:]!=a[sl+50:])
print(f"seed {seed}: slip at symbol {sl}; bits wrong before {pre*100:.1f} %, after {post*100:.1f} %")
fig=plt.figure(figsize=(W,3.0)); gs=fig.add_gridspec(2,2,height_ratios=[1,1.25],hspace=0.8)
l=fig.add_subplot(gs[0,:]); b=fig.add_subplot(gs[1,0]); c=fig.add_subplot(gs[1,1],sharey=b)
l.plot(np.degrees(e),color=TEAL,lw=0.4); l.axhline(0,color=GREY,ls=":",lw=0.8); l.axhline(-180 if np.mean(e[sl+50:])<0 else 180,color=GREY,ls=":",lw=0.8)
l.axvline(sl,color=MAG,lw=0.8,ls="--")
l.set_xlabel("symbol index",labelpad=1); l.set_xlim(0,N); l.set_ylabel("phase error (deg)"); l.set_title(f"slip at symbol {sl}",fontsize=8)
for ax,rng_,t in ((b,slice(50,sl-20),"before"),(c,slice(sl+50,N),"after")):
    yy=y[rng_]; aa=a[rng_]
    ax.plot(yy[aa>0].real,yy[aa>0].imag,".",color=TEAL,ms=0.8,label="sent +1")
    ax.plot(yy[aa<0].real,yy[aa<0].imag,".",color=ORANGE,ms=0.8,label="sent −1")
    ax.axvline(0,color=GREY,lw=0.6); ax.set_xlim(-3,3); ax.set_ylim(-3,3); ax.set_aspect("equal"); ax.set_xticks([-2,0,2])
b.set_title(f"before: {pre*100:.0f} % wrong",fontsize=7.5,fontweight="normal"); c.set_title(f"after: {post*100:.0f} % wrong",fontsize=7.5,fontweight="normal")
plt.setp(c.get_yticklabels(),visible=False)
b.legend(loc="center left",bbox_to_anchor=(-1.25,0.5),ncol=1,markerscale=5,handletextpad=0.2,title="colour = sent",title_fontsize=7.5)
save(fig,"ch12_slip")
