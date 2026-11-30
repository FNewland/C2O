import numpy as np
from orb import *
from sgp4.api import jday
lat, lon, alt = 43.3616, -80.3144, 0.30   # Cambridge, Ontario (approximate; the book's station coordinates are not in the source)
jd0, fr0 = jday(2026, 10, 5, 0, 0, 0)
t = np.arange(0, 86400, 1.0); jd = np.full_like(t, jd0); fr = fr0 + t/86400
R, V, e = teme_ecef(jd, fr); az, el, rng, rr = topo(lat, lon, alt, R, V)
up = el > 0; edges = np.flatnonzero(np.diff(up.astype(int)))
for a, b in zip(edges[::2], edges[1::2]):
    s = slice(a+1, b+1); k = a + 1 + np.argmax(el[s])
    hh = t[k]/3600
    print(f"pass max el {el[k]:.1f} at {int(hh):02d}:{int(hh*60%60):02d}:{int(t[k]%60):02d}, dur {(b-a)/60:.1f} min, min range {rng[s].min():.0f} km, Doppler {(-401.025e6*rr[s]/299792.458).max()/1e3:+.2f}/{(-401.025e6*rr[s]/299792.458).min()/1e3:+.2f} kHz")
