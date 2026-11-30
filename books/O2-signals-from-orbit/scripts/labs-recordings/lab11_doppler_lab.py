"""The code of chapters/lab11.tex steps 1-4, extracted verbatim (recording path changed). Needs bursts.npy from
lab10_detect.py in the working folder."""
import os
import numpy as np
fs = 100_000
x = np.memmap(os.path.join(os.environ.get('SATLINK_REC_DIR', 'data/recordings'), 'tmicrosat2_chan100k.cf32'), dtype=np.complex64, mode='r')
bursts = np.load('bursts.npy')                       # from Lab 10, step 5
# leave out the long transmission
bursts = bursts[(bursts[:, 1] - bursts[:, 0]) < 1.0]
print(len(bursts), 'bursts')

def carrier_x2(seg, rs=9600):
    n = 1 << 18
    X2 = np.abs(np.fft.fft(seg**2, n))**2
    df = fs / n; h = int(round(rs/2/df))
    k = np.arange(int(-40000/df), int(40000/df))           # candidate 2fc
    s = np.log(np.sqrt(X2[(k-h) % n] * X2[(k+h) % n]))  # both lines must be there
    j = int(np.clip(s.argmax(), 1, len(s) - 2))
    # parabola through the peak
    d = 0.5 * (s[j-1] - s[j+1]) / (s[j-1] - 2*s[j] + s[j+1])
    return (k[j] + d) * df / 2

T = bursts.mean(axis=1)                                      # burst centres, s
F = np.array([carrier_x2(np.asarray(x[int(a*fs):int(b*fs)], complex))
              for a, b in bursts])
i = np.argmin(abs(T - 103.9))
print('burst at %.2f s: carrier %.1f Hz' % (T[i], F[i]))

from scipy.optimize import least_squares
def flyby(p, t):
    foff, A, B, t0 = p
    u = B * (t - t0)
    return foff - A * u / np.sqrt(1 + u*u)

fit = least_squares(lambda p: flyby(p, T) - F, [-6000, 9800, 0.013, 150],
                    loss='soft_l1', f_scale=50)
good = np.abs(flyby(fit.x, T) - F) < 100            # drop the few wild estimates
fit = least_squares(lambda p: flyby(p, T[good]) - F[good], fit.x)
foff, A, B, t0 = fit.x
r = flyby(fit.x, T[good]) - F[good]
v = A * 299792.458 / 401.025e6                               # km/s
print('%d of %d bursts used; rms residual %.1f Hz'
      % (good.sum(), len(T), np.sqrt(np.mean(r**2))))
print('f_off %.0f Hz (%.2f ppm), A %.0f Hz, t0 %.2f s'
      % (foff, foff / 401.025, A, t0))
print('Doppler rate at t0 %.1f Hz/s; v %.2f km/s; closest range %.0f km'
      % (-A*B, v, v / B))

from skyfield.api import EarthSatellite, load, wgs84
ts = load.timescale()
sat = EarthSatellite(
    '1 68433U 26067T   26215.86354985  .00004214  00000-0  21159-3 0  9991',
    '2 68433  97.4598 173.5270 0003654 249.6347 110.4494 15.17825338 19169',
    'TMS', ts)
station = wgs84.latlon(43.3601, -80.3127, elevation_m=265)
tq = np.arange(0, 900, 0.5)                     # s after 08:15:00 UTC, 4 Aug 2026
topo = (sat - station).at(ts.utc(2026, 8, 4, 8, 15, tq))
dop = -401.025e6 * topo.frame_latlon_and_rates(station)[5].km_per_s / 299792.458
el, _, dist = topo.altaz()
k = dist.km.argmin()
print('SGP4: closest approach %.1f s after 08:15:00, max el %.1f deg, '
      'range %.0f km, rate %.1f Hz/s'
      % (tq[k], el.degrees.max(), dist.km.min(), np.gradient(dop, tq)[k]))
# p = [offset Hz, file start in s after 08:15]
pred = lambda p, t: p[0] + np.interp(t + p[1], tq, dop)
al = least_squares(lambda p: pred(p, T[good]) - F[good], [foff, tq[k] - t0])
rs = pred(al.x, T[good]) - F[good]
print('file starts %.1f s after 08:15:00 UTC; offset %.0f Hz; rms %.1f Hz'
      % (al.x[1], al.x[0], np.sqrt(np.mean(rs**2))))
