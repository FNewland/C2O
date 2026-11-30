"""Lab 9: simulated BER in AWGN (points) against textbook curves (dotted). Regenerated for rev 4 (4.43 in).
Points come from lab09_run.py (a re-implementation of lab09_ber.py; seeds differ from the book's run).
Its thresholds agree with the lab's printed table to within 0.12 dB at every BER (see report).
Change from rev 3: legend moved below the axes (it covered three curves)."""
import json, numpy as np
from scipy.special import erfc
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup(**{"mathtext.default": "regular"})
Q=lambda x:0.5*erfc(x/np.sqrt(2))
R=json.load(open("lab09_results.json"))
x=np.linspace(0,20,401); g=10**(x/10)
fig,a=plt.subplots(figsize=(W,2.5))
a.semilogy(x,Q(np.sqrt(2*g)),":",color=INK,lw=1.0)
a.semilogy(x,Q(np.sqrt(1.787*g)),":",color=MAG,lw=1.0)
a.semilogy(x,0.5*np.exp(-g/2),":",color=COLORS["accent_4"],lw=1.0)
sty={"BPSK (coherent)":(INK,"o","BPSK, coherent"),
     "QPSK (coherent, Gray)":(GREY,"s","QPSK, coherent, Gray"),
     "GMSK BT 0.3 (coherent, ideal sync)":(MAG,"D","GMSK BT 0.3, coherent, ideal sync"),
     "2-FSK h 1 (non-coherent)":(COLORS["accent_4"],"^","2-FSK h = 1, non-coherent"),
     "GFSK BT 0.5 h 0.5 (1-bit differential)":(TEAL,"v","GFSK BT 0.5, 1-bit differential"),
     "GMSK BT 0.3 (1-bit differential)":(ORANGE,"x","GMSK BT 0.3, 1-bit differential")}
for n,(c,m,lab) in sty.items():
    es=np.array(R[n]["es"]); b=np.array(R[n]["ber"]); k=b>0
    a.semilogy(es[k],b[k],"-",marker=m,color=c,ms=3.2,lw=0.9,mew=0.9,label=lab)
a.axhline(5e-5,color=INK,lw=0.7,ls="--")
a.text(19.85,2.3e-5,r"BER 5$\times$10$^{-5}$",fontsize=7,color=INK,ha="right")
a.set_xlim(0,20); a.set_ylim(1e-5,0.5)
a.set_xlabel(r"$E_b/N_0$ (dB)"); a.set_ylabel("bit error rate")
h,l=a.get_legend_handles_labels()
from matplotlib.lines import Line2D
h+= [Line2D([],[],ls=":",color=INK,lw=1.0),Line2D([],[],ls=":",color=MAG,lw=1.0),Line2D([],[],ls=":",color=COLORS["accent_4"],lw=1.0)]
l+= [r"theory $Q(\sqrt{2E_b/N_0})$",r"theory $Q(\sqrt{1.787\,E_b/N_0})$",r"theory $\frac{1}{2}e^{-E_b/2N_0}$"]
a.legend(h,l,loc="upper center",bbox_to_anchor=(0.45,-0.2),ncol=2,fontsize=7,handlelength=2.0,columnspacing=0.8,labelspacing=0.15)
save(fig, "lab09_ber")
