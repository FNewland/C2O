"""Independent recomputation of key P2 results by routes different from the authors' scripts.
Reviewer's check, 2026-12-03. Pure numpy/scipy; reads only the EOSAT-1 config values quoted inline."""
import numpy as np
from scipy import integrate, signal
rng=np.random.default_rng(1)
k=1.380649e-23; c=299792458.0; Re=6371.0; h=513.0; mu=398600.4418
out=[]
def rec(name,mine,book,tol):
    ok=abs(mine-book)<=tol
    out.append((name,mine,book,'PASS' if ok else 'FAIL')); 
# 1 footprint by Monte Carlo on the sphere (book: closed form, 3.73 % and 1.90e7 km2)
N=4_000_000; z=rng.uniform(-1,1,N)  # uniform points on sphere: z uniform
frac=np.mean(z> Re/(Re+h))           # visible if angle from sub-sat point < lambda
rec('Footprint fraction of Earth (%) MC',100*frac,3.73,0.01)
rec('Footprint area (1e7 km2) MC',frac*4*np.pi*Re**2/1e7,1.90,0.005)
# 2 AIS link at horizon in linear units (book -110.0 dBm, C/N 19.3 dB)
d=np.sqrt((Re+h)**2-Re**2)*1e3; lam=c/161.975e6
Pt=12.5*10**(-0.3)*10**(-0.3)  # 3 dB feeder, 3 dB polarisation
Pr=Pt*(lam/(4*np.pi*d))**2; N0=k*344.7*25e3
rec('AIS horizon received power (dBm) linear',10*np.log10(Pr/1e-3),-110.0,0.05)
rec('AIS horizon C/N (dB) linear',10*np.log10(Pr/N0),19.3,0.05)
# 3 max Doppler by numerically differentiating range for a circular orbit passing over a non-rotating ground point (book 3.81 kHz)
n=15.24*2*np.pi/86400; a=(mu/n**2)**(1/3)
t=np.linspace(-700,700,140001); th=n*t
rng_=np.sqrt(a**2+Re**2-2*a*Re*np.cos(th))
rr=np.gradient(rng_,t)*1e3
vis=rng_<=np.sqrt(a**2-Re**2)
rec('Max Doppler 161.975 MHz (kHz) numeric',np.max(np.abs(rr[vis]))/lam/1e3,3.81,0.01)
rr2=np.gradient(rr,t); rr2=np.gradient(rr,t)
rec('Doppler rate, self-consistent 500.9 km circle (Hz/s) numeric; book quotes this in the WE2.4 note',np.max(np.abs(rr2))/lam,58.0,0.1)
v=a*n*1e3; rec('Doppler rate, book convention v from mean motion, h=513 (Hz/s) closed form',v*v*Re/(Re+h)/(h*1e3)/lam,56.5,0.1)
# 4 cascade by explicit noise-power bookkeeping (book 371.3 K)
def chain(stages,Tant=290.0):
    # stages: (gain_dB, Te_K) ; compute output noise power / total gain
    P=Tant; G=1.0
    for g,Te in stages:
        gl=10**(g/10); P=(P+Te)*gl; G*=gl
    return P/G
