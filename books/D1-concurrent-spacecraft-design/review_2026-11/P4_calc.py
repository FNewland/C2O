"""P4 — derived values for the four rebuilt tables (Ch 10 §10.4.1, Ch 11 §11.3.1 and §11.6.3, Ch 12 §12.2.5)."""
import math
from math import erfc, sqrt, log10, pi, exp, sin

g0 = 9.80665
RE = 6378.137e3; MU = 3.986004418e14
arcsec = 180/pi*3600

print("=== Ch 10 pointing terms ===")
h = 500e3
T = 2*pi*sqrt((RE+h)**3/MU); w = 2*pi/T
print(f"orbit period {T:.0f} s, nadir rate {math.degrees(w):.4f} deg/s")
for dr in (1.5, 10.0, 1000.0):
    th = dr/h
    print(f"orbit knowledge dr={dr} m -> {th*arcsec:.2f} arcsec = {math.degrees(th):.4f} deg")
for dt in (1e-3, 10e-3, 100e-3):
    th = w*dt
    print(f"timing dt={dt*1e3:.0f} ms -> {th*arcsec:.2f} arcsec = {math.degrees(th):.5f} deg")
# alignment: tolerance delta over baseline L
for d, L in ((0.01e-3, 50e-3), (0.02e-3, 50e-3), (0.2e-3, 20e-3)):
    th = d/L
    print(f"alignment {d*1e3:.2f} mm over {L*1e3:.0f} mm -> {th*arcsec:.1f} arcsec = {math.degrees(th):.3f} deg")
# thermal: alpha * dT * h / L (differential growth of two feet of height h, baseline L)
# NIST TRC 6061-T6 fit (4-300 K), (L-L293)/L293*1e5 = a+bT+cT^2+dT^3: dL/dT at 293 K
b_,c_,d_=-3.0389E-1,8.7696E-3,-9.9821E-6
alpha=(b_+2*c_*293+3*d_*293**2)*1e-5
print(f'alpha(293 K) = {alpha*1e6:.1f} e-6 /K')
for dT, hh, L in ((5, 20e-3, 50e-3), (10, 20e-3, 50e-3)):
    th = alpha*dT*hh/L
    print(f"thermal dT={dT} K h={hh*1e3:.0f} mm L={L*1e3:.0f} mm -> {th*arcsec:.1f} arcsec = {math.degrees(th):.4f} deg")
# jitter: rigid-body response to static imbalance U at lever d, inertia I : theta = U d / I
U = 1e-6  # kg m  (= 1 g mm)
for d, I in ((0.05, 0.04),):
    th = U*d/I
    print(f"jitter rigid U=1 g mm d={d} I={I} -> {th*arcsec:.2f} arcsec")
# 3U transverse inertia check
m=4.0; a=0.1; c=0.34
print("3U transverse inertia", m*(a*a+c*c)/12)
print("star tracker integrated units 0.002-0.007 deg =", 0.002*3600, "-", 0.007*3600, "arcsec")

print("\n=== Ch 11 antennas: beamwidth implied by gain (G = eta (pi D/lam)^2, theta = 70 lam/D, eta = 0.55) ===")
eta = 0.55
def hpbw(GdBi):
    G = 10**(GdBi/10)
    return 70*pi*sqrt(eta/G)
for gdb in (5, 8.3, 11.5, 12, 16, 22, 26, 29, 42.5, 26.5, 31):
    th = hpbw(gdb)
    print(f"G={gdb:5.1f} dBi -> HPBW {th:6.1f} deg, 1 dB pointing loss at {th*sqrt(1/12):5.2f} deg")
# Gaussian-beam check: L = 10log10(exp(-4 ln2 x^2)) = -12.04 x^2
print("Gaussian beam coefficient", 10*log10(exp(-4*math.log(2))))

print("\n=== Ch 11 Eb/N0 ===")
Q = lambda x: 0.5*erfc(x/sqrt(2))
def solve(f, target, lo=0, hi=20):
    for _ in range(200):
        mid=(lo+hi)/2
        if f(mid) > target: lo=mid
        else: hi=mid
    return mid
