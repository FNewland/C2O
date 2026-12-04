#!/usr/bin/env python3
"""S6 Chapter 9 - CCSDS CUC field design, encoding/decoding, leap seconds,
and an Allan-deviation demonstration on synthetic oscillator noise.

    python3 books/S6-onboard-computers-fpgas/analysis/ch09_cuc.py

Writes results_ch09_cuc.json (used by fig_S6_09_1 and the chapter text).

CUC rules used (CCSDS 301.0-B-4, section 3.2): the T-field is a binary count
of coarse seconds (1 to 4 octets) and fractional seconds (0 to 3 octets) from
an epoch; the P-field octet carries an extension flag (bit 0), the time-code
identification (bits 1-3: 001 = 1958 TAI epoch, 010 = agency-defined epoch),
the number of coarse octets minus one (bits 4-5) and the number of fine
octets (bits 6-7).
EOSAT-1: 4 + 2 octets, epoch J2000 = 2000-01-01T12:00:00 (mission.yaml
time_epoch; manual 12 section 3). The PUS secondary header carries the T-field
only; the P-field is implicit (fixed by the mission).
"""
from __future__ import annotations

import json
import struct
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
mission = yaml.safe_load(open(CFG / "mission.yaml", encoding="utf-8"))
orbit = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))

EPOCH = datetime.fromisoformat(mission["time_epoch"]).replace(tzinfo=timezone.utc)
JY = 365.25 * 86400
R = {}


def put(k, v, u, note=""):
    R[k] = dict(value=v, unit=u, note=note)


def pfield(coarse, fine, agency=True):
    code = 0b010 if agency else 0b001
    return (0 << 7) | (code << 4) | ((coarse - 1) << 2) | fine


