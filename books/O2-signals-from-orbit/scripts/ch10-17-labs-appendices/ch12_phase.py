# Fig 12.14: QPSK Es/N0 12 dB, initial phase 0.6 rad, residual 0.0004 cycle/symbol; block V&V (64 symbols) and DD loop.
import numpy as np
from c12 import costas
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
rng=np.random.default_rng(14); N=2000; es=10**1.2; L=64
d=np.exp(1j*(np.pi/4+np.pi/2*rng.integers(0,4,N))); n=np.arange(N); th=0.6+2*np.pi*0.0004*n
r=d*np.exp(1j*th)+(rng.normal(size=N)+1j*rng.normal(size=N))*np.sqrt(1/es/2)
vv=np.zeros(N)
for b in range(0,N,L):
    s=r[b:b+L]; vv[b:b+L]=np.angle(-np.sum(s**4))/4
vv=np.unwrap(4*vv)/4; vv+=np.round((th[0]-vv[0])/(np.pi/2))*np.pi/2      # resolve the 90 deg ambiguity for display
ev=np.degrees(np.angle(np.exp(4j*(th-vv)))/4); print("V&V RMS phase error (deg):",round(np.sqrt(np.mean(ev**2)),2))
dd=costas(r,0.02,dd_qpsk=True)
fig=plt.figure(figsize=(W,2.25)); gs=fig.add_gridspec(1,3,width_ratios=[1,1,1.5])
a=fig.add_subplot(gs[0]); b=fig.add_subplot(gs[1],sharey=a); c=fig.add_subplot(gs[2])
a.plot(r.real,r.imag,".",color=GREY,ms=1); a.set_title("received",fontsize=8)
rc=r*np.exp(-1j*vv); b.plot(rc.real,rc.imag,".",color=TEAL,ms=1); b.set_title("after V&V",fontsize=8)
for ax in (a,b): ax.set_aspect("equal"); ax.set_xlim(-1.7,1.7); ax.set_ylim(-1.7,1.7); ax.set_xticks([-1,0,1]); ax.set_yticks([-1,0,1])
c.plot(n,np.degrees(th),color=INK,lw=1.6,label="truth")
c.plot(n,np.degrees(vv),color=TEAL,lw=0.9,label="V&V (64-symbol)")
c.plot(n,np.degrees(dd),color=MAG,lw=0.8,label="DD loop")
c.set_xlabel("symbol index"); c.set_ylabel("phase (deg)"); fig.tight_layout(w_pad=0.5)
# legend in the empty strip under the two scatter panels (inside the phase panel it crossed the curves)
fig.legend(*c.get_legend_handles_labels(),loc="lower center",bbox_to_anchor=(0.30,0.02),ncol=3,fontsize=7.5,handlelength=1.4,columnspacing=1.0)
save(fig,"ch12_phase",fit=False)
