"""Chapter 15 closed-form numbers quoted in the text and answers."""
import math
P_min = 1440/15.24                       # TLE period, NUMBERS H1
print(f"injected 0.01 deg/s / GM sigma 2.8e-5 = {0.01/2.8e-5:.0f}")
print(f"COM-003 limit 0.005 / case A residual 8.2e-5 = {0.005/8.2e-5:.0f}; / filter sigma 2.3e-5 = {0.005/2.3e-5:.0f}")
print(f"uncalibrated coast 10.15 / |b|t 10.39 = {10.15/10.39:.3f}")
print(f"dump 25-48 min as fraction of {P_min:.2f} min orbit: {25/P_min*100:.1f} - {48/P_min*100:.1f} %")
print(f"planner 30 W / DESAT 6 W = {30/6:.0f}")
print(f"70 % of 59.9 = {0.7*59.9:.1f} mN m s; orbits to trigger {0.7*59.9/3.67:.1f}")
orbits = 14*15.24
print(f"two weeks: {orbits:.1f} orbits; dumps at worst case {orbits/(0.7*59.9/3.67):.1f}")
te = 921.0
print(f"arc for half the steady sigma: T = 8 tau_e = {8*te:.0f} s = {8*te/3600:.2f} h")
print(f"orbits for 1.5 arcsec with LF 3 arcsec per head: k = {(math.sqrt(2)*3/1.5)**2:.1f}")
rate = 0.15/30
print(f"degradation rate {rate} /day; d = 0.91 on day {10+0.91/rate:.0f}; {10+0.91/rate-15:.0f} days after the day-15 alarm")
print(f"healthy current {0.05+0.15*1200/5500+0.2*5e-6/2e-3:.4f} A; day-40 rise {0.3*0.15:.3f} A")
print(f"two weeks against the per-wheel trigger (5.1 orbits, Chapter 6 S4-DR-61): {orbits/5.1:.0f} dumps")
print(f"one dump per orbit vs 5.1-orbit worst case: {5.1:.1f}x more often")
