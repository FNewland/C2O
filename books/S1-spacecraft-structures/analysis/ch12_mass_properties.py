#!/usr/bin/env python3
"""S1 Ch. 12 WE 12.2-12.3 -- EOSAT-1 mass properties, CG migration and thrust-line offset.

Unit layout: EOSAT1_EXTENSIONS.md E-10 (same table as 00_baseline_check.py).  Each item is
modelled as a uniform solid box (or a thin plate / thin shell where stated) about its own
centroid, then moved by the parallel-axis theorem.  Unit envelopes are ASSUMPTIONS listed below.
Configs: prop.yaml (masses, thrust, offset), aocs.yaml (inertia, wheel torque and momentum
authority), geometry.yaml (envelope, thruster position, wing panels), tcs.yaml (node masses).
Writes analysis/out/ch12_mass_properties.json.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
CFG = HERE.parents[2] / "sim" / "configs" / "eosat1"
OUT = HERE / "out"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def box_I(m, dx, dy, dz):
    return m / 12 * np.diag([dy**2 + dz**2, dx**2 + dz**2, dx**2 + dy**2])


def shell_I(m, a, b, c):
    """Thin-walled closed box shell (uniform areal density) of outer size a x b x c."""
    faces = [  # (area, centroid offset vector, plate dims (dx,dy,dz) with zero thickness)
        (b * c, (a / 2, 0, 0), (0, b, c)), (b * c, (-a / 2, 0, 0), (0, b, c)),
        (a * c, (0, b / 2, 0), (a, 0, c)), (a * c, (0, -b / 2, 0), (a, 0, c)),
        (a * b, (0, 0, c / 2), (a, b, 0)), (a * b, (0, 0, -c / 2), (a, b, 0))]
    A = sum(f[0] for f in faces)
    I = np.zeros((3, 3))
    for area, r, d in faces:
        mi = m * area / A
        I += box_I(mi, *d) + mi * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    return I


def main():
    prop, aocs, geom = load("subsystems/prop.yaml"), load("subsystems/aocs.yaml"), load("geometry.yaml")
    a, b, c = geom["bus"]["size_m"]
    m_dry, m_p = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
    pw, ph = geom["wings"][0]["panel_size_m"]
    # Iodine baseline (2026-12-04): the thruster unit is 1.2 kg wet, 96 x 96 x 113 mm [DS]; dry about
    # 0.82 kg (prop.yaml estimate). The 0.33 kg saved against the former 1.15 kg module is held as
    # unallocated margin (prop.yaml), so as-built 11.23 - 0.33 = 10.90 kg and unallocated 1.10 kg.
    PROP_DRY_KG = 0.82
    unalloc = m_dry - (11.23 - (1.15 - PROP_DRY_KG))          # NUMBERS H1.6, iodine baseline
    # name: (mass, centroid, inertia-model, dims)   dims are ASSUMED unit envelopes (m)
    items = {
        "structure":  (3.20, (0, 0, 0), "shell", (a, b, c)),
        "unallocated": (unalloc, (0, 0, 0), "shell", (a, b, c)),
        "panel_px": (0.42, (a / 2, 0, 0), "box", (0.0, b, c)),
        "panel_mx": (0.42, (-a / 2, 0, 0), "box", (0.0, b, c)),
        "panel_py": (0.19, (0, b / 2, 0), "box", (a, 0.0, c)),
        "panel_my": (0.19, (0, -b / 2, 0), "box", (a, 0.0, c)),
        "panel_pz": (0.12, (0, 0, c / 2), "box", (a, b, 0.0)),
        "panel_mz": (0.15, (0, 0, -c / 2), "box", (a, b, 0.0)),
        # stowed stacks on +-X (Ch. 1 finding S1-DR-01: a 209 mm panel cannot lie on the 100 mm +-Y face)
        "wing_py": (1.07, (a / 2 + 0.005, 0, 0), "box", (0.010, pw, ph)),
        "wing_my": (1.07, (-a / 2 - 0.005, 0, 0), "box", (0.010, pw, ph)),
        "payload": (1.10, (0, 0, -0.183 + 0.176 / 2), "box", (0.098, 0.098, 0.176)),
        "prop_dry": (PROP_DRY_KG, (0, 0, 0.052), "box", (0.096, 0.096, 0.113)),
        "propellant": (m_p, (0, 0, 0.052), "box", (0.080, 0.080, 0.060)),     # iodine in the reservoir [ASSUMED envelope]
        "battery": (0.60, (0, -0.075, -0.090), "box", (0.090, 0.060, 0.090)),
        "obc": (0.35, (0, 0.075, -0.090), "box", (0.090, 0.060, 0.060)),
        "ttc": (0.30, (0, 0.075, 0.100), "box", (0.090, 0.060, 0.050)),
        "aocs": (0.90, (0, -0.075, 0.100), "box", (0.090, 0.070, 0.090)),
    }

    def props(sel, wing_state="stowed"):
        M = 0.0; S = np.zeros(3)
        its = {}
        for k, v in items.items():
            if k not in sel:
                continue
            m, r, kind, d = v
            r = np.array(r, float)
            if wing_state == "deployed" and k.startswith("wing"):
                sgn = 1 if k == "wing_py" else -1
                r = np.array([0, sgn * (b / 2 + pw), 0.0])       # two panels span b/2 .. b/2 + 2 pw
                d = (0.0, 2 * pw, ph)                            # in Y-Z plane (drive angle 0: normal +X)
            its[k] = (m, r, kind, d)
            M += m; S += m * r
        cg = S / M
        I = np.zeros((3, 3))
        for k, (m, r, kind, d) in its.items():
            Ic = shell_I(m, *d) if kind == "shell" else box_I(m, *d)
            dr = r - cg
            I += Ic + m * (np.dot(dr, dr) * np.eye(3) - np.outer(dr, dr))
        return M, cg, I

    allk = list(items)
    dry = [k for k in allk if k != "propellant"]
    M_w, cg_w, I_w = props(allk)
    M_d, cg_d, I_d = props(dry)
    M_dep, cg_dep, I_dep = props(dry, "deployed")
    # sensitivity: structure and unallocated mass as uniform SOLID boxes instead of shells
    saved = {k: items[k] for k in ("structure", "unallocated")}
    for k in saved:
        m_, r_, _, d_ = items[k]; items[k] = (m_, r_, "box", d_)
    _, _, I_d_solid = props(dry)
    items.update(saved)
    I_cfg = np.array(aocs["mass_properties"]["inertia_kgm2"], float)
    I_box = m_dry / 12 * np.array([b**2 + c**2, a**2 + c**2, a**2 + b**2])

    # CG migration with propellant fraction
    fr = np.linspace(0, 1, 11)
    thr = np.array(geom["thrusters"][0]["position_m"])
    mig = []
    for f in fr:
        mp = f * m_p
        S = cg_d * M_d + mp * np.array(items["propellant"][1])
        cg = S / (M_d + mp)
        off = math.hypot(cg[1] - thr[1], cg[2] - thr[2])
        mig.append({"fraction": f, "cg_mm": (cg * 1e3).round(3).tolist(), "offset_mm": off * 1e3})

    # thrust torque and wheel momentum
    F0 = prop["thrust_n"]                                   # 0.80 mN, iodine N1 mode
    F_eol = F0                                              # no blowdown: thrust held by the power unit
    off_w = mig[-1]["offset_mm"] * 1e-3
    off_d = mig[0]["offset_mm"] * 1e-3
    rvec_w = cg_w - thr; F = np.array([F0, 0, 0])
    tau_w = np.cross(-rvec_w, F)      # torque about CG of force applied at thr: (thr - cg) x F
    tau_bol = np.cross(thr - cg_w, F)
    tau_eol = np.cross(thr - cg_d, np.array([F_eol, 0, 0]))
    h_w = 0.030                                   # aocs.yaml RW momentum, N m s per wheel
    el = math.radians(30.0)
    hz_auth = 4 * h_w * math.sin(el)              # pyramid el 30 deg: Z authority (aocs.yaml comment 0.060)
    hxy_auth_cfg = 2 * math.cos(el) * math.cos(math.radians(45)) * h_w   # = 0.037 as in aocs.yaml
    tz_auth = 4 * aocs["reaction_wheels"]["max_torque_nm"] * math.sin(el)
    t_sat_bol = hz_auth / abs(tau_bol[2])
    t_sat_eol = hz_auth / abs(tau_eol[2])
    # disposal: 20-min arcs (prop.yaml); one arc = 1200 s of thrust
    t_burn_eol = 1200.0
    dv_burn = F_eol * t_burn_eol / M_d
    t_cap = prop["abort"]["t_burn_max_s"]                     # 1800 s watchdog
    H_burn_eol = abs(tau_eol[2]) * t_burn_eol
    H_cap_bol = abs(tau_bol[2]) * t_cap
    # allowable offset for a burn of duration T at thrust F to use at most half the Z authority
    frac = 0.5                                                  # ASSUMPTION: keep half for control and bias
    off_allow_eol = frac * hz_auth / (F_eol * t_burn_eol)
    off_allow_bol = frac * hz_auth / (F0 * t_cap)
    # 1 mm CG measurement error
    tau_1mm = F0 * 1e-3
    # balance mass needed to null the Y offset with the 0.15 kg E-08 allowance at y = +0.09 m
    y_bal = 0.090
    m_bal_null = -cg_w[1] * M_w / (y_bal - cg_w[1])
    # CDS box use
    lim = np.array([0.020, 0.045, 0.070])
    use = np.abs(cg_w) / lim

    res = {
        "M_wet_kg": M_w, "M_dry_kg": M_d,
        "cg_wet_mm": (cg_w * 1e3).round(2).tolist(), "cg_dry_mm": (cg_d * 1e3).round(2).tolist(),
        "cds_use_frac": use.round(3).tolist(),
        "I_wet_stowed": I_w.round(4).tolist(), "I_dry_stowed": I_d.round(4).tolist(),
        "I_dry_stowed_solid_structure": I_d_solid.round(4).tolist(),
        "I_dry_deployed": I_dep.round(4).tolist(), "cg_deployed_mm": (cg_dep * 1e3).round(2).tolist(),
        "I_cfg_diag": np.diag(I_cfg).tolist(), "I_uniform_box": I_box.round(4).tolist(),
        "dev_unit_model_vs_cfg_pct": (100 * (np.diag(I_d) - np.diag(I_cfg)) / np.diag(I_cfg)).round(1).tolist(),
        "deployed_over_cfg": (np.diag(I_dep) / np.diag(I_cfg)).round(2).tolist(),
        "migration": mig, "F_bol_N": F0, "F_eol_N": F_eol,
        "tau_bol_mNm": (tau_bol * 1e3).round(3).tolist(), "tau_eol_mNm": (tau_eol * 1e3).round(3).tolist(),
        "hz_authority_Nms": hz_auth, "hxy_authority_cfg_Nms": hxy_auth_cfg, "tz_authority_mNm": tz_auth * 1e3,
        "t_sat_bol_s": t_sat_bol, "t_sat_eol_s": t_sat_eol, "t_burn_disposal_eol_s": t_burn_eol,
        "t_burn_cap_s": t_cap, "H_disposal_burn_Nms": H_burn_eol, "H_tcap_bol_Nms": H_cap_bol, "dv_per_arc_m_s": dv_burn, "prop_dry_kg": PROP_DRY_KG, "unallocated_kg": unalloc,
        "H_ratio_disposal": H_burn_eol / hz_auth,
        "offset_allow_eol_mm": off_allow_eol * 1e3, "offset_allow_bol_mm": off_allow_bol * 1e3,
        "tau_per_mm_bol_mNm": tau_1mm * 1e3, "H_per_mm_tcap_Nms": tau_1mm * t_cap,
        "balance_mass_to_null_y_kg": m_bal_null,
    }
    return res


if __name__ == "__main__":
    r = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "ch12_mass_properties.json").write_text(json.dumps(r, indent=2, default=float))
    for k, v in r.items():
        if k != "migration":
            print(k, v)
    for m in r["migration"][::5]:
        print(m)
