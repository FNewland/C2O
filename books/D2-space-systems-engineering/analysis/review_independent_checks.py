# Reviewer independent recomputations (integrating review 2026-12-01). Run: python3 review_independent_checks.py
# Independent recomputations (reviewer), different routes from the authors' scripts
import math, datetime as dt
import numpy as np
from scipy.integrate import solve_ivp
g0=9.80665; mu=398600.4418; Re=6378.137
res=[]
def rec(name,mine,book,tol):
    ok=abs(mine-book)<=tol; res.append((name,mine,book,ok)); print(f"{'OK ' if ok else 'BAD'} {name}: reviewer {mine:.4f} vs book {book}")
# 1 Delta-v capability by numerical integration of thrust phase (not closed-form log)
def dv_num(m0,mf,isp):
    # integrate dv = -isp*g0 dm/m with trapezoid on fine grid
    m=np.linspace(m0,mf,200001); return np.trapezoid(isp*g0/m, m[::-1]) if hasattr(np,'trapezoid') else np.trapz(isp*g0/m[::-1],m[::-1])
rec("DV capability 208 s (m/s)", dv_num(12.40,12.00,208), 66.9, 0.05)
rec("DV capability BOL 220 s", dv_num(12.40,12.00,220), 70.7, 0.05)
rec("DV with 0.380 kg (2C)", dv_num(12.38,12.00,208), 63.6, 0.05)
# 2 propellant for 64.1 m/s by bisection
lo,hi=0.,1.
for _ in range(60):
    mp=(lo+hi)/2; (lo,hi)=(mp,hi) if dv_num(12+mp,12,208)<64.1 else (lo,mp)
rec("propellant for 64.1 m/s (kg)", mp, 0.383, 0.0006)
# 3 disposal dv by energy route: dv = v_circ - v_apo of ellipse from specific energy
r1=Re+513; rp=Re+390; a=(r1+rp)/2
eps=-mu/(2*a); va=math.sqrt(2*(eps+mu/r1))
rec("disposal DV 513->390 (m/s)", (math.sqrt(mu/r1)-va)*1000, 34.32, 0.01)
# 4 perigee after six 5.72 m/s apogee burns via angular momentum route
ra=r1; rpp=r1; seq=[]
for i in range(6):
    h=math.sqrt(2*mu*ra*rpp/(ra+rpp)); v=h/ra - 0.00572; h2=ra*v
    # solve for new rp: h^2 = 2 mu ra rp/(ra+rp) -> rp = h^2 ra/(2 mu ra - h^2)
    rpp=h2**2*ra/(2*mu*ra-h2**2); seq.append(rpp-Re)
for b,v in zip([492.3,471.7,451.2,430.7,410.3,390.0],seq): rec("perigee after burn (km)",v,b,0.15)
# 5 ESA-rule DV and EOSAT rule
rec("ESA rule required (m/s)", 38.9*1.05+16.6*2.0, 74.0, 0.05)
rec("EOSAT rule required (m/s)", (38.9+16.6)*1.05*1.10, 64.1, 0.05)
# 6 ballistic coefficient and drag dv over 2 years
B=12.0/(2.2*0.07); rec("ballistic coeff (kg/m2)",B,77.9,0.05)
v=math.sqrt(mu/r1)*1000; aD=6.45e-13*v**2/(2*B)
rec("drag dv 2 yr at 513 km (m/s)", aD*2*365.25*86400, 15.1, 0.1)
# 7 imager line rate at 513 km: ground-track speed from orbital rate x Earth radius
n=math.sqrt(mu/r1**3); vg=n*Re*1000; gsd=5.5e-6*513e3/84.5e-3
rec("GSD 513 km (m)",gsd,33.39,0.01); rec("matched line rate (Hz)",vg/gsd,210.8,0.2)
rec("readout at matched rate (Mbit/s)",8192*4*12*vg/gsd/1e6,82.9,0.1)
rec("along-track oversampling (%)",(244/(vg/gsd)-1)*100,15.7,0.15)
rec("along-track sample (m)",vg/244,28.8,0.1)
# 8 raw frame and dump
frame=8192*4*12*2048/8/1e6; rec("raw frame (MB)",frame,100.7,0.05); rec("dump at 128 kbit/s (s)",frame*1e6*8/128e3,6291,1)
# 9 array constant
K=1361*0.295*0.85*(1-0.002*(65-28))*0.97*0.95; rec("K BOL (W/m2)",K,291.2,0.1); rec("K EOL",K*(1-3*0.0275),267.2,0.1)
rec("wings-only lower bound (W)",K*(1-3*0.0275)*0.24*math.cos(math.radians(31.2))*(1-0.351),35.6,0.1)
# 10 EVM
BAC=1256; PV,EV,AC=0.55*BAC,0.48*BAC,0.56*BAC
cpi=EV/AC; spi=EV/PV
rec("CPI",cpi,0.857,0.0006); rec("SPI",spi,0.873,0.0006); rec("EAC=BAC/CPI",BAC/cpi,1465,1)
rec("EAC composite",AC+(BAC-EV)/(cpi*spi),1576,1); rec("TCPI",(BAC-EV)/(BAC-AC),1.182,0.001)
# 11 pointing RSS
rec("RSS remainder (deg)",math.sqrt(0.10**2-0.06**2),0.080,0.0005); rec("two-way split",math.sqrt(0.08**2/2),0.0566,0.0001)
# 12 dates
d=dt.date
rec("ELR-notice gap (d)",(d(2028,8,21)-d(2028,3,18)).days,156,0); rec("CRR->ELR (d)",(d(2028,8,21)-d(2026,9,17)).days,704,0)
rec("KO->T0 (d)",(d(2026,8,20)-d(2024,1,8)).days,955,0)
# 13 sustainable duty
rec("design duty (%)",100*(45.07/1.10-22.86)/(46.10-22.86),77.9,0.1)
# 14 mass Phase D
rec("Phase D wet (kg)",12.00+0.40*1.02,12.41,0.005); rec("margin vs 12.00 at AR (%)",(12-12.408)/12*100,-3.4,0.05)
# 15 Natural lifetime numerical decay check against exponential atmosphere scale: lifetime ∝ B (limiting case)
rec("B with sail ratio 14.2->4.2",77.9*4.2/14.2,23.04,0.02)
A=12.30/(2.2*23.04); rec("required total area (m2)",A,0.243,0.001)
print(sum(1 for r in res if r[3]),"/",len(res),"agree")
