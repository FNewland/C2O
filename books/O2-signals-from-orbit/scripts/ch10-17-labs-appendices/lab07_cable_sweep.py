"""Lab 7 step 4: T_sys against cable length, three LNA placements (Friis). Regenerated for rev 4 (4.43 in).
Numbers: LMR-240-UF at 437.25 MHz (A = 0.290501 sqrt(F) + 0.000396 F dB/100 ft), LNA 0.9 dB / 20 dB,
SDR NF 7 dB (assumed), T_A = 300 K, no connector loss. At 35 m: 7593 / 1932 / 440 K (ratio 4.4)."""
import numpy as np
import sys; sys.path.insert(0, "tools")
from sfo_series_style import *   # series style: Montserrat (DejaVu fallback), series palette, print sizes
from series_save import W, plt, setup, save   # 4.43 in width; save() writes 1329 px wide at 300 dpi
setup(**{"mathtext.default": "regular"})
def T_from_nf(nf): return 290*(10**(nf/10)-1)
def cable_db(F, m): return (0.290501*np.sqrt(F)+0.000396*F)*(m/0.3048)/100
def passive(L): return (-L, (10**(L/10)-1)*290)
def friis(st):
    T,G=0.0,1.0
    for g,t in st: T+=t/G; G*=10**(g/10)
    return T
lna=(20.0,T_from_nf(0.9)); sdr=(0.0,T_from_nf(7.0)); TA=300.0
m=np.linspace(0,60,241)
no=[TA+friis([passive(cable_db(437.25,x)),sdr]) for x in m]
atsdr=[TA+friis([passive(cable_db(437.25,x)),lna,sdr]) for x in m]
atant=[TA+friis([lna,passive(cable_db(437.25,x)),sdr]) for x in m]
k=np.argmin(abs(m-35)); print("35 m:",round(no[k]),round(atsdr[k]),round(atant[k]),round(atsdr[k]/atant[k],2))
fig,a=plt.subplots(figsize=(W,2.45))
a.semilogy(m,no,color=GREY,label="no LNA"); a.semilogy(m,atsdr,color=MAG,label="LNA at the SDR")
a.semilogy(m,atant,color=TEAL,label="LNA at the antenna")
a.axvline(35,color=INK,lw=0.6,ls=":"); a.text(35.8,2.6e3,"35 m",fontsize=7.5,color=INK)
a.set_xlabel("cable length (m)"); a.set_ylabel(r"$T_\mathrm{sys}$ (K), $T_A$ = 300 K")
a.set_xlim(0,60); a.set_ylim(300,3e4)
a.set_title("LMR-240-UF at 437.25 MHz: where the LNA goes matters most")
a.legend(loc="upper left",handlelength=1.6)
save(fig, "lab07_cable_sweep"); 