bpsk = lambda db: Q(sqrt(2*10**(db/10)))
psk8 = lambda db: (2/3)*Q(sqrt(2*3*10**(db/10))*sin(pi/8))
for ber in (1e-5, 1e-6):
    print(f"BER {ber:g}: BPSK/QPSK {solve(bpsk,ber):.2f} dB, 8PSK (Gray) {solve(psk8,ber):.2f} dB")
# DVB-S2 (ETSI EN 302 307-1 V1.4.1 Table 13): Eb/N0 = Es/N0 - 10log10(eta)
for mode, eff, esn0 in (("QPSK 1/2",0.988858,1.00),("QPSK 2/3",1.322253,3.10),("QPSK 3/4",1.487473,4.03),
                        ("QPSK 8/9",1.766451,6.20),("8PSK 3/4",2.228124,7.91),("16APSK 3/4",2.966728,10.21)):
    print(f"DVB-S2 {mode}: eff {eff:.3f}, Es/N0 {esn0:.2f} -> Eb/N0 {esn0-10*log10(eff):.2f} dB")
# CCSDS 130.1-G-3 Fig 8-2 read by pixel position (x axis -1..8 dB, gridlines at 466..2106 px @300 dpi)
x0, px = 648, (2106-466)/9
for lab, x in (("AR4JA 1/2 k16K",824),("1/2 k4K",877.5),("1/2 k1K",993),("2/3 16K",972.1),("2/3 4K",1025.6),
               ("2/3 1K",1148.5),("4/5 16K",1148.9),("4/5 4K",1204),("4/5 1K",1336.5),("C2 7/8",1347.5),
               ("16APSK 1/2",1261.9),("16APSK 2/3",1511.1),("16APSK 4/5",1770.1),
               ("RS+CC Iinf",1086.1),("RS+CC I1",1183.1),("Conv 7,1/2",1521.9),("RS 255,223",1813.5)):
    print(f"  {lab:14s} {(x-x0)/px:5.2f} dB")
print("coding gain conv @1e-6:", round(10.53-4.80,1), " AR4JA1/2 k1K:", round(10.53-1.89,1))

print("\n=== Ch 12 propulsion: 112 m/s deorbit, 5.0 kg dry ===")
dV, md = 112.0, 5.0
def prop(isp): ve=g0*isp; return md*(exp(dV/ve)-1)
def impulse(isp): return prop(isp)*g0*isp
units = [ # name, thrust N, isp s, total impulse N s (unit), wet kg, power W
 ("GomSpace NanoProp 6U (butane cold gas)", 10e-3, 60, 80, 0.900, 2),
 ("GomSpace NanoProp 6U @110 s", 10e-3, 110, 80, 0.900, 2),
 ("VACCO MiPS Standard (R236fa) @40 s", 25e-3*4, 40, 515, 2.46, 12),
 ("Bradford Comet-1000 (water resistojet)", 17e-3, 175, 1150, 1.55, 50),
 ("Busek BGT-X5 (ASCENT)", 0.5, 220, 570, 1.5, 20),
 ("Busek BGT-X5 @225", 0.5, 225, 570, 1.5, 20),
 ("Enpulsion NANO (indium FEEP) @1500", 330e-6, 1500, 3000, 0.90, 40),
 ("Enpulsion NANO @3000", 330e-6, 3000, 5000, 0.90, 40),
 ("Exotrail spaceware nano (Xe Hall)", 2.5e-3, 800, 6000, None, 60),
]
for n,F,isp,Itot,wet,P in units:
    mp=prop(isp); I=impulse(isp); t=I/F
    tstr = f"{t:.0f} s" if t<3600 else (f"{t/3600:.1f} h" if t<86400*2 else f"{t/86400:.1f} d")
    print(f"{n:42s} mp={mp:.3f} kg  I_req={I:.0f} N s  unit I={Itot}  ok={Itot>=I}  fire {tstr}  E={P*t/3.6e6*1000:.0f} Wh")
print("old-table check, 100 m/s:", [round(md*(exp(100/(g0*i))-1),3) for i in (60,90,235,1200,930)])
print("thrust/power ceiling 75 mN/kW at 40 W:", 75e-3*40, "mN; at 60 W:", 75e-3*60)
