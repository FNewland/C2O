# Fig 12.12: DD Costas loop, BPSK Es/N0 6 dB, offset 0.001 cycle/symbol, start 1 rad off; BnT 0.02 and 0.002.
import numpy as np
from c12 import costas
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(6); N=8000; es=10**0.6
a=rng.choice([-1.,1.],N); n=np.arange(N); th=2*np.pi*0.001*n+1.0
r=a*np.exp(1j*th)+(rng.normal(size=N)+1j*rng.normal(size=N))*np.sqrt(1/es/2)
res={}
for B in (0.02,0.002):
    est=costas(r,B); err=np.angle(np.exp(2j*(th-est)))/2      # BPSK error, modulo pi
    lock=np.argmax(np.convolve(abs(err)<0.15,np.ones(20)/20,'same')>0.95)
    lk=np.where(abs(err)>0.3)[0]; lock=(lk[lk<N//2].max()+1) if len(lk[lk<N//2]) else 0
    sd=np.degrees(np.std(err[4000:])); res[B]=(err,sd)
    print(f"BnT {B}: last |err|>0.3 rad before half-way at symbol {lock}; sigma after 4000 = {sd:.2f} deg; formula {np.degrees(np.sqrt(B/es)):.2f}")
fig,(l,r_)=plt.subplots(1,2,figsize=(W,2.35),gridspec_kw=dict(width_ratios=[1.5,1]))
l.plot(res[0.002][0],color=TEAL,lw=0.6,label="BnT = 0.002"); l.plot(res[0.02][0],color=MAG,lw=0.5,label="BnT = 0.02")
l.set_xlabel("symbol index"); l.set_ylabel("phase error (rad)"); l.set_title("Wide loop locks fast",fontsize=8)
l.legend(loc="lower right",borderaxespad=0.1); l.set_xlim(0,N)
b=np.linspace(-11,11,56)
r_.hist(np.degrees(res[0.02][0][4000:]),b,density=True,color=MAG,alpha=0.5,label=f"0.02: σ = {res[0.02][1]:.1f}°")
r_.hist(np.degrees(res[0.002][0][4000:]),b,density=True,color=TEAL,alpha=0.5,label=f"0.002: σ = {res[0.002][1]:.1f}°")
r_.set_xlabel("phase error after lock (deg)"); r_.set_title("Narrow loop is quieter",fontsize=8)
r_.legend(loc="upper left",borderaxespad=0.1,handlelength=1); r_.set_ylim(0,0.46)
fig.tight_layout(w_pad=0.6); save(fig,"ch12_costas")
