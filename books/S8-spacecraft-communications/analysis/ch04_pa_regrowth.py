#!/usr/bin/env python3
"""S8 Chapter 4: spectral regrowth of filtered QPSK, OQPSK and GMSK through a saturating PA.

PA model: Rapp solid-state model (AM/AM only),
    |y| = |x| / (1 + (|x|/A_sat)^(2p))^(1/(2p)),  p = 2  [ASSUMPTION: typical SSPA
    smoothness 2-3; Rapp has no AM/PM, which flatters the result slightly].
Input back-off IBO = 10 log10(A_sat^2 / mean|x|^2).

For each IBO: output back-off (OBO), adjacent-channel power ratio (ACPR: power
in a channel of width (1+alpha)Rs centred at +/-(1+alpha)Rs, relative to the
main channel), PSD level at 1.0 Rs offset relative to the in-band level, and
the fraction of output power outside the (1+alpha)Rs occupied bandwidth.

Worked example 4.2 operating point [EXTENSION E9]: EOSAT-1 NOMINAL 2.0 W at the
PA's 33 dBm rated output, read here as 1 dB below saturation output (IBO such
that OBO = 1 dB), a common rating point for a small SSPA [ASSUMPTION].

Run: python3 analysis/ch04_pa_regrowth.py [--json f] [--series out.npz]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("ob", HERE.parent / "ch04_occupied_bw.py")
ob = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ob)
P = 2.0


def rapp(x, asat, p=P):
    a = np.abs(x)
    return x / (1 + (a / asat) ** (2 * p)) ** (1 / (2 * p))


def metrics(y):
    f, p = ob.psd(y)
    bw = 1 + ob.ALPHA
    df = f[1] - f[0]
    main = p[np.abs(f) <= bw / 2].sum() * df
    adj = p[(f >= bw / 2) & (f < 3 * bw / 2)].sum() * df
    tot = p.sum() * df
    inband = np.median(p[np.abs(f) < 0.3])
    at1 = p[np.argmin(np.abs(f - 1.0))]
    return {"acpr_db": float(10 * np.log10(adj / main)),
            "psd_at_1Rs_dbc": float(10 * np.log10(at1 / inband)),
            "out_of_occupied_pct": float(100 * (tot - main) / tot)}, f, p


def main(series=None):
    out = {"rapp_p": P}
    curves = {}
    ibos = [20, 12, 9, 6, 4, 3, 2, 1, 0, -2]
    for kind in ("qpsk", "oqpsk", "gmsk"):
        x = ob.waveform(kind, nsym=40000, seed=5)
        x = x / math.sqrt(np.mean(np.abs(x) ** 2))
        rows = []
        for ibo in ibos:
            asat = 10 ** (ibo / 20)
            y = rapp(x, asat)
            obo = 10 * np.log10(asat ** 2 / np.mean(np.abs(y) ** 2))
            # saturated output power of Rapp: A_sat^2 -> OBO relative to that
            m, f, p = metrics(y)
            m.update({"ibo_db": ibo, "obo_db": float(obo)})
            rows.append(m)
            if ibo in (20, 3, 0) and series is not None:
                curves[f"{kind}_{ibo}"] = (f, p)
        out[kind] = rows
    # operating point: find IBO giving OBO = 1 dB for QPSK and OQPSK (fine search)
    op = {}
    for kind in ("qpsk", "oqpsk"):
        x = ob.waveform(kind, nsym=40000, seed=5)
        x = x / math.sqrt(np.mean(np.abs(x) ** 2))
        best = None
        for ibo in np.arange(-3, 8.01, 0.05):
            asat = 10 ** (ibo / 20)
            y = rapp(x, asat)
            obo = 10 * np.log10(asat ** 2 / np.mean(np.abs(y) ** 2))
            if best is None or abs(obo - 1.0) < abs(best[1] - 1.0):
                best = (ibo, obo, y)
        m, _, _ = metrics(best[2])
        m.update({"ibo_db": float(best[0]), "obo_db": float(best[1])})
        op[kind] = m
        # back-off needed for ACPR <= -30 dB
        for ibo in np.arange(0, 20.01, 0.1):
            asat = 10 ** (ibo / 20)
            y = rapp(x, asat)
            mm, _, _ = metrics(y)
            if mm["acpr_db"] <= -30.0:
                op[kind]["ibo_for_acpr_m30_db"] = float(ibo)
                op[kind]["obo_for_acpr_m30_db"] = float(10 * np.log10(asat ** 2 / np.mean(np.abs(y) ** 2)))
                break
    out["operating_point_obo1"] = op
    # hard limiter (p -> infinity): y = x/|x|, the fully saturated limit
    hl = {}
    for kind in ("qpsk", "oqpsk", "gmsk"):
        x = ob.waveform(kind, nsym=40000, seed=5)
        y = x / np.maximum(np.abs(x), 1e-9)
        hl[kind], _, _ = metrics(y)
    out["hard_limiter"] = hl
    # linear reference (no PA) ACPR = filter limited
    xq = ob.waveform("qpsk", nsym=40000, seed=5)
    out["linear_qpsk"], _, _ = metrics(xq)
    if series:
        np.savez(series, **{f"{k}_f": v[0] for k, v in curves.items()},
                 **{f"{k}_p": v[1] for k, v in curves.items()},
                 ibos=np.array(ibos),
                 qpsk_acpr=np.array([r["acpr_db"] for r in out["qpsk"]]),
                 oqpsk_acpr=np.array([r["acpr_db"] for r in out["oqpsk"]]),
                 gmsk_acpr=np.array([r["acpr_db"] for r in out["gmsk"]]),
                 qpsk_obo=np.array([r["obo_db"] for r in out["qpsk"]]),
                 oqpsk_obo=np.array([r["obo_db"] for r in out["oqpsk"]]))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    ap.add_argument("--series")
    a = ap.parse_args()
    r = main(a.series)
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
