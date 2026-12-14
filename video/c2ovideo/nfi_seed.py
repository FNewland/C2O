"""Setup helper for the Northern Fire and Ice walkthrough videos (V-SCDF-08 … V-SCDF-24).

Storyboards call it before the capture starts::

    - python: {call: "video/c2ovideo/nfi_seed.py:seed", app: spacecdf, save: study,
               kwargs: {stage: S4, after: "licensing ledger"}}

It runs ``design/tests/fixtures/nfi/recording.py`` with the SpaceCDF server's own Python (the seed
imports the server's packages): the recording seed, the scenes filmed in the earlier videos, and
the team of script §0.3 (9 seats + Propulsion + Cost & risk, all held by the browser whose
``scdf.client_id`` is ``client``). Returns the study id. Kept out of ``helpers.py`` so that adding
it does not change the fingerprint of every other video.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

CLIENT = "nfirec"


def seed(client, stage: str = "S4", after: str = "", team: bool = True, claim: bool = True,
         name: str = "NFI Team", inputs: str = "") -> str:
    """``inputs``: analyses (space-separated, e.g. ``"design_loop"``) whose required inputs the
    owning seats define before the take, so that the video can run them (see define_inputs)."""
    if str(REPO / "video") not in sys.path:      # loaded by file path from a storyboard
        sys.path.insert(0, str(REPO / "video"))
    from c2ovideo import stack

    design = REPO / "design"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(
        [str(design / "packages" / p / "src") for p in stack.DESIGN_PACKAGES] + [str(design)]))
    cmd = [stack.design_python(), "-m", "tests.fixtures.nfi.recording", "--url", client.base,
           "--stage", stage, "--after", after or "", "--client", CLIENT if team else "", "--name", name]
    if not claim:
        cmd.append("--no-claim")
    r = subprocess.run(cmd, cwd=str(design), env=env, capture_output=True, text=True, timeout=1800)
    if r.returncode != 0:
        raise RuntimeError(f"nfi seed failed ({r.returncode}): {r.stderr[-1500:]}")
    study = json.loads(r.stdout.strip().splitlines()[-1])["study"]
    if inputs:
        define_inputs(client, study, inputs)
    return study


def after(client, study: str, steps: str) -> str:
    """Mid-video: apply ``recording.py`` steps to the filmed study (what the other seats do off
    camera, e.g. ``ledger-agree`` once one seat has agreed its line on camera)."""
    if str(REPO / "video") not in sys.path:
        sys.path.insert(0, str(REPO / "video"))
    from c2ovideo import stack

    design = REPO / "design"
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(
        [str(design / "packages" / p / "src") for p in stack.DESIGN_PACKAGES] + [str(design)]))
    r = subprocess.run([stack.design_python(), "-m", "tests.fixtures.nfi.recording", "--url", client.base,
                        "--study", study, "--after", steps, "--client", CLIENT], cwd=str(design), env=env,
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        raise RuntimeError(f"nfi after-steps failed ({r.returncode}): {r.stderr[-1500:]}")
    return study


# ─── analysis inputs, defined by the seats that own them ─────────────────────
#
# Since WP7 an analysis runs only once a person has defined each of its required inputs ("this
# value is ours"): Analyses shows "Inputs needed" and the context bar's Run Analysis is disabled.
# The recording seed makes the model but nobody has confirmed anything in it, so a video that runs
# an analysis on camera asks for the inputs to be defined off camera first, as the owning seats
# would have done in earlier sessions (``seed(..., inputs="design_loop ...")``). The value stored
# with each confirmation is the model's value as the browser reads it
# (design/frontend/src/guide/gating.ts readInputValues), so the tool shows it as defined, not
# "changed since it was confirmed". Inputs with nothing in the model are left alone: the gate
# then stays shut and the take fails, rather than film a run on an invented value.

#: frontend/src/guide/gating.ts ANALYSES[*].required (tests/test_nfi_inputs.py compares the two)
REQUIRED = {
    "design_loop": ["mission.class", "mission.lifetime", "mission.mass_limit", "orbit", "payload.resources"],
    "mission_simulation": ["orbit", "modes", "budget.power"],
    "ground_segment": ["orbit", "ground.stations", "payload.resources"],
    "physics": ["orbit"] + [f"budget.{d}" for d in ("payload", "power", "aocs", "ttc", "obc", "thermal",
                                                      "structure", "propulsion")],
    "vv": ["requirements.thresholds"],
    "fmeca": ["components"],
}
#: who confirms each input: one of its owners in gating.ts INPUTS
OWNER = {"mission.class": "systems_engineer", "mission.lifetime": "customer", "mission.mass_limit": "systems_engineer",
         "orbit": "mission_analyst", "payload.performance": "payload_lead", "payload.resources": "payload_lead",
         "link": "comms_engineer", "ground.stations": "mission_analyst", "modes": "mission_analyst",
         "requirements.thresholds": "systems_engineer", "components": "systems_engineer",
         "budget.payload": "payload_lead", "budget.power": "power_engineer", "budget.aocs": "aocs_engineer",
         "budget.ttc": "comms_engineer", "budget.obc": "comms_engineer", "budget.thermal": "thermal_engineer",
         "budget.structure": "structures_engineer", "budget.propulsion": "propulsion_engineer"}
BUDGET_DOMAINS = ("payload", "power", "aocs", "ttc", "obc", "thermal", "structure", "propulsion")


def _num(v):
    return round(float(v), 3) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _clean(d: dict):
    out = {k: v for k, v in d.items() if v is not None and v != "" and v != []}
    return out or None


def _domain(el: dict) -> str:
    d = str(el.get("subsystem_domain") or "").lower()
    for name, aliases in (("power", ("power", "eps")), ("aocs", ("aocs", "adcs")),
                          ("ttc", ("ttc", "comms", "communications", "link")), ("obc", ("obc", "obdh", "data", "cdh")),
                          ("structure", ("structure", "structures", "mass"))):
        if d in aliases:
            return name
    return d


def input_values(study: dict, elements: list, modes: list, stations: list, req_tree: list) -> dict:
    """readInputValues of gating.ts, in Python, from the same API objects."""
    req = (study or {}).get("requirements") or {}
    o = req.get("orbit") or {}
    p0 = req.get("payloads") if isinstance(req.get("payloads"), list) else []
    link = req.get("link") or {}
    els = [e for e in elements or [] if e and not e.get("deleted_at") and e.get("in_scope") is not False]
    n_thr = len([r for r in req_tree or [] if r and r.get("threshold_param_path")
                 and (r.get("verification_method") or r.get("verification_methods"))])
    sel = sorted(str(s.get("id") or s.get("station_id") or s.get("name")) if isinstance(s, dict) else str(s)
                 for s in stations or [])
    v = {
        "mission.class": req.get("spacecraft_class") or None,
        "mission.lifetime": _num(req.get("design_lifetime_years")),
        "mission.mass_limit": _num(req.get("target_mass_kg")),
        "orbit": _clean({"type": o.get("orbit_type") or None, "altitude_km": _num(o.get("altitude_km")),
                         "inclination_deg": _num(o.get("inclination_deg")), "ltan": o.get("ltan") or None}),
        "payload.resources": _clean({"n": len(p0), "res": [_clean({
            "name": p.get("name"), "mass_kg": _num(p.get("mass_kg")), "power_w": _num(p.get("power_w")),
            "rate_mbps": _num(p.get("data_rate_mbps")), "duty_pct": _num(p.get("duty_cycle_percent"))}) for p in p0]})
        if p0 else None,
        "link": _clean({"band": link.get("band") or None, "down_bps": _num(link.get("downlink_rate_bps")),
                        "up_bps": _num(link.get("uplink_rate_bps")), "tx_w": _num(link.get("tx_power_w"))}),
        "ground.stations": sel or None,
        "modes": sorted(str(m.get("name") or m.get("id")) for m in modes) if modes else None,
        "requirements.thresholds": n_thr or None,
    }
    for d in BUDGET_DOMAINS:
        el = next((e for e in els if e.get("element_type") == "subsystem" and _domain(e) == d), None)
        v[f"budget.{d}"] = _clean({"mass_kg": _num(el.get("mass_kg")), "power_w": _num(el.get("power_avg_w"))}) if el else None
    comps = [e for e in els if e.get("element_type") in ("equipment", "component", "unit", "assembly")]
    v["components"] = len(comps) or None
    return v


def define_inputs(client, study: str, analyses) -> dict:
    """Define the required inputs of ``analyses`` (names or a space-separated string) as their
    owning seats would. Any study (the EOSAT-1 seed too)::

        - python: {call: "video/c2ovideo/nfi_seed.py:define_inputs", app: spacecdf, args: [client, "${study}", fmeca]}

    Raises when an input has no value in the model (nothing to define: the gate stays shut).
    Returns the keys defined."""
    names = analyses.split() if isinstance(analyses, str) else list(analyses)
    keys = []
    for a in names:
        if a not in REQUIRED:
            raise RuntimeError(f"unknown analysis {a!r} (one of {', '.join(REQUIRED)})")
        keys += [k for k in REQUIRED[a] if k not in keys]

    def get(path):
        r = client.get(path)
        r.raise_for_status()
        return r.json()

    vals = input_values(get(f"/api/studies/{study}"), get(f"/api/studies/{study}/elements"),
                        (get(f"/api/studies/{study}/modes") or {}).get("modes") or [],
                        (get(f"/api/studies/{study}/ground-stations") or {}).get("selected") or [],
                        get(f"/api/requirements/tree?study_id={study}"))
    done, missing = [], []
    for k in keys:
        if vals.get(k) is None:
            missing.append(k)
            continue
        seat = OWNER.get(k, "systems_engineer")
        c = type(client)(client.base, {**getattr(client, "headers", {}), "X-C2O-Client": CLIENT, "X-C2O-Seat": seat})
        c.put(f"/api/guide/{study}/inputs/{k}", json={"state": "defined", "value": vals[k]}).raise_for_status()
        done.append(k)
    if missing:
        raise RuntimeError(f"no value in the model for {', '.join(missing)} (study {study}): "
                           "the analysis cannot be run on camera")
    return done
