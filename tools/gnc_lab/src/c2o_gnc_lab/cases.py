"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.gnc_lab.attitude/1``        vector-observation solvers, covariance, TRIAD, trackers
* ``c2o.gnc_lab.estimator/1``       MEKF steady state, coast, gate, NEES Monte Carlo
* ``c2o.gnc_lab.magcal/1``          attitude-independent magnetometer calibration
* ``c2o.gnc_lab.control/1``         PD loop design per mode, B-dot, momentum dump
* ``c2o.gnc_lab.closed_loop/1``     closed-loop simulation, Monte Carlo, verification
* ``c2o.gnc_lab.orbit_determination/1``  batch / EKF orbit determination, manoeuvre hand-off
* ``c2o.gnc_lab.export/1``          simulator configuration export and SIL comparison
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import yaml

from . import TOOL, __version__
from . import control as C
from . import dynamics as D
from . import magcal as MC
from . import mekf as M
from . import montecarlo as MCa
from . import od as OD
from . import quat as Q
from . import wahba as W
from ._core import i18n, numbers
from .caseio import ARCSEC, DEG, CaseError, Ref, arr, keys, load, opt, q, source_of

_LANG: list[str | None] = [None]
i18n.register(Path(__file__).resolve().parent / "i18n")

#: method -> status. "benchmarked": a published open case is reproduced (VALIDATION.md);
#: every other method is an engineering estimate and writes NUMBERS rows of kind "estimated".
STATUS = {"wahba_covariance": "benchmarked", "riccati": "benchmarked", "batch_ls": "benchmarked",
          "wahba_solvers": "engineering estimate", "triad": "engineering estimate",
          "trackers": "engineering estimate", "mekf_mc": "engineering estimate",
          "coast": "engineering estimate", "magcal": "engineering estimate",
          "loop": "engineering estimate", "bdot": "engineering estimate",
          "desat": "engineering estimate", "closed_loop": "engineering estimate",
          "ekf": "engineering estimate", "manoeuvre": "engineering estimate",
          "sil": "engineering estimate"}


def _t(key: str, **kw) -> str:
    return i18n.t("gnc_lab." + key, _LANG[0], **kw)


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    status: dict[str, str] = field(default_factory=dict)
    series: dict = field(default_factory=dict, repr=False)
    files: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed, "method_status": self.status,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data, "files": {k: str(v) for k, v in self.files.items()}}


def _status(res: CaseResult, method: str) -> str:
    s = STATUS[method]
    res.status[method] = s
    return s


def _row(res: CaseResult, label, value, unit, inputs, check, method: str, basis: str = ""):
    est = STATUS[method] != "benchmarked"
    res.rows.append(numbers.NumberRow(
        value=value, unit=unit, label=label, tool=TOOL, version=__version__,
        inputs_sha=numbers.inputs_sha(inputs), check=check,
        kind="estimated" if est else "calculated",
        basis=(basis or _t("status.estimate")) if est else basis))


def _f(x, n=4):
    return float(f"{x:.{n}g}")


# ------------------------------------------------------------------ attitude determination
ATT_KEYS = {"observations", "monte_carlo", "triad", "trackers", "checks"}


