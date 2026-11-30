# Fig 12.2: BPSK, RRC 0.35 (transmit filter), 8 sps. |x|^2 dips between symbol instants; spectrum of |x|^2 has a line at Rs.
import numpy as np
from c12 import bpsk
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup()
sps=8; rng=np.random.default_rng(12)
x,a=bpsk(4096,sps,0.35,rng,mf=False)
t=np.arange(len(x))/sps
fig,(l,r)=plt.subplots(1,2,figsize=(W,2.35),gridspec_kw=dict(width_ratios=[1.25,1]))
m=t<=16
for k in range(17): l.axvline(k,color=GREY,lw=0.4,alpha=0.6)
l.plot(t[m],x[m],color=TEAL,lw=1.0,label="x(t)")
l.plot(t[m],abs(x[m])**2,color=MAG,lw=1.0,label="|x(t)|²")
l.set_xlim(0,16); l.set_ylim(-0.75,0.95); l.set_xlabel("time (symbols)")
l.legend(loc="upper center",ncol=2,borderaxespad=0.1,columnspacing=1.0)
l.set_title("Envelope dips at symbol changes",fontsize=8)
e=abs(x)**2; e=e-e.mean()
P=abs(np.fft.rfft(e*np.hanning(len(e))))**2; f=np.fft.rfftfreq(len(e),1/sps)
r.semilogy(f,P,color=MAG,lw=0.4); r.set_xlim(0,2.2); r.set_xticks([0,1,2]); r.set_ylim(P[f<2.2].max()*1e-9,P.max()*20)
k=np.argmin(abs(f-1)); r.annotate("line at Rs",xy=(1,P[k-3:k+4].max()),xytext=(1.3,P.max()*0.5),fontsize=7.5,arrowprops=dict(arrowstyle="-",color=INK,lw=0.6))
r.set_xlabel("frequency (units of Rs)"); r.set_title("Spectrum of |x|²",fontsize=8)
print("line/median near Rs (dB):",round(10*np.log10(P[k-3:k+4].max()/np.median(P[(f>0.6)&(f<1.4)])),1))
fig.tight_layout(w_pad=0.6); save(fig,"ch12_line_sim")