L=lambda dB: (dB, None)
cab=(-0.3,290*(10**0.03-1)); lna=(18.0,290*(10**0.075-1)); saw=(-2.0,290*(10**0.2-1)); adc=(0.0,290*(10**0.2-1))
# book uses LNA gain interpolated 23.7 dB
lna=(23.7,290*(10**0.075-1))
rec('T_sys baseline cascade (K) power bookkeeping',chain([cab,lna,saw,adc]),371.3,0.15)
lpf=(-0.3,290*(10**0.03-1))
rec('T_sys with pre-LNA LPF (K)',chain([cab,lpf,lna,saw,adc]),397.9,0.15)
# 5 Butterworth 7th-order LPF rejection at 437.5 MHz via scipy analog prototype (book 39.1 dB)
b,aa=signal.butter(7,2*np.pi*230e6,'low',analog=True)
w,H=signal.freqs(b,aa,worN=[2*np.pi*437.5e6])
rec('7th-order Butterworth rejection at 437.5 MHz (dB) scipy',-20*np.log10(abs(H[0])),39.1,0.05)
# 6 ADC ideal SNR + processing gain by simulation of quantised sine (book 74.0 dB ideal 12-bit)
Ns=2**16; x=0.999*np.sin(2*np.pi*1031/Ns*np.arange(Ns)); q=np.round(x*2047)/2047
rec('Ideal 12-bit SNR (dB) simulated',10*np.log10(np.mean(x**2)/np.mean((q-x)**2)),74.0,0.3)
rec('Processing gain 61.44 MS/s to 25 kHz (dB)',10*np.log10(61.44e6/(2*25e3)),30.9,0.05)
# 7 radiometer NEdT by Monte Carlo integration of Gaussian noise (book 0.197 K at 1500 K, B tau = 5.78e7)
Btau=2e9*0.0289; M=200000; nsamp=2000  # each trial sums nsamp chi2 samples; scale std by sqrt(nsamp/Btau)
Tsys=1500.0
p=Tsys*rng.chisquare(2*nsamp,M)/(2*nsamp)   # complex samples: 2 dof each
nedt=np.std(p)*np.sqrt(nsamp/Btau)
rec('NEdT 183 GHz (K) Monte Carlo',nedt,0.197,0.003)
# 8 SAR spaceborne azimuth resolution via ground-track speed from orbit geometry (book 1.48 m)
vs=a*n*1e3
inc=np.radians(30); A=Re+h  # geometry on the configured 513 km altitude, speed from the TLE mean motion (as the book states)
look=np.arcsin(Re/A*np.sin(inc)); gam=inc-look
vg=vs*Re*np.cos(gam)/A
rec('SAR v_s (m/s)',vs,7616,1.0); rec('SAR v_g (m/s)',vg,7042,1.0)
rec('SAR azimuth resolution (m)',1.6*vg/vs,1.48,0.005)
R=np.sqrt(A**2+Re**2-2*A*Re*np.cos(gam)); rec('SAR slant range at 30 deg (km)',R,585.2,0.1)
# 9 Y-factor bracket: book 380.0-416.6 K for +/-0.2 dB ENR on 397.9 K with ENR 15 dB
T0=290; ENR=10**1.5; Th=T0*(1+ENR); Te_true=397.9-290
Y=(Th+Te_true)/(T0+Te_true)
def te(enr_db): Thh=T0*(1+10**(enr_db/10)); return (Thh-Y*T0)/(Y-1)
rec('Y-factor Tsys if ENR error -0.2 dB (K)',te(15-0.2)+290,380.0,0.3)
rec('Y-factor Tsys if ENR error +0.2 dB (K)',te(15+0.2)+290,416.6,0.3)
# 10 SAR battery: current at start solving P=(V-IR)I with V=32.34, R=0.05, P=2050 (book 72.1 A, 28.74 V)
V=32.34; Rb=0.05; P=2050+22.9  # take load plus the O1 nominal bus load
I=(V-np.sqrt(V**2-4*Rb*P))/(2*Rb)
rec('SAR take battery current (A)',I,72.1,0.1); rec('SAR take bus voltage (V)',V-I*Rb,28.74,0.02)
# 11 RO clock 12 ppm over 60 s (book 216 km)
rec('RO clock range error 12 ppm 60 s (km)',12e-6*c*60/1e3,216,0.5)
# 12 ADS-B nadir C/N (book 17.5 dB)
lam1=c/1090e6; Pr=10**(53.45/10)*1e-3*(lam1/(4*np.pi*513e3))**2*10**0.3
rec('ADS-B nadir C/N 3 dBi patch (dB)',10*np.log10(Pr/(k*400*2.6e6)),17.5,0.05)
# 13 OBC clock harmonic offset from AIS1 (book 1.975 MHz)
rec('OBC 2nd harmonic offset (MHz)',161.975-2*80.0,1.975,1e-9)
# 14 SAR NESZ independent by summing per-pulse SNR (book -17.8 dB) needs gains: use closed form from the radar equation with ch12 assumptions
Pav=600; G=4*np.pi*0.7*3.2*0.4/(c/9.65e9)**2; Ts=290*10**0.4 ; Ls=10**0.3; dr=1.5
nesz=(256*np.pi**3*R**3*1e9*k*Ts*vs*Ls*np.sin(inc))/(Pav*G**2*lam**0 * (c/9.65e9)**3*dr*2)
rec('SAR NESZ at 30 deg (dB) radar-equation closed form',10*np.log10(nesz),-17.8,0.3)
w=max(len(o[0]) for o in out)
for nme,m,b,s in out: print(f'{nme:{w}s}  mine {m:12.5g}  book {b!s:>8}  {s}')
