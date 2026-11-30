# Fig 12.13 (worked example 12.3): second-order DD Costas loop chasing a 131 Hz/s ramp at 9600 Bd, Es/N0 10 dB,
# 30000 symbols, statistics over the second half. Lag vs 2*pi*k/wn^2, jitter vs sqrt(BnT/(Es/N0)).
import numpy as np
from c12 import costas
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
Rs=9600.; k=131.; es=10.; N=30000; zeta=0.707
rng=np.random.default_rng(13)
n=np.arange(N); t=n/Rs
th=2*np.pi*(0.5*k*t**2)            # frequency ramp k Hz/s from 0 Hz
a=rng.choice([-1.,1.],N)
r=a*np.exp(1j*th)+(rng.normal(size=N)+1j*rng.normal(size=N))*np.sqrt(1/es/2)
Bs=[0.0005,0.001,0.002,0.005,0.01,0.02]
lagT=lambda B: np.degrees(2*np.pi*k/(2*B*Rs/(zeta+1/(4*zeta)))**2)
lags=[];jit=[];slip=[]
for B in Bs:
    est=costas(r,B); e=th-est
    e2=np.angle(np.exp(2j*e[N//2:]))/2
    slipped=np.ptp(np.unwrap(2*e[N//2:])/2)>np.pi/2
    lags.append(np.degrees(np.mean(e2))); jit.append(np.degrees(np.std(e2))); slip.append(slipped)
    print(f"BnT {B}: lag {lags[-1]:.2f} deg (theory {lagT(B):.2f}), jitter {jit[-1]:.2f} deg (theory {np.degrees(np.sqrt(B/es)):.2f}), slipping={slipped}")
Bg=np.logspace(np.log10(4e-4),np.log10(0.03),50)
fig,ax=plt.subplots(figsize=(W,3.0))
ok=~np.array(slip)
ax.loglog(np.array(Bs)[ok],np.array(lags)[ok],"o",color=MAG,label="simulated mean phase error (lag)")
ax.loglog(np.array(Bs)[~ok],[260]*int((~ok).sum()),"x",color=MAG,ms=5,mew=1.2,label="never locked (slips continuously)")
ax.loglog(Bg,lagT(Bg),"--",color=MAG,label="theory: 2πk / ωn²")
ax.loglog(np.array(Bs)[ok],np.array(jit)[ok],"s",color=TEAL,label="simulated jitter (std)")
ax.loglog(Bg,np.degrees(np.sqrt(Bg/es)),"--",color=TEAL,label="theory: √(BnT / (Es/N0))")
ax.axhline(90,color=GREY,ls=":",lw=0.9); ax.text(0.03,100,"beyond ~90°: a BPSK loop slips",color=GREY,fontsize=7,ha="right")
ax.set_ylim(0.3,500); ax.set_xlim(4e-4,0.03)
ax.set_xlabel("loop bandwidth BnT (log)"); ax.set_ylabel("phase error (deg, log)")
ax.legend(loc="upper center",bbox_to_anchor=(0.45,-0.22),ncol=2,fontsize=7,columnspacing=0.8,handlelength=1.6)
fig.tight_layout(); save(fig,"ch12_loop_doppler")
