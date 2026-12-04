#!/usr/bin/env python3
"""S8 Chapter 4: modulator I/Q gain and phase imbalance.

Model (transmitter quadrature modulator): y = mu x + nu conj(x), with
    mu = (1 + g e^{-j phi}) / 2,   nu = (1 - g e^{+j phi}) / 2,
g = 10^(gain_db/20), phi = phase error. Image rejection ratio IRR = |mu|^2/|nu|^2.

Cases: the rfsim.yaml example impairment (0.5 dB, 2 deg) and the CCSDS 401
sec. 2.4.12A limit (0.5 dB, 5 deg); plus a sweep for the figure-free table.

Outputs per case: IRR, image level (dBc), EVM (rms, QPSK, after ideal gain and
phase normalisation), and the Eb/N0 degradation at BER 1e-5 for BPSK and QPSK
with an ideal coherent receiver (exact average over the constellation points of
the Gaussian-tail error probability). Check: g = 1, phi = 0 gives infinite IRR
and zero degradation; small-angle IRR ~ 4/(dg^2 + phi^2).

Run: python3 analysis/ch04_iq_imbalance.py [--json f]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy import optimize, special


def q(x):
    return 0.5 * special.erfc(x / math.sqrt(2))


def mu_nu(gain_db, phi_deg):
    g = 10 ** (gain_db / 20)
    ph = math.radians(phi_deg)
    mu = (1 + g * np.exp(-1j * ph)) / 2
    nu = (1 - g * np.exp(1j * ph)) / 2
    return mu, nu


def ber(ebn0_db, gain_db, phi_deg, mod):
    mu, nu = mu_nu(gain_db, phi_deg)
    ebn0 = 10 ** (ebn0_db / 10)
    if mod == "bpsk":
        pts = [1.0, -1.0]
        bits = 1
    else:
        pts = [(a + 1j * b) / math.sqrt(2) for a, b in itertools.product((1, -1), (1, -1))]
        bits = 2
    ys = [mu * s + nu * np.conj(s) for s in pts]
    # receiver normalises by mu (AGC + carrier phase lock on the wanted term)
    zs = [y / mu for y in ys]
    es = np.mean([abs(y) ** 2 for y in ys]) / abs(mu) ** 2     # transmitted energy after normalisation
    # Es/N0 = bits * Eb/N0 with Es = average transmitted symbol energy
    n0 = es / (bits * ebn0)
    sig = math.sqrt(n0 / 2)
    pe = 0.0
    for s, z in zip(pts, zs):
        pe += q(abs(z.real) / sig) if abs(s.real) > 0 else 0.0
        if mod == "qpsk":
            pe += q(abs(z.imag) / sig)
    return pe / (len(pts) * bits)


def req_ebn0(gain_db, phi_deg, mod, target=1e-5):
    return optimize.brentq(lambda e: math.log10(ber(e, gain_db, phi_deg, mod)) - math.log10(target), 0, 20)


def case(gain_db, phi_deg):
    mu, nu = mu_nu(gain_db, phi_deg)
    irr = abs(mu) ** 2 / abs(nu) ** 2
    dg = 10 ** (gain_db / 20) - 1
    ph = math.radians(phi_deg)
    ideal_b = req_ebn0(0, 0, "bpsk")
    ideal_q = req_ebn0(0, 0, "qpsk")
    return {"gain_db": gain_db, "phase_deg": phi_deg,
            "irr_db": 10 * math.log10(irr), "image_dbc": -10 * math.log10(irr),
            "irr_small_angle_db": 10 * math.log10(4 / (dg ** 2 + ph ** 2)),
            "evm_rms_pct": 100 * abs(nu) / abs(mu),
            "deg_bpsk_db": req_ebn0(gain_db, phi_deg, "bpsk") - ideal_b,
            "deg_qpsk_db": req_ebn0(gain_db, phi_deg, "qpsk") - ideal_q}


def main():
    out = {"ideal_req_bpsk_db": req_ebn0(0, 0, "bpsk"), "ideal_req_qpsk_db": req_ebn0(0, 0, "qpsk"),
           "rfsim_example": case(0.5, 2.0), "ccsds401_limit": case(0.5, 5.0),
           "gain_only": case(0.5, 0.0), "phase_only_5": case(0.0, 5.0),
           "sweep": [case(gdb, ph) for gdb in (0.1, 0.2, 0.5, 1.0) for ph in (1.0, 2.0, 5.0)]}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    r = main()
    print(json.dumps(r, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(r, indent=2), encoding="utf-8")