def encode(t: datetime, coarse=4, fine=2):
    s = (t - EPOCH).total_seconds()
    c = int(s // 1)
    f = int(round((s - c) * 2 ** (8 * fine)))
    if f == 2 ** (8 * fine):
        c, f = c + 1, 0
    return c.to_bytes(coarse, "big") + f.to_bytes(fine, "big")


def decode(b: bytes, coarse=4, fine=2):
    c = int.from_bytes(b[:coarse], "big")
    f = int.from_bytes(b[coarse:coarse + fine], "big")
    return EPOCH + timedelta(seconds=c + f / 2 ** (8 * fine))


# --------------------------------------------------- field-width table
rows = []
for c, f in [(4, 2), (3, 1), (4, 3), (4, 1), (2, 2), (4, 0)]:
    res = 1 / 2 ** (8 * f)
    span = 2 ** (8 * c)
    wrap = EPOCH + timedelta(seconds=span) if span < 2**33 else None
    rows.append(dict(coarse=c, fine=f, resolution_s=res, span_s=span,
                     span_days=span / 86400, span_years=span / JY,
                     wrap=wrap.strftime("%Y-%m-%d") if wrap else None,
                     pfield_agency=f"0x{pfield(c, f):02X}",
                     pfield_1958=f"0x{pfield(c, f, agency=False):02X}"))
R["field_table"] = rows
put("res_4p2_us", 1e6 / 2**16, "us")
put("res_3p1_ms", 1e3 / 2**8, "ms")
put("res_4p3_ns", 1e9 / 2**24, "ns")
put("span_4_years", 2**32 / JY, "yr")
put("span_3_days", 2**24 / 86400, "day")
put("span_2_hours", 2**16 / 3600, "h")
put("pfield_4p2_agency", f"0x{pfield(4, 2):02X}", "-")
put("pfield_4p2_1958", f"0x{pfield(4, 2, agency=False):02X}", "-")
put("wrap_4p2", rows[0]["wrap"], "date")

# -------------------------------------------------- worked encode/decode
t0 = datetime.fromisoformat(orbit["t0_epoch"].replace("Z", "+00:00"))
ex = t0 + timedelta(seconds=0.25)
b = encode(ex)
put("t0_epoch", orbit["t0_epoch"], "-")
put("example_time", ex.isoformat(), "-", "mission T-0 plus 0.25 s")
put("example_coarse", int.from_bytes(b[:4], "big"), "s")
put("example_fine", int.from_bytes(b[4:], "big"), "LSB")
put("example_hex", b.hex(" ").upper(), "-")
back = decode(b)
put("example_roundtrip_err_s", (back - ex).total_seconds(), "s", "check: decode(encode(t)) - t")
# second check: struct big-endian packing agrees
c_chk, f_chk = struct.unpack(">IH", b)
assert c_chk == R["example_coarse"]["value"] and f_chk == R["example_fine"]["value"]

# decode a hex dump (Problem 9.5)
dump = bytes.fromhex("3A1B2C4D8000")
put("dump_decoded", decode(dump).isoformat(), "-", "3A 1B 2C 4D 80 00")
put("dump_coarse", int.from_bytes(dump[:4], "big"), "s")

# -------------------------------------------------- leap seconds
# BIPM leap-second table [BIPM-LEAPTAB]: leap seconds introduced at
# 2006-01-01, 2009-01-01, 2012-07-01, 2015-07-01, 2017-01-01; TAI-UTC = 37 s
# after 2017-01-01 (32 s from 1999-01-01).
leaps = ["2006-01-01", "2009-01-01", "2012-07-01", "2015-07-01", "2017-01-01"]
n_leap = sum(1 for d in leaps if EPOCH.date().isoformat() < d < t0.date().isoformat())
put("leaps_epoch_to_t0", n_leap, "s", "leap seconds between J2000 and T-0")
put("tai_minus_utc_2000", 32, "s")
put("tai_minus_utc_t0", 32 + n_leap, "s")
put("tt_minus_tai", 32.184, "s", "TT = TAI + 32.184 s (definition)")
put("elapsed_utc_naive_s", (t0 - EPOCH).total_seconds(), "s",
    "calendar subtraction, ignores leap seconds (what the simulator's CUC counts)")
put("elapsed_si_s", (t0 - EPOCH).total_seconds() + n_leap, "s",
    "SI seconds actually elapsed between the two UTC instants")

# -------------------------------------------------- Allan deviation demo
rng = np.random.default_rng(20261201)
N = 2**18
tau0 = 1.0


def oadev(y, m):
    """Overlapping Allan deviation of fractional-frequency data y at tau = m*tau0."""
    x = np.concatenate([[0.0], np.cumsum(y)]) * tau0       # phase (s)
    d = x[2 * m:] - 2 * x[m:-m] + x[:-2 * m]
    return np.sqrt(np.mean(d**2) / (2 * (m * tau0) ** 2))


# illustrative noise levels for oscillator classes [ASSUMPTION A9.5: chosen
# to show the shapes; they are not data-sheet values]
classes = {
    "TCXO": dict(wfm=1e-9, rwfm=2e-11, drift_per_day=1e-9),
    "OCXO": dict(wfm=1e-11, rwfm=2e-13, drift_per_day=1e-10),
    "CSAC": dict(wfm=3e-10, rwfm=1e-13, drift_per_day=1e-11),
}
m_list = np.unique(np.round(np.logspace(0, np.log10(N // 8), 22)).astype(int))
adev = {}
for name, p in classes.items():
    y = p["wfm"] * rng.standard_normal(N)
    y += np.cumsum(p["rwfm"] * rng.standard_normal(N))
    y += p["drift_per_day"] / 86400 * np.arange(N) * tau0
    adev[name] = dict(tau=(m_list * tau0).tolist(),
                      adev=[float(oadev(y, int(m))) for m in m_list], params=p)
# check: pure white FM has slope -1/2 and sigma(tau0) = wfm
yw = 1e-9 * rng.standard_normal(N)
s1, s64 = oadev(yw, 1), oadev(yw, 64)
put("adev_whitefm_tau1", float(s1), "-", "expected 1e-9")
put("adev_whitefm_slope", float(np.log10(s64 / s1) / np.log10(64)), "-", "expected -0.5")
# check: pure linear frequency drift D gives sigma = D tau / sqrt(2)
D = 1e-9 / 86400
yd = D * np.arange(N) * tau0
put("adev_drift_ratio", float(oadev(yd, 100) / (D * 100 / np.sqrt(2))), "-", "expected 1")
R["adev"] = adev

# ------------------------------------------------- time error from noise
# time error after T with only constant offset y0 and drift D:
# x(T) = y0 T + D T^2 / 2 ; compare offset vs ageing terms for the TCXO case
y0 = 12e-6
Dd = classes["TCXO"]["drift_per_day"] / 86400
for T_day in (1, 7, 30):
    T = T_day * 86400
    put(f"x_offset_{T_day}d_s", y0 * T, "s")
    put(f"x_ageing_{T_day}d_s", 0.5 * Dd * T**2, "s")

(HERE / "results_ch09_cuc.json").write_text(json.dumps(R, indent=1, default=str),
                                             encoding="utf-8")
for k, v in R.items():
    if k in ("adev",):
        continue
    if k == "field_table":
        for r in v:
            print("CUC", r)
        continue
    print(f"{k:28s} {v['value']} {v['unit']}  {v['note']}")
