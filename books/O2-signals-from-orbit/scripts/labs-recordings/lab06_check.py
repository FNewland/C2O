"""Reconstruction of the lost scripts/lab06_check.py (Lab 6 steps 3-6). Detector: Lab 5 step 2 busy rows
(1 dB over median of the |f|<20 kHz mean, 9-row smoothing), runs of >= 5 rows (0.05 s). Carrier: coarse peak of the
smoothed excess spectrum, then power-weighted centroid within +-6 kHz. C over +-6 kHz, core rows > half max.
Flyby fit started on the stronger half of detections; keep |f - fit| < 1 kHz. Elevations from SGP4 aligned at the
fit t0, file time scaled by the lost-time factor (1/0.99134 for T-MicroSat-2, 1.0923 for CANVAS)."""
import numpy as np, sys
from scipy.optimize import least_squares
from skyfield.api import load as skl, EarthSatellite, wgs84
from lab06_link_budget import budget
import os
REC = os.environ.get("SATLINK_REC_DIR", "data/recordings")
fs, N = 100e3, 1024
PASSES = {
 "tms": dict(file="tmicrosat2_chan100k.cf32", f=401.025e6, lost=1/0.99134, tca=(2026,8,4,8,24,4),
    tle=("1 68433U 26067T   26215.86354985  .00004214  00000-0  21159-3 0  9991","2 68433  97.4598 173.5270 0003654 249.6347 110.4494 15.17825338 19169")),
 "canvas": dict(file="canvas_chan100k.cf32", f=437.25e6, lost=1.0923, tca=(2026,8,2,10,16,41),
    tle=("1 68635U 26074J   26213.63337924  .00011785  00000-0  45401-3 0  9997","2 68635  60.0240   3.3409 0035290  57.7092 302.7399 15.26231604 17720"))}
def flyby(p, t):
    foff, A, B, t0 = p; u = B*(t-t0); return foff - A*u/np.sqrt(1+u*u)
def run(key, minlen=5, thr=1.0, smooth=9, central=20e3, h=600e3, verbose=True):
    P = PASSES[key]
    x = np.memmap(os.path.join(REC, P["file"]), dtype=np.complex64, mode="r")
    nrow = x.size // N; w = np.hanning(N)
    F = np.empty((nrow, N), np.float32)
    for r0 in range(0, nrow, 2000):
        y = np.asarray(x[r0*N:min(r0+2000, nrow)*N]).reshape(-1, N)
        F[r0:r0+y.shape[0]] = np.abs(np.fft.fftshift(np.fft.fft(y*w, axis=1), axes=1))**2/(fs*np.sum(w**2))
    f = np.fft.fftshift(np.fft.fftfreq(N, 1/fs)); t = np.arange(nrow)*N/fs
    p = F[:, np.abs(f) < central].mean(1); p = np.convolve(p, np.ones(smooth)/smooth, "same")
    busy = 10*np.log10(p/np.median(p)) > thr
    quiet = ~np.convolve(busy, np.ones(200), "same").astype(bool)
    N0 = F[quiet].mean(0)
    d = np.diff(np.r_[0, busy.astype(int), 0]); st = np.flatnonzero(d == 1); en = np.flatnonzero(d == -1)
    keep = (en-st) >= minlen; st, en = st[keep], en[keep]
    T, FC, CN0 = [], [], []
    for a, b in zip(st, en):
        S = F[a:b] - N0
        m = np.abs(f) < central
        sp = np.convolve(S.mean(0), np.ones(9)/9, "same")      # smoothed excess spectrum
        k0 = np.flatnonzero(m)[np.argmax(sp[m])]                # coarse peak
        win = np.abs(f - f[k0]) < 6e3
        spw = np.clip(sp[win], 0, None)
        fc = (f[win]*spw).sum()/spw.sum()                       # power-weighted centroid near the peak
        band = np.abs(f - fc) < 6e3
        Crow = S[:, band].sum(1)*fs/N
        core = Crow > 0.5*Crow.max()
        CN0.append(10*np.log10(Crow[core].mean()/N0[band].mean()))
        T.append(t[a:b].mean()+N/fs/2); FC.append(fc)
    T, FC, CN0 = map(np.array, (T, FC, CN0))
    s_ = CN0 > np.median(CN0)                                  # start the fit on the stronger half
    best=None
    for t0 in np.linspace(T.min(), T.max(), 21):
      for foff in (-6000,-3000,0):
       for A in (6000, 10000):
        r = least_squares(lambda q: flyby(q, T[s_])-FC[s_], [foff, A, 0.013, t0], loss="soft_l1", f_scale=300)
        if best is None or r.cost < best.cost: best = r
    r = best
    for _ in range(3):
        k = np.abs(FC - flyby(r.x, T)) < 1000
        r = least_squares(lambda q: flyby(q, T[k])-FC[k], r.x, loss="soft_l1", f_scale=300)
    on = np.abs(FC - flyby(r.x, T)) < 1000
    ts = skl.timescale(); st_ = wgs84.latlon(43.3601, -80.3127, elevation_m=265)
    sat = EarthSatellite(*P["tle"], key, ts)
    tw = ts.utc(*P["tca"][:5], P["tca"][5] + np.arange(-900, 900, 0.5))
    alt, az, dist = (sat - st_).at(tw).altaz(); i0 = np.argmin(dist.km)
    tgrid = (np.arange(len(dist.km)) - i0)*0.5
    el = np.interp((T - r.x[3])*P["lost"], tgrid, alt.degrees)
    pred = budget(el, f=P["f"], h=h)["cn0"]
    dd = CN0[on]-pred[on]
    if verbose:
        print(f"{key}: {on.sum()} on curve of {len(T)} detections; t0 {r.x[3]:.2f}; median CN0 {np.median(CN0[on]):.1f}; budget median {np.median(pred[on]):.1f}; "
              f"diff median {np.median(dd):+.1f} 10-90 {np.percentile(dd,10):.1f}..{np.percentile(dd,90):.1f}; el {el[on].min():.0f}-{el[on].max():.0f}; all-det median {np.median(CN0):.1f}")
    return dict(T=T, FC=FC, CN0=CN0, on=on, el=el, pred=pred, p=r.x)
if __name__ == "__main__":
    for k in ("tms", "canvas"):
        R = run(k)