def run_attitude(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.attitude/1", ATT_KEYS, eosat1_root)
    res = CaseResult("attitude", c.get("title", _t("title.attitude")), {})
    chk = c.get("checks") or {}
    keys(chk, {"predicted_sigma_arcsec", "predicted_tol_pct", "mc_tol_pct"}, "checks")
    if "observations" in c:
        ob = c["observations"]
        keys(ob, {"body", "sigma", "name"}, "observations")
        b = [np.asarray(v, float) for v in ob["body"]]
        sig = q(ob["sigma"], "angle", "observations.sigma")
        _status(res, "wahba_covariance")
        P = W.covariance(b, sig)
        diag = np.diag(P) / ARCSEC ** 2
        sd = np.sqrt(np.diag(P)) / ARCSEC
        res.data["covariance_diag_arcsec2"] = diag.tolist()
        res.data["sigma_arcsec"] = sd.tolist()
        tab = [[ax, f"{d:.4g}", f"{s:.4g}"] for ax, d, s in zip("XYZ", diag, sd)]
        for ax, s in zip("XYZ", sd):
            _row(res, _t("n.att_sigma", axis=ax, name=ob.get("name", "")), float(s), "arcsec",
                 [ob["body"], sig], "P = [sum (I - b b^T) / sigma^2]^-1", "wahba_covariance")
        if "monte_carlo" in c:
            mc = c["monte_carlo"]
            keys(mc, {"runs", "seed", "solvers", "noise_on"}, "monte_carlo")
            _status(res, "wahba_solvers")
            out = {}
            for solver in mc.get("solvers", ["q_method"]):
                r = W.monte_carlo(b, sig, int(mc["runs"]), int(mc["seed"]), solver,
                                  mc.get("noise_on", "reference"))
                rss = np.array(r["rss_axis_rad"]) / ARCSEC
                out[solver] = {"rss_axis_arcsec": rss.tolist(), "rss_cross_arcsec": r["rss_cross_rad"] / ARCSEC,
                               "max_axis_arcsec": (np.array(r["max_axis_rad"]) / ARCSEC).tolist(),
                               "loss_min": r["loss_min"], "loss_max": r["loss_max"],
                               "loss_mean": r["loss_mean"], "runs": r["n"], "seed": r["seed"]}
                tab.append([f"MC {solver}", f"RSS {rss[0]:.4g} / {rss[1]:.4g} / {rss[2]:.4g}",
                            f"loss {r['loss_min']:.3g}..{r['loss_max']:.3g}"])
                tol = float(chk.get("mc_tol_pct", 10.0)) / 100.0
                ok = all(abs(rss[i] / sd[i] - 1.0) <= tol for i in range(3) if sd[i] > 0)
                res.checks.append(Check(_t("k.mc_vs_cov", solver=solver), ok,
                                        f"RSS {np.round(rss, 3).tolist()} vs sigma {np.round(sd, 3).tolist()} arcsec (tol {tol:.0%})"))
            res.data["monte_carlo"] = out
        if "predicted_sigma_arcsec" in chk:
            exp = np.asarray(chk["predicted_sigma_arcsec"], float)
            tol = float(chk.get("predicted_tol_pct", 1.0)) / 100.0
            ok = bool(np.all(np.abs(sd / exp - 1.0) <= tol))
            res.checks.append(Check(_t("k.cov_published"), ok,
                                    f"{np.round(sd, 3).tolist()} vs {exp.tolist()} arcsec"))
        res.tables.append((_t("t.covariance"), [_t("h.axis"), _t("h.var_arcsec2"), _t("h.sigma_arcsec")], tab))
    if "triad" in c:
        _status(res, "triad")
        rows = []
        out = []
        for tr in c["triad"]:
            keys(tr, {"name", "separation", "sigma1", "sigma2", "mc_runs", "seed"}, "triad[]")
            th = q(tr["separation"], "angle", "triad.separation")
            s1, s2 = q(tr["sigma1"], "angle", "triad.sigma1"), q(tr["sigma2"], "angle", "triad.sigma2")
            b1, b2 = np.array([1.0, 0, 0]), np.array([math.cos(th), math.sin(th), 0.0])
            P = W.triad_covariance(b1, b2, s1, s2)
            rss = math.sqrt(np.trace(P)) / DEG
            about = math.sqrt(P[0, 0]) / DEG
            d = {"name": tr.get("name", ""), "separation_deg": th / DEG, "rss_deg": rss, "about_b1_deg": about}
            if "mc_runs" in tr:
                Cm = W.triad_error_mc(b1, b2, s1, s2, int(tr["mc_runs"]), int(tr.get("seed", 0)))
                d["mc_rss_deg"] = math.sqrt(np.trace(Cm)) / DEG
                d["mc_about_b1_deg"] = math.sqrt(Cm[0, 0]) / DEG
            out.append(d)
            rows.append([d["name"], f"{th / DEG:.4g}", f"{rss:.4g}", f"{about:.4g}",
                         f"{d.get('mc_rss_deg', float('nan')):.4g}"])
            _row(res, _t("n.triad", name=d["name"]), rss, "deg", tr, "Shuster-Oh covariance", "triad")
        res.data["triad"] = out
        res.tables.append((_t("t.triad"), [_t("h.case"), _t("h.separation_deg"), _t("h.rss_deg"),
                                           _t("h.about_b1_deg"), _t("h.mc_rss_deg")], rows))
    if "trackers" in c:
        _status(res, "trackers")
        tk = c["trackers"]
        keys(tk, {"boresights", "nea_cross", "nea_roll"}, "trackers")
        nc, nr = q(tk["nea_cross"], "angle", "trackers.nea_cross"), q(tk["nea_roll"], "angle", "trackers.nea_roll")
        covs = [M.tracker_covariance(np.asarray(bs, float), nc, nr) for bs in tk["boresights"]]
        Pf = M.fuse_trackers(covs)
        s = np.sqrt(np.diag(Pf)) / ARCSEC
        res.data["trackers"] = {"fused_sigma_arcsec": s.tolist(),
                                "worst_axis_arcsec": float(math.sqrt(np.linalg.eigvalsh(Pf).max()) / ARCSEC),
                                "rss_arcsec": float(math.sqrt(np.trace(Pf)) / ARCSEC)}
        res.tables.append((_t("t.trackers"), [_t("h.axis"), _t("h.sigma_arcsec")],
                           [[ax, f"{v:.4g}"] for ax, v in zip("XYZ", s)]))
        for ax, v in zip("XYZ", s):
            _row(res, _t("n.fused", axis=ax), float(v), "arcsec", tk, "information sum", "trackers")
    return res


# ------------------------------------------------------------------ estimator
EST_KEYS = {"gyro", "star_tracker", "dt", "cases", "nees", "coast", "benchmark_rw", "checks"}


def _gyro(g: dict, where="gyro") -> M.GyroModel:
    keys(g, {"arw", "arw_dps_rtsec", "bias_sigma", "bias_ss_dps", "bias_tau", "bias_tau_s", "rrw"}, where)
    arw = q(g["arw_dps_rtsec"], "x", f"{where}.arw_dps_rtsec") if "arw_dps_rtsec" in g else \
        q(g["arw"], "x", f"{where}.arw")
    bs = q(g["bias_ss_dps"], "angular_rate", f"{where}.bias_ss_dps") if "bias_ss_dps" in g else \
        opt(g, "bias_sigma", "angular_rate", 0.0, where + ".")
    tau = q(g["bias_tau_s"], "time", f"{where}.bias_tau_s") if "bias_tau_s" in g else \
        opt(g, "bias_tau", "time", math.inf, where + ".")
    return M.GyroModel(arw, bs, tau, opt(g, "rrw", "x", 0.0, where + "."))


def run_estimator(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.estimator/1", EST_KEYS, eosat1_root)
    res = CaseResult("estimator", c.get("title", _t("title.estimator")), {})
    chk = c.get("checks") or {}
    keys(chk, {"max_knowledge_3sigma", "expected_prior_cross_arcsec", "expected_tol_pct", "nees_confidence"}, "checks")
    dt = q(c.get("dt", "1 s"), "time", "dt")
    out = {}
    if "gyro" in c:
        g = _gyro(c["gyro"])
        st = c.get("star_tracker") or {}
        keys(st, {"nea_cross_arcsec", "nea_roll_arcsec", "lf_bias_arcsec", "misalign_arcsec", "nea_cross", "nea_roll", "floor"}, "star_tracker")
        nc = q(st.get("nea_cross_arcsec", st.get("nea_cross")), "angle", "star_tracker.nea_cross_arcsec")
        nr = q(st.get("nea_roll_arcsec", st.get("nea_roll")), "angle", "star_tracker.nea_roll_arcsec")
        if "floor" in st:
            floor = q(st["floor"], "angle", "star_tracker.floor")
        else:
            lf = opt(st, "lf_bias_arcsec", "angle", 0.0, "star_tracker.")
            mis = opt(st, "misalign_arcsec", "angle", 0.0, "star_tracker.")
            floor = math.hypot(lf, mis)
        _status(res, "riccati")
        rows = []
        for case in c.get("cases", [{"name": "single fix", "n_average": 1}]):
            keys(case, {"name", "n_average"}, "cases[]")
            n = int(case.get("n_average", 1))
            sc_, sr_ = M.measurement_sigma(nc, n, floor), M.measurement_sigma(nr, n, floor)
            kw = dict(sigma_b=g.bias_sigma, tau=g.bias_tau) if math.isfinite(g.bias_tau) else dict(sigma_u=g.rrw)
            ssc = M.steady_state_axis(g.arw, sc_, dt, **kw)
            ssr = M.steady_state_axis(g.arw, sr_, dt, **kw)
            qb = g.q_bias
            cont = M.continuous_closed_form(g.arw, sc_, dt, math.sqrt(qb))
            k3 = 3.0 * math.sqrt(2 * ssc.prior_angle ** 2 + ssr.prior_angle ** 2)
            d = {"meas_sigma_cross_arcsec": sc_ / ARCSEC, "meas_sigma_roll_arcsec": sr_ / ARCSEC,
                 "prior_cross_arcsec": ssc.prior_angle / ARCSEC, "post_cross_arcsec": ssc.post_angle / ARCSEC,
                 "prior_roll_arcsec": ssr.prior_angle / ARCSEC, "post_roll_arcsec": ssr.post_angle / ARCSEC,
                 "continuous_cross_arcsec": cont / ARCSEC, "knowledge_3sigma_deg": k3 / DEG,
                 "bias_sigma_deg_h": ssc.post_bias / DEG * 3600, "gain": ssc.gain_angle}
            out[case["name"]] = d
            rows.append([case["name"], f"{d['meas_sigma_cross_arcsec']:.4g}", f"{d['prior_cross_arcsec']:.4g}",
                         f"{d['post_cross_arcsec']:.4g}", f"{d['prior_roll_arcsec']:.4g}",
                         f"{d['knowledge_3sigma_deg']:.4g}", f"{d['bias_sigma_deg_h']:.4g}"])
            _row(res, _t("n.prior_cross", name=case["name"]), d["prior_cross_arcsec"], "arcsec",
                 [g.__dict__, sc_, dt], "DARE; iterated recursion", "riccati")
            _row(res, _t("n.k3", name=case["name"]), d["knowledge_3sigma_deg"], "deg",
                 [g.__dict__, sc_, sr_, dt], "3 sqrt(tr P)", "riccati")
            if "max_knowledge_3sigma" in chk:
                lim = q(chk["max_knowledge_3sigma"], "angle", "checks.max_knowledge_3sigma")
                res.checks.append(Check(_t("k.knowledge", name=case["name"]), k3 <= lim,
                                        f"{k3 / DEG:.4g} vs {lim / DEG:.4g} deg"))
        res.data["steady_state"] = out
        res.tables.append((_t("t.steady"), [_t("h.case"), _t("h.meas_sigma"), _t("h.prior"), _t("h.post"),
                                            _t("h.prior_roll"), _t("h.k3_deg"), _t("h.bias_deg_h")], rows))
        if "expected_prior_cross_arcsec" in chk:
            exp = chk["expected_prior_cross_arcsec"]
            tol = float(chk.get("expected_tol_pct", 0.5)) / 100.0
            for name, v in exp.items():
                got = out[name]["prior_cross_arcsec"]
                res.checks.append(Check(_t("k.expected", name=name), abs(got / v - 1) <= tol,
                                        f"{got:.4g} vs {v} arcsec"))
        if "coast" in c:
            _status(res, "coast")
            co = c["coast"]
            keys(co, {"from_case", "durations"}, "coast")
            base = out[co.get("from_case", next(iter(out)))]
            p0 = base["post_cross_arcsec"] * ARCSEC
            pb = base["bias_sigma_deg_h"] * DEG / 3600
            cr = []
            for dur in co["durations"]:
                tt = q(dur, "time", "coast.durations")
                s = M.coast_sigma(p0, pb, tt, g.arw, math.sqrt(g.q_bias))
                cr.append({"t_s": tt, "sigma_axis_deg": s / DEG, "three_sigma_total_deg": 3 * math.sqrt(3) * s / DEG})
            res.data["coast"] = cr
            res.tables.append((_t("t.coast"), [_t("h.time_s"), _t("h.sigma_axis_deg"), _t("h.k3_deg")],
                               [[f"{x['t_s']:.0f}", f"{x['sigma_axis_deg']:.4g}", f"{x['three_sigma_total_deg']:.4g}"] for x in cr]))
        if "nees" in c:
            _status(res, "mekf_mc")
            ne = c["nees"]
            keys(ne, {"runs", "seed", "duration", "rate", "from_case", "truth_arw_scale"}, "nees")
            runs, seed = int(ne["runs"]), int(ne["seed"])
            dur = q(ne["duration"], "time", "nees.duration")
            rate = [q(x, "angular_rate", "nees.rate") for x in ne.get("rate", ["0 deg/s"] * 3)]
            name = ne.get("from_case", next(iter(out)))
            sm = out[name]["meas_sigma_cross_arcsec"] * ARCSEC
            gt = M.GyroModel(g.arw * float(ne.get("truth_arw_scale", 1.0)), g.bias_sigma, g.bias_tau, g.rrw)
            vals = []
            for s in MCa.child_seeds(seed, runs):
                r = M.nees_run(gt, g, sm, rate, dur, dt, s)
                e = r["angle_error"]
                vals.append(float(e @ np.linalg.solve(r["P"][:3, :3], e)))
            conf = float(chk.get("nees_confidence", 0.95))
            lo, hi = M.chi2_band(3, runs, conf)
            mean = float(np.mean(vals))
            res.data["nees"] = {"runs": runs, "master_seed": seed, "mean": mean, "band": [lo, hi]}
            res.checks.append(Check(_t("k.nees"), lo <= mean <= hi, f"{mean:.3f} in [{lo:.3f}, {hi:.3f}]"))
            _row(res, _t("n.nees"), mean, "", [g.__dict__, sm, runs, seed], f"chi2 band {lo:.2f}-{hi:.2f}", "mekf_mc")
    if "benchmark_rw" in c:
        b = c["benchmark_rw"]
        keys(b, {"sigma_v", "sigma_u", "sigma_meas", "dts"}, "benchmark_rw")
        _status(res, "riccati")
        sv, su, sm = (q(b[k], "x", f"benchmark_rw.{k}") for k in ("sigma_v", "sigma_u", "sigma_meas"))
        tab = []
        for dts in b["dts"]:
            tt = q(dts, "time", "benchmark_rw.dts")
            s = M.steady_state_axis(sv, sm, tt, sigma_u=su, exact_q=True)
            tab.append([f"{tt:g}", f"{s.prior_angle * 1e6:.4g}", f"{s.post_angle * 1e6:.4g}",
                        f"{s.post_bias * 1e6:.5g}"])
        res.data["benchmark_rw"] = tab
        res.tables.append((_t("t.rw"), [_t("h.dt_s"), "prior (urad)", "post (urad)", "bias (urad/s)"], tab))
    return res


# ------------------------------------------------------------------ magnetometer calibration
MAG_KEYS = {"orbit", "field_model", "attitude", "duration", "step", "bias", "scale", "sigma", "seed",
            "estimate_scale", "monte_carlo", "checks"}


def _orbit(o: dict, where="orbit") -> D.CircularOrbit:
    keys(o, {"altitude", "inclination", "raan", "u0", "gmst0", "beta", "sun_phase"}, where)
    return D.CircularOrbit(q(o["altitude"], "length", f"{where}.altitude"),
                           q(o["inclination"], "angle", f"{where}.inclination"),
                           opt(o, "raan", "angle", 0.0, where + "."), opt(o, "u0", "angle", 0.0, where + "."),
                           opt(o, "gmst0", "angle", 0.0, where + "."), opt(o, "beta", "angle", 0.0, where + "."),
                           opt(o, "sun_phase", "angle", 0.0, where + "."))


def _mag_series(orb: D.CircularOrbit, env: D.Environment, att: dict, dur: float, step: float):
    keys(att, {"kind", "rate", "axis"}, "attitude")
    ts = np.arange(0.0, dur, step)
    Bb, Bn = [], []
    for t in ts:
        r, v = orb.state(t)
        B = env.b_eci(t, r)
        if att["kind"] == "nadir":
            Cb = Q.dcm(Q.nadir_attitude(r, v))
        elif att["kind"] == "tumble":
            ax = np.asarray(att.get("axis", [0.6, -0.5, 0.62]), float)
            rate = q(att["rate"], "angular_rate", "attitude.rate")
            Cb = Q.dcm(Q.from_axis_angle(ax, rate * t))
        else:
            raise CaseError("attitude.kind is nadir or tumble")
        Bb.append(Cb @ B)
        Bn.append(float(np.linalg.norm(B)))
    return np.array(Bb), np.array(Bn)


def run_magcal(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.magcal/1", MAG_KEYS, eosat1_root)
    res = CaseResult("magcal", c.get("title", _t("title.magcal")), {})
    _status(res, "magcal")
    chk = c.get("checks") or {}
    keys(chk, {"max_z", "mc_sigma_tol_pct"}, "checks")
    orb = _orbit(c["orbit"])
    env = D.Environment(orb, c.get("field_model", "sim_tilted_dipole"))
    Bb, Bn = _mag_series(orb, env, c["attitude"], q(c["duration"], "time", "duration"), q(c["step"], "time", "step"))
    bias = np.array([q(x, "magnetic_field", "bias") for x in c["bias"]])
    scale = np.asarray(c["scale"], float) if "scale" in c else None
    sig = q(c["sigma"], "magnetic_field", "sigma")
    seed = int(c["seed"])
    est_scale = bool(c.get("estimate_scale", scale is not None))
    meas = MC.simulate(Bb, bias, sig, seed, scale)
    r = MC.calibrate(meas, Bn, sig, scale=est_scale)
    z = (r["bias"] - bias) / r["sigma"][:3]
    d = {"bias_nT": (r["bias"] * 1e9).tolist(), "sigma_nT": (r["sigma"][:3] * 1e9).tolist(),
         "z": z.tolist(), "normalised_rms": r["normalised_rms"], "n": r["n"],
         "body_field_rms_nT": (np.sqrt(np.mean(Bb ** 2, axis=0)) * 1e9).tolist()}
    if est_scale:
        d["scale"] = r["scale"].tolist()
        d["scale_sigma"] = r["sigma"][3:].tolist()
    res.data = d
    res.tables.append((_t("t.magcal"), [_t("h.axis"), _t("h.true_nT"), _t("h.est_nT"), _t("h.sigma_nT"), "z"],
                       [[ax, f"{bias[i] * 1e9:.1f}", f"{r['bias'][i] * 1e9:.1f}", f"{r['sigma'][i] * 1e9:.2f}",
                         f"{z[i]:.2f}"] for i, ax in enumerate("XYZ")]))
    for i, ax in enumerate("XYZ"):
        _row(res, _t("n.magcal", axis=ax), float(r["sigma"][i] * 1e9), "nT", c["_raw"], "Monte Carlo scatter", "magcal")
    mz = float(chk.get("max_z", 3.0))
    res.checks.append(Check(_t("k.magcal_z"), bool(np.all(np.abs(z) <= mz)), f"max |z| {np.abs(z).max():.2f} <= {mz}"))
    if "monte_carlo" in c:
        mc = c["monte_carlo"]
        keys(mc, {"runs", "seed"}, "monte_carlo")
        ests = []
        for s in MCa.child_seeds(int(mc["seed"]), int(mc["runs"])):
            ests.append(MC.calibrate(MC.simulate(Bb, bias, sig, s, scale), Bn, sig, scale=est_scale)["bias"])
        sd = np.std(np.array(ests), axis=0, ddof=1)
        d["mc_sigma_nT"] = (sd * 1e9).tolist()
        tol = float(chk.get("mc_sigma_tol_pct", 25.0)) / 100.0
        ok = bool(np.all(np.abs(sd / r["sigma"][:3] - 1.0) <= tol))
        res.checks.append(Check(_t("k.magcal_cov"), ok, f"MC {np.round(sd * 1e9, 2).tolist()} vs formal "
                                                         f"{np.round(r['sigma'][:3] * 1e9, 2).tolist()} nT"))
    return res


# ------------------------------------------------------------------ control design
CTL_KEYS = {"inertia_kgm2", "modes", "modes_from_eosat1", "delay", "disturbance", "orbit_rate", "altitude",
            "rate_cap", "bdot", "desat", "checks"}


def _inertia(c: dict) -> np.ndarray:
    return arr(c["inertia_kgm2"], "inertia_kgm2", (3, 3))


def _modes(c: dict) -> dict:
    modes = {}
    if c.get("modes_from_eosat1"):
        cfg = c["_cfg"]
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        for name, mv in cfg.raw("subsystems/aocs.yaml:control.modes").items():
            if "omega_n_rad_s" in mv:
                modes[name] = {"omega_n": float(mv["omega_n_rad_s"]), "zeta": float(mv["zeta"]),
                               "source": "subsystems/aocs.yaml:control.modes." + name}
    for name, mv in (c.get("modes") or {}).items():
        keys(mv, {"omega_n_rad_s", "omega_n", "zeta"}, f"modes.{name}")
        wn = q(mv["omega_n_rad_s"], "x", f"modes.{name}.omega_n_rad_s") if "omega_n_rad_s" in mv else \
            q(mv["omega_n"], "angular_rate", f"modes.{name}.omega_n")
        modes[name] = {"omega_n": wn, "zeta": q(mv["zeta"], "dimensionless", "zeta"), "source": "case file"}
    return modes


def run_control(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.control/1", CTL_KEYS, eosat1_root)
    res = CaseResult("control", c.get("title", _t("title.control")), {})
    chk = c.get("checks") or {}
    keys(chk, {"min_phase_margin_deg", "min_delay_margin", "max_detumble_time", "max_dump_time"}, "checks")
    I = _inertia(c)
    orbit_rate = None
    if "orbit_rate" in c:
        orbit_rate = q(c["orbit_rate"], "angular_rate", "orbit_rate")
    elif "altitude" in c:
        orbit_rate = math.sqrt(D.MU / (D.R_E + q(c["altitude"], "length", "altitude")) ** 3)
    modes = _modes(c)
    if modes:
        _status(res, "loop")
        delay = opt(c, "delay", "time", 0.0)
        dist = None
        if "disturbance" in c:
            dv = c["disturbance"]
            dist = [q(x, "torque", "disturbance") for x in dv] if isinstance(dv, list) else q(dv, "torque", "disturbance")
        cap = opt(c, "rate_cap", "angular_rate", None)
        out, rows = {}, []
        for name, mv in modes.items():
            axes = C.loop_design(I, mv["omega_n"], mv["zeta"], delay, dist, orbit_rate, cap)
            out[name] = {"omega_n": mv["omega_n"], "zeta": mv["zeta"], "source": mv["source"],
                         "axes": [a.to_dict() for a in axes],
                         # open-loop frequency response per axis, for Bode plots (additive)
                         "bode": {a.axis: C.open_loop_response(a.kp, a.kd, a.inertia, delay) for a in axes}}
            for a in axes:
                rows.append([name, a.axis, f"{a.kp:.3e}", f"{a.kd:.3e}", f"{a.omega_eff:.4g}", f"{a.zeta_eff:.3f}",
                             f"{100 * a.overshoot:.1f}", f"{a.settling_2pct_s:.0f}", f"{a.crossover_rad_s:.4g}",
                             f"{a.phase_margin_delay_deg:.1f}", f"{a.delay_margin_s:.1f}",
                             "" if a.disturbance_offset_rad is None else f"{a.disturbance_offset_rad / DEG:.4f}",
                             "" if a.ramp_lag_rad is None else f"{a.ramp_lag_rad / DEG:.3f}"])
            y = axes[1]
            _row(res, _t("n.kp", mode=name), y.kp, "N m/rad", [I.tolist(), mv], "2 I wn^2", "loop")
            _row(res, _t("n.pm", mode=name), y.phase_margin_delay_deg, "deg", [I.tolist(), mv, delay],
                 "atan(Kd wc / Kp) - wc Td", "loop")
            if "min_phase_margin_deg" in chk:
                lim = float(chk["min_phase_margin_deg"])
                worst = min(a.phase_margin_delay_deg for a in axes)
                res.checks.append(Check(_t("k.pm", mode=name), worst >= lim, f"{worst:.1f} >= {lim} deg"))
            if "min_delay_margin" in chk:
                lim = q(chk["min_delay_margin"], "time", "checks.min_delay_margin")
                worst = min(a.delay_margin_s for a in axes)
                res.checks.append(Check(_t("k.dm", mode=name), worst >= lim, f"{worst:.1f} >= {lim:.1f} s"))
        res.data["loops"] = out
        res.tables.append((_t("t.loops"), [_t("h.mode"), _t("h.axis"), "Kp (N m/rad)", "Kd (N m s/rad)",
                                           _t("h.weff"), _t("h.zeff"), _t("h.overshoot"), _t("h.settle"),
                                           _t("h.wc"), _t("h.pm"), _t("h.dm"), _t("h.offset"), _t("h.lag")], rows))
    if "bdot" in c:
        _status(res, "bdot")
        bd = c["bdot"]
        keys(bd, {"gain_am2_per_tps", "max_dipole_am2", "field", "omega0", "omega_exit", "eta", "simulate",
                  "b_rms", "field_rate"}, "bdot")
        k = q(bd["gain_am2_per_tps"], "x", "bdot.gain_am2_per_tps")
        mmax = q(bd["max_dipole_am2"], "x", "bdot.max_dipole_am2")
        Bf = q(bd["field"], "magnetic_field", "bdot.field")
        w0, we = q(bd["omega0"], "angular_rate", "bdot.omega0"), q(bd["omega_exit"], "angular_rate", "bdot.omega_exit")
        cf = C.bdot_closed_form(I, k, mmax, Bf, w0, we, float(bd.get("eta", 2 / 3)))
        d = {"closed_form": cf, "omega_sat_deg_s": cf["omega_sat_rad_s"] / DEG}
        _row(res, _t("n.bdot_cf"), cf["t_total_s"], "s", bd, "saturated + linear phase", "bdot")
        if "b_rms" in bd:
            wb = q(bd["field_rate"], "angular_rate", "bdot.field_rate") if "field_rate" in bd else 2 * (orbit_rate or 0)
            br = q(bd["b_rms"], "magnetic_field", "bdot.b_rms")
            ev = np.linalg.eigvalsh(I)
            d["gain_optimum_imax"] = C.bdot_gain_optimum(float(ev.max()), br, wb)
            d["gain_optimum_imin"] = C.bdot_gain_optimum(float(ev.min()), br, wb)
        if "simulate" in bd:
            sm = bd["simulate"]
            keys(sm, {"orbit", "h", "duration", "exit_hold", "field_model", "sensor_pipeline", "seed",
                      "omega0_axes", "mag_sigma"}, "bdot.simulate")
            orb = _orbit(sm["orbit"], "bdot.simulate.orbit")
            env = D.Environment(orb, sm.get("field_model", "sim_tilted_dipole"))
            h = q(sm.get("h", "0.5 s"), "time", "bdot.simulate.h")
            axes = np.asarray(sm.get("omega0_axes", [1, 1, 1]), float)
            om0 = w0 * axes / np.linalg.norm(axes)
            if sm.get("sensor_pipeline"):
                sens = D.Sensors(mag_sigma=q(sm.get("mag_sigma", "50 nT"), "magnetic_field", "mag_sigma"),
                                 mag_period=1.0, bdot_filter=0.3)
                cdt = 1.0
            else:
                sens, cdt = D.Sensors(mag_period=h), h
            ms = D.ModeSettings(mode="detumble", bdot_gain=k, exit_rate=we,
                                exit_hold=q(sm.get("exit_hold", "30 s"), "time", "exit_hold"))
            r = D.simulate(D.Spacecraft(I, rod_max_dipole=mmax), env, ms, sens, q0=[0, 0, 0, 1.0], omega0=om0,
                           duration=q(sm["duration"], "time", "bdot.simulate.duration"), h=h, ctrl_dt=cdt,
                           seed=int(sm.get("seed", 0)), record_every=10)
            d["simulated_exit_s"] = r.exit_time
            d["simulated_mean_dipole_am2"] = float(np.linalg.norm(r.dipole, axis=1).mean())
            d["orbit_period_s"] = orb.period
            res.series["bdot"] = (r.t, np.degrees(np.linalg.norm(r.omega, axis=1)))
            _row(res, _t("n.bdot_sim"), r.exit_time if r.exit_time else float("nan"), "s", [bd, sm],
                 _t("c.bdot_sim"), "bdot")
            if "max_detumble_time" in chk:
                lim = q(chk["max_detumble_time"], "time", "checks.max_detumble_time")
                ok = r.exit_time is not None and r.exit_time <= lim
                res.checks.append(Check(_t("k.detumble"), ok, f"{r.exit_time} vs {lim:.0f} s"))
        res.data["bdot"] = d
        res.tables.append((_t("t.bdot"), [_t("h.quantity"), _t("h.value")],
                           [[_t("r.wsat"), f"{d['omega_sat_deg_s']:.3f} deg/s"],
                            [_t("r.tsat"), f"{cf['t_sat_s']:.0f} s"], [_t("r.tau"), f"{cf['tau_s']:.0f} s"],
                            [_t("r.tlin"), f"{cf['t_lin_s']:.0f} s"], [_t("r.tcf"), f"{cf['t_total_s']:.0f} s"],
                            [_t("r.tsim"), f"{d.get('simulated_exit_s')} s"]]))
    if "desat" in c:
        _status(res, "desat")
        de = c["desat"]
        keys(de, {"gain_per_s", "h0", "h1", "field_rate", "simulate"}, "desat")
        k = q(de["gain_per_s"], "x", "desat.gain_per_s")
        h0, h1 = q(de["h0"], "angular_momentum", "desat.h0"), q(de["h1"], "angular_momentum", "desat.h1")
        pl = C.desat_planar(k, h0, h1)
        wf = q(de["field_rate"], "angular_rate", "desat.field_rate") if "field_rate" in de else 2 * (orbit_rate or 0)
        d = {"planar": pl, "gain_optimum_per_s": C.desat_gain_optimum(wf / 2), "gain_over_2n": k / wf}
        if de.get("simulate"):
            ser = C.desat_planar_simulate(k, h0, wf, 6 * pl["time_s"])
            d["simulated_time_s"] = C.time_to(ser, h1)
        res.data["desat"] = d
        _row(res, _t("n.dump"), pl["time_s"], "s", de, "ln(h0/h1) / (k/2)", "desat")
        if "max_dump_time" in chk:
            lim = q(chk["max_dump_time"], "time", "checks.max_dump_time")
            res.checks.append(Check(_t("k.dump"), pl["time_s"] <= lim, f"{pl['time_s']:.0f} vs {lim:.0f} s"))
    return res


# ------------------------------------------------------------------ closed loop
CL_KEYS = {"spacecraft", "orbit", "environment", "sensors", "mode", "run", "monte_carlo", "verification",
           "checks"}


def _spacecraft(s: dict) -> D.Spacecraft:
    keys(s, {"inertia_kgm2", "wheels", "max_dipole_am2"}, "spacecraft")
    I = arr(s["inertia_kgm2"], "inertia_kgm2", (3, 3))
    w = s.get("wheels")
    if not w:
        return D.Spacecraft(I, rod_max_dipole=q(s.get("max_dipole_am2", 1.6), "x", "max_dipole_am2"))
    keys(w, {"elevation", "rotor_inertia_kgm2", "bias_rpm", "bias_signs", "max_torque_nm", "capacity_nms"}, "wheels")
    Iw = q(w["rotor_inertia_kgm2"], "x", "wheels.rotor_inertia_kgm2")
    bias = q(w.get("bias_rpm", 0.0), "x", "wheels.bias_rpm") * Iw
    signs = np.asarray(w.get("bias_signs", [1, -1, 1, -1]), float)
    return D.Spacecraft(I, wheel_axes=D.eosat1_pyramid(q(w["elevation"], "angle", "wheels.elevation") / DEG),
                        wheel_inertia=Iw, wheel_max_torque=q(w["max_torque_nm"], "x", "wheels.max_torque_nm"),
                        wheel_max_momentum=q(w.get("capacity_nms", 0.03), "x", "wheels.capacity_nms"),
                        wheel_bias=bias * signs,
                        rod_max_dipole=q(s.get("max_dipole_am2", 1.6), "x", "max_dipole_am2"))


def _environment(e: dict, orb: D.CircularOrbit) -> D.Environment:
    keys(e, {"disturbances", "field_model", "rho_kgm3", "cd", "drag_area_m2", "cp_cg_offset_m", "srp_area_m2",
             "cr", "srp_offset_m", "residual_dipole_am2"}, "environment")
    model = e.get("disturbances")
    return D.Environment(orb, e.get("field_model", "sim_tilted_dipole"),
                         disturbances=None if model in (None, "none") else model,
                         rho=q(e.get("rho_kgm3", 0.0), "x", "rho_kgm3"), cd=q(e.get("cd", 2.2), "dimensionless", "cd"),
                         drag_area=q(e.get("drag_area_m2", 0.0), "x", "drag_area_m2"),
                         cp_offset=q(e.get("cp_cg_offset_m", 0.0), "x", "cp_cg_offset_m"),
                         srp_area=q(e.get("srp_area_m2", 0.0), "x", "srp_area_m2"),
                         cr=q(e.get("cr", 1.0), "dimensionless", "cr"),
                         srp_offset=q(e.get("srp_offset_m", 0.05), "x", "srp_offset_m"),
                         residual_dipole=tuple(arr(e.get("residual_dipole_am2", [0, 0, 0]), "residual_dipole_am2", (3,))))


def _sensors(s: dict) -> D.Sensors:
    keys(s, {"arw_dps_rtsec", "bias_ss_dps", "bias_tau_s", "boresights", "nea_cross_arcsec", "nea_roll_arcsec",
             "misalign_arcsec", "mag_sigma"}, "sensors")
    mis = opt(s, "misalign_arcsec", "angle", 0.0, "sensors.")
    return D.Sensors(gyro_arw=opt(s, "arw_dps_rtsec", "x", 0.0, "sensors."),
                     gyro_bias_sigma=opt(s, "bias_ss_dps", "angular_rate", 0.0, "sensors."),
                     gyro_bias_tau=opt(s, "bias_tau_s", "time", 1800.0, "sensors."),
                     st_boresights=tuple(tuple(b) for b in s.get("boresights", [[0, 0, 1]])),
                     st_nea_cross=opt(s, "nea_cross_arcsec", "angle", 0.0, "sensors."),
                     st_nea_roll=opt(s, "nea_roll_arcsec", "angle", 0.0, "sensors."),
                     st_bias=(mis, -0.7 * mis, 0.4 * mis) if mis else (0.0, 0.0, 0.0),
                     mag_sigma=opt(s, "mag_sigma", "magnetic_field", 0.0, "sensors."))


def run_closed_loop(path, eosat1_root=None, lang: str | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.closed_loop/1", CL_KEYS, eosat1_root)
    res = CaseResult("closed_loop", c.get("title", _t("title.closed_loop")), {})
    _status(res, "closed_loop")
    chk = c.get("checks") or {}
    keys(chk, {"max_control_sigma", "max_knowledge_sigma"}, "checks")
    md = c["mode"]
    keys(md, {"name", "omega_n_rad_s", "zeta", "estimator", "integral", "reference", "rate_cap"}, "mode")
    ms = D.ModeSettings(mode="point", omega_n=q(md["omega_n_rad_s"], "x", "mode.omega_n_rad_s"),
                        zeta=q(md["zeta"], "dimensionless", "mode.zeta"), estimator=md.get("estimator", "truth"),
                        integral=bool(md.get("integral", False)), reference=md.get("reference", "nadir"),
                        rate_cap=opt(md, "rate_cap", "angular_rate", 0.5 * DEG, "mode."))
    run = c.get("run") or {}
    keys(run, {"duration", "h", "ctrl_dt", "settle"}, "run")
    dur = q(run.get("duration", "900 s"), "time", "run.duration")
    h = q(run.get("h", "0.5 s"), "time", "run.h")
    cdt = q(run.get("ctrl_dt", "1 s"), "time", "run.ctrl_dt")
    settle = q(run.get("settle", "200 s"), "time", "run.settle")
    sens = _sensors(c.get("sensors") or {})
    mc = c.get("monte_carlo") or {"runs": 1, "seed": 0}
    keys(mc, {"runs", "seed", "inertia_pct", "phase", "attitude_error", "rate_error"}, "monte_carlo")
    o = c["orbit"]
    base_sc = _spacecraft(c["spacecraft"])
    disp_I = float(mc.get("inertia_pct", 0.0)) / 100.0
    att0 = opt(mc, "attitude_error", "angle", 0.0, "monte_carlo.")
    rate0 = opt(mc, "rate_error", "angular_rate", 0.0, "monte_carlo.")

    def one(seed: int, rng: np.random.Generator) -> dict:
        orb = _orbit(o)
        if mc.get("phase"):
            orb = D.CircularOrbit(orb.altitude, orb.inclination, orb.raan, rng.uniform(0, 2 * math.pi),
                                  rng.uniform(0, 2 * math.pi), orb.beta, orb.sun_phase)
        env = _environment(c.get("environment") or {}, orb)
        I = base_sc.inertia * (1.0 + disp_I * rng.uniform(-1, 1, (3, 3)) * np.eye(3)) if disp_I else base_sc.inertia
        sc = D.Spacecraft(I, base_sc.wheel_axes, base_sc.wheel_inertia, base_sc.wheel_max_torque,
                          base_sc.wheel_max_momentum, base_sc.wheel_bias, base_sc.rod_max_dipole)
        qref, wref = D.reference(0.0, env, ms)
        q0 = Q.qmul(Q.from_rotvec(rng.normal(0, att0, 3)), qref) if att0 else qref
        w0 = wref + (rng.normal(0, rate0, 3) if rate0 else 0.0)
        r = D.simulate(sc, env, ms, sens, q0=q0, omega0=w0, duration=dur, h=h, ctrl_dt=cdt, seed=seed)
        sel = r.t >= settle
        return {"control": r.control_error[sel], "knowledge": r.knowledge_error[sel],
                "pointing": r.pointing_error[sel], "h_end": float(np.linalg.norm(r.h_wheels[-1]))}

    camp = MCa.campaign(one, int(mc["runs"]), int(mc["seed"]))
    runs = camp["runs"]
    ctrl = np.vstack([r_["control"] for r_ in runs])
    know = np.vstack([r_["knowledge"] for r_ in runs])
    poin = np.vstack([r_["pointing"] for r_ in runs])
    means = np.array([r_["control"].mean(axis=0) for r_ in runs])
    c_sig = ctrl.std(axis=0)
    k_sig = know.std(axis=0)
    p_tot = np.linalg.norm(poin[:, :2], axis=1)       # cross-boresight (X, Y) line-of-sight error
    d = {"runs": camp["n"], "master_seed": camp["master_seed"], "seeds": camp["seeds"],
         "control_sigma_arcsec": (c_sig / ARCSEC).tolist(),
         "control_mean_max_arcsec": (np.abs(means).max(axis=0) / ARCSEC).tolist(),
         "knowledge_sigma_arcsec": (k_sig / ARCSEC).tolist(),
         "pointing_sigma_arcsec": (poin.std(axis=0) / ARCSEC).tolist(),
         "pointing_mean_arcsec": (poin.mean(axis=0) / ARCSEC).tolist(),
         "los_error": MCa.summary(p_tot / ARCSEC), "wheel_momentum_end_Nms": [r_["h_end"] for r_ in runs]}
    res.data = d
    res.tables.append((_t("t.closed_loop"), [_t("h.axis"), _t("h.ctrl_sigma"), _t("h.ctrl_mean"), _t("h.know_sigma"),
                                             _t("h.point_sigma")],
                       [[ax, f"{c_sig[i] / ARCSEC:.3f}", f"{d['control_mean_max_arcsec'][i]:.3f}",
                         f"{k_sig[i] / ARCSEC:.3f}", f"{d['pointing_sigma_arcsec'][i]:.3f}"] for i, ax in enumerate("XYZ")]))
    for i, ax in enumerate("XYZ"):
        _row(res, _t("n.ctrl_sigma", axis=ax, mode=md.get("name", "")), float(c_sig[i] / ARCSEC), "arcsec",
             c["_raw"], _t("c.mc", n=camp["n"], seed=camp["master_seed"]), "closed_loop")
    if "max_control_sigma" in chk:
        lim = q(chk["max_control_sigma"], "angle", "checks.max_control_sigma")
        res.checks.append(Check(_t("k.ctrl_sigma"), float(c_sig[:2].max()) <= lim,
                                f"{c_sig[:2].max() / ARCSEC:.2f} vs {lim / ARCSEC:.2f} arcsec"))
    if "max_knowledge_sigma" in chk:
        lim = q(chk["max_knowledge_sigma"], "angle", "checks.max_knowledge_sigma")
        res.checks.append(Check(_t("k.know_sigma"), float(k_sig[:2].max()) <= lim,
                                f"{k_sig[:2].max() / ARCSEC:.2f} vs {lim / ARCSEC:.2f} arcsec"))
    if "verification" in c:
        from . import verify as V
        ve = c["verification"]
        keys(ve, {"pointing_case", "budget", "replace", "requirement_ape", "percentile"}, "verification")
        pc = Path(ve["pointing_case"])
        if not pc.is_absolute():
            pc = (Path(path).parent / pc).resolve()
        doc = V.budget_with_mc(pc, float(c_sig[:2].max()), float(np.abs(means[:, :2]).max()),
                               ve.get("replace", "Control error"), ve.get("budget"))
        ad = V.evaluate(doc, eosat1_root, lang)
        d["verification"] = {"adcsbud": ad.data, "adcsbud_checks": [{"name": x.name, "passed": x.passed,
                                                                      "detail": x.detail} for x in ad.checks]}
        for x in ad.checks:
            res.checks.append(Check(_t("k.budget", name=x.name), x.passed, x.detail))
        if "requirement_ape" in ve:
            req = q(ve["requirement_ape"], "angle", "verification.requirement_ape")
            emp = V.empirical_check(p_tot, req, float(ve.get("percentile", 99.73)))
            d["verification"]["empirical"] = emp
            res.checks.append(Check(_t("k.empirical"), emp["passed"],
                                    f"P{emp['percentile']:g} {emp['value_rad'] / DEG:.4f} vs {req / DEG:.4f} deg"))
    return res


# ------------------------------------------------------------------ orbit determination
OD_KEYS = {"orbit", "truth", "measurements", "batch", "ekf", "seed", "initial_error", "monte_carlo", "manoeuvre",
           "checks"}


def _od_orbit(o: dict, cfg) -> tuple[np.ndarray, str, float]:
    """Initial state (inertial), its description and the Earth rotation angle at the epoch."""
    keys(o, {"tle", "circular", "gmst0"}, "orbit")
    if o.get("tle") == "eosat1":
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        from c2o_core import orbit as corb
        from c2o_adcsbud.env import gmst
        ob = cfg.orbit
        r, v = corb.propagate_sgp4(ob.tle1, ob.tle2, [ob.epoch])
        return (np.concatenate([r[0], v[0]]), f"SGP4 of orbit.yaml TLE at epoch {ob.epoch.isoformat()}",
                gmst(corb.julian_date(ob.epoch)))
    ci = o["circular"]
    keys(ci, {"altitude", "inclination", "raan", "u0"}, "orbit.circular")
    return (OD.circular_state(q(ci["altitude"], "length", "altitude"), q(ci["inclination"], "angle", "inclination"),
                              opt(ci, "raan", "angle", 0.0), opt(ci, "u0", "angle", 0.0)), "circular state",
            opt(o, "gmst0", "angle", 0.0))


def _stations(spec, cfg) -> list:
    if spec == "eosat1":
        if cfg is None:
            from c2o_core import eosat1
            cfg = eosat1.load()
        return [OD.Station(s.name, s.lat_rad, s.lon_rad, s.alt_m, s.min_elevation_rad) for s in cfg.orbit.stations]
    out = []
    for s in spec:
        keys(s, {"name", "lat", "lon", "alt", "min_elevation"}, "stations[]")
        out.append(OD.Station(s["name"], q(s["lat"], "angle", "lat"), q(s["lon"], "angle", "lon"),
                              q(s.get("alt", "0 m"), "length", "alt"), q(s.get("min_elevation", "5 deg"), "angle", "el")))
    return out


def run_od(path, eosat1_root=None, lang: str | None = None, out_dir: str | Path | None = None) -> CaseResult:
    _LANG[0] = lang
    c, _ = load(path, "c2o.gnc_lab.orbit_determination/1", OD_KEYS, eosat1_root)
    res = CaseResult("orbit_determination", c.get("title", _t("title.od")), {})
    chk = c.get("checks") or {}
    keys(chk, {"max_position_error", "nees_confidence", "max_nrms"}, "checks")
    x0, src, g0 = _od_orbit(c["orbit"], c["_cfg"])
    tr = c.get("truth") or {}
    keys(tr, {"zonals"}, "truth")
    zt = int(tr.get("zonals", 4))
    me = c["measurements"]
    keys(me, {"kind", "sigma", "step", "duration", "stations"}, "measurements")
    kind = me["kind"]
    sig = q(me["sigma"], "length", "measurements.sigma")
    step, dur = q(me["step"], "time", "measurements.step"), q(me["duration"], "time", "measurements.duration")
    times = np.arange(0.0, dur + 1e-9, step)
    truth_states = OD.propagate(x0, times, zt)
    truth = dict(zip(times.tolist(), truth_states))
    stations = _stations(me.get("stations", []), c["_cfg"]) if kind == "range" else ()
    seed = int(c.get("seed", 0))
    meas = OD.simulate_measurements(lambda t: truth[t], times.tolist(), kind, sig, seed, stations, g0)
    ie = c.get("initial_error") or {}
    keys(ie, {"position", "velocity"}, "initial_error")
    rng = np.random.default_rng(seed + 1)
    dx = np.concatenate([rng.normal(0, q(ie.get("position", "100 m"), "length", "pos"), 3),
                         rng.normal(0, q(ie.get("velocity", "0.1 m/s"), "velocity", "vel"), 3)])
    guess = x0 + dx
    d = {"orbit_source": src, "n_measurements": len(meas), "kind": kind, "truth_zonals": zt, "seed": seed}
    bt = c.get("batch")
    best = None
    if bt is not None:
        _status(res, "batch_ls")
        keys(bt or {}, {"zonals"}, "batch")
        zb = int((bt or {}).get("zonals", zt))
        b = OD.batch(meas, guess, zb, gmst0=g0)
        err = b.x0 - x0
        Rm = OD.ric_matrix(x0[:3], x0[3:])
        e_ric = Rm @ err[:3]
        d["batch"] = {"iterations": b.iterations, "residual_rms_m": b.residual_rms, "normalised_rms": b.normalised_rms,
                      "formal_sigma_ric_m": b.sigma_ric().tolist(), "error_ric_m": e_ric.tolist(),
                      "error_3d_m": float(np.linalg.norm(err[:3])), "nees": OD.nees(err, b.P0), "zonals": zb}
        best = (b.x0, b.P0)
        res.tables.append((_t("t.batch"), [_t("h.quantity"), "R", "I", "C"],
                           [[_t("r.formal"), *[f"{x:.3f}" for x in b.sigma_ric()]],
                            [_t("r.actual"), *[f"{x:.3f}" for x in e_ric]]]))
        _row(res, _t("n.batch_3d"), float(math.sqrt(np.trace(b.P0[:3, :3]))), "m", c["_raw"], "formal (H^T W H)^-1",
             "batch_ls")
        if "max_nrms" in chk:
            res.checks.append(Check(_t("k.nrms"), b.normalised_rms <= float(chk["max_nrms"]),
                                    f"{b.normalised_rms:.3f} <= {chk['max_nrms']}"))
        if "max_position_error" in chk:
            lim = q(chk["max_position_error"], "length", "checks.max_position_error")
            res.checks.append(Check(_t("k.pos"), float(np.linalg.norm(err[:3])) <= lim,
                                    f"{np.linalg.norm(err[:3]):.2f} vs {lim:.1f} m"))
    if "ekf" in c:
        _status(res, "ekf")
        ek = c["ekf"]
        keys(ek, {"sigma_a", "zonals", "p0_position", "p0_velocity"}, "ekf")
        ze = int(ek.get("zonals", zt))
        sa = q(ek["sigma_a"], "acceleration", "ekf.sigma_a") if isinstance(ek["sigma_a"], str) else float(ek["sigma_a"])
        P0 = np.diag([q(ek.get("p0_position", "200 m"), "length", "p0") ** 2] * 3 +
                     [q(ek.get("p0_velocity", "0.2 m/s"), "velocity", "p0v") ** 2] * 3)
        e = OD.ekf(meas, guess, P0, sa, ze, g0)
        err = e.states[-1] - truth[float(e.times[-1])]
        d["ekf"] = {"mean_nis": float(np.mean(e.nis)), "nis_dof": float(np.mean(e.nis_dof)),
                    "final_error_3d_m": float(np.linalg.norm(err[:3])),
                    "final_sigma_3d_m": float(math.sqrt(np.trace(e.covariances[-1][:3, :3]))),
                    "final_nees": OD.nees(err, e.covariances[-1]), "sigma_a": sa}
        _row(res, _t("n.ekf_nis"), d["ekf"]["mean_nis"], "", c["_raw"], _t("c.nis"), "ekf")
    if "monte_carlo" in c and bt is not None:
        mc = c["monte_carlo"]
        keys(mc, {"runs", "seed"}, "monte_carlo")
        vals = []
        P_ref = OD.covariance_analysis(meas, x0, int((bt or {}).get("zonals", zt)), g0)
        for s in MCa.child_seeds(int(mc["seed"]), int(mc["runs"])):
            m2 = OD.simulate_measurements(lambda t: truth[t], times.tolist(), kind, sig, s, stations, g0)
            b2 = OD.batch(m2, guess, int((bt or {}).get("zonals", zt)), gmst0=g0)
            vals.append(OD.nees(b2.x0 - x0, P_ref))
        lo, hi = M.chi2_band(6, len(vals), float(chk.get("nees_confidence", 0.95)))
        mean = float(np.mean(vals))
        d["batch_nees_mc"] = {"runs": len(vals), "mean": mean, "band": [lo, hi], "master_seed": int(mc["seed"])}
        res.checks.append(Check(_t("k.od_nees"), lo <= mean <= hi, f"{mean:.2f} in [{lo:.2f}, {hi:.2f}]"))
    if "manoeuvre" in c and best is not None:
        from . import manoeuvre as MN
        _status(res, "manoeuvre")
        mn = c["manoeuvre"]
        keys(mn, {"target_mean_a", "target_altitude", "first_burn", "name", "max_burn"}, "manoeuvre")
        tgt = q(mn["target_mean_a"], "length", "target_mean_a") if "target_mean_a" in mn else \
            OD.R_E + q(mn["target_altitude"], "length", "target_altitude")
        plan = MN.plan_sma_correction(best[0], best[1], tgt, 2, opt(mn, "first_burn", "time", 0.0),
                                      mn.get("name", "SMA correction"),
                                      opt(mn, "max_burn", "velocity", None))
        d["manoeuvre"] = {k: v for k, v in plan.items() if k != "burns"}
        d["manoeuvre"]["burns"] = plan["burns"]
        _row(res, _t("n.dv"), plan["delta_v_total_m_s"], "m/s", [tgt, best[0].tolist()], "v da / 2a; Hohmann check",
             "manoeuvre")
        if out_dir:
            out = Path(out_dir)
            out.mkdir(parents=True, exist_ok=True)
            p = out / "manoeuvre_handoff.yaml"
            p.write_text(yaml.safe_dump(MN.handoff_document(plan, od_source=src, tool_version=__version__),
                                        sort_keys=False), encoding="utf-8")
            res.files["handoff"] = p
            p2 = out / "dvbud_blowdown.yaml"
            p2.write_text(yaml.safe_dump(MN.dvbud_case(plan), sort_keys=False), encoding="utf-8")
            res.files["dvbud_case"] = p2
    res.data = d
    return res


# ------------------------------------------------------------------ export
EXP_KEYS = {"modes", "transitions", "bdot_gain_am2_per_tps", "desaturation", "sensors", "deadband_deg",
            "coarse_sun_mag", "base", "sil"}


def run_export(path, eosat1_root=None, lang: str | None = None, out_dir: str | Path | None = None) -> CaseResult:
    _LANG[0] = lang
    from . import export as X
    from c2o_core import eosat1 as ce
    c, base_dir = load(path, "c2o.gnc_lab.export/1", EXP_KEYS, eosat1_root)
    res = CaseResult("export", c.get("title", _t("title.export")), {})
    raw = c["_raw"]
    root = Path(eosat1_root) if eosat1_root else ce.default_root()
    base = Path(raw["base"]) if "base" in raw else root / "subsystems" / "aocs.yaml"
    de = raw.get("desaturation") or {}
    keys(de, {"gain_per_s", "deadband_nms"}, "desaturation")
    ov = X.overlay_from_design(raw.get("modes"), raw.get("transitions"), raw.get("bdot_gain_am2_per_tps"),
                               de.get("gain_per_s"), de.get("deadband_nms"), raw.get("sensors"),
                               raw.get("deadband_deg"), raw.get("coarse_sun_mag"))
    base_doc = yaml.safe_load(base.read_text(encoding="utf-8"))
    errs = X.check_overlay(ov, base_doc)
    res.data["overlay"] = ov
    res.data["errors"] = errs
    res.checks.append(Check(_t("k.schema"), not errs, "; ".join(errs) or _t("ok.schema")))
    if errs:
        return res
    # gains the simulator will compute from the exported values (for the record)
    I = np.asarray(base_doc["mass_properties"]["inertia_kgm2"], float)
    gains = {}
    for name, mv in (ov.get("control", {}).get("modes") or {}).items():
        if "omega_n_rad_s" in mv and "zeta" in mv:
            kp, kd = C.pd_gains(I, mv["omega_n_rad_s"], mv["zeta"])
            gains[name] = {"kp": kp.tolist(), "kd": kd.tolist()}
    res.data["gains_in_simulator"] = gains
    if out_dir:
        paths = X.write(out_dir, ov, base, __version__, config_root=root if raw.get("sil") else None)
        res.files.update(paths)
    if raw.get("sil"):
        from . import sil as S
        _status(res, "sil")
        sv = raw["sil"]
        keys(sv, {"detumble"}, "sil")
        dt_ = sv["detumble"]
        keys(dt_, {"omega0_dps", "phase0_deg", "gmst0_deg", "seed", "tolerance_pct", "duration_s"}, "sil.detumble")
        from c2o_core.eosat1 import find_repo_root
        repo = find_repo_root(root)
        merged = X.merge(base_doc, ov)
        k = float(merged["magnetorquers"]["bdot_gain_am2_per_tps"])
        mmax = float(merged["magnetorquers"]["max_dipole_am2"])
        w0 = float(dt_.get("omega0_dps", 14.0)) * DEG
        om0 = [w0 / math.sqrt(3)] * 3
        dur = float(dt_.get("duration_s", 4 * 5669.0))
        pred = S.predict_detumble(I, k, mmax, om0, dur, phase0_deg=float(dt_.get("phase0_deg", 0.0)),
                                  gmst0_deg=float(dt_.get("gmst0_deg", 0.0)), seed=int(dt_.get("seed", 1)))
        sil_d = {"gnc_lab_exit_s": pred["t_exit_s"], "gnc_lab_mean_dipole_am2": pred["mean_dipole_am2"]}
        if S.simulator_available(repo) and "merged" in res.files:
            sim = S.run_simulator_detumble(repo, res.files["merged"], om0, dur,
                                           phase0_deg=float(dt_.get("phase0_deg", 0.0)),
                                           gmst0_deg=float(dt_.get("gmst0_deg", 0.0)), seed=int(dt_.get("seed", 1)))
            sil_d.update(simulator_loaded=sim["loaded"], simulator_exit_s=sim.get("t_exit_s"),
                         schema_error=sim.get("schema_error"))
            res.checks.append(Check(_t("k.sim_loads"), bool(sim["loaded"]), sim.get("schema_error") or _t("ok.loaded")))
            if sim.get("t_exit_s") and pred["t_exit_s"]:
                ratio = pred["t_exit_s"] / sim["t_exit_s"]
                tol = float(dt_.get("tolerance_pct", 30.0)) / 100.0
                sil_d["ratio"] = ratio
                res.checks.append(Check(_t("k.sil_detumble"), abs(ratio - 1) <= tol,
                                        f"gnc_lab {pred['t_exit_s']:.0f} s / simulator {sim['t_exit_s']:.0f} s = {ratio:.3f}"))
        else:
            sil_d["simulator"] = _t("sil.not_run")
        res.data["sil"] = sil_d
    return res


RUNNERS = {"c2o.gnc_lab.attitude/1": run_attitude, "c2o.gnc_lab.estimator/1": run_estimator,
           "c2o.gnc_lab.magcal/1": run_magcal, "c2o.gnc_lab.control/1": run_control,
           "c2o.gnc_lab.closed_loop/1": run_closed_loop, "c2o.gnc_lab.orbit_determination/1": run_od,
           "c2o.gnc_lab.export/1": run_export}
WRITES_FILES = {run_od, run_export}


def run_case(path, eosat1_root=None, lang: str | None = None, out_dir=None) -> CaseResult:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    fn = RUNNERS.get(doc.get("schema") if isinstance(doc, dict) else None)
    if fn is None:
        raise CaseError(f"{path}: unknown schema {doc.get('schema') if isinstance(doc, dict) else None!r}; "
                        f"one of {sorted(RUNNERS)}")
    if fn in WRITES_FILES:
        return fn(path, eosat1_root, lang, out_dir)
    return fn(path, eosat1_root, lang)
