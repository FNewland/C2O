"""Requirement verification against the pointing budgets of volume S4 (tool T8 ``adcsbud``).

The closed-loop Monte Carlo gives, per body axis, the control error (estimate against
reference) and the knowledge error (truth against estimate). The verification route:

1. take the S4 pointing budget case of ``adcsbud`` (``c2o.adcsbud.pointing/1``);
2. replace the contributor whose name starts with ``replace`` (by default the
   "Control error" line, which in S4 is the configured ``pointing_sigma_deg / sqrt 2``) by
   the Monte Carlo control-error sigma of the worst cross-boresight axis, and add the
   largest mean control error as a bias line;
3. evaluate the budget with ``c2o_adcsbud.cases.run_pointing`` (adcsbud's summation rules,
   ECSS-E-HB-60-10A) and read its requirement checks.

The second, independent route is the empirical one: the 99.73rd percentile of the total
simulated pointing error (truth against reference) over all runs, compared directly with the
line-of-sight APE requirement. Both must pass.
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import numpy as np
import yaml

ARCSEC = math.pi / 180.0 / 3600.0


def budget_with_mc(pointing_case: str | Path, control_sigma: float, control_mean: float,
                   replace: str = "Control error", budget: str | None = None,
                   knowledge_sigma: float | None = None, replace_knowledge: str | None = None) -> dict:
    """The adcsbud case mapping with the Monte Carlo lines in place of the replaced ones."""
    doc = yaml.safe_load(Path(pointing_case).read_text(encoding="utf-8"))
    found = False
    for b in doc.get("budgets", []):
        if budget and b["name"] != budget:
            continue
        new = []
        for c in b["contributors"]:
            if c["name"].startswith(replace):
                found = True
                new.append({"name": "Control error (gnc_lab Monte Carlo)", "kind": "random",
                            "value": f"{control_sigma / ARCSEC:.6g} arcsec", "knowledge": False,
                            "indices": ["APE"], "basis": "c2o_gnc_lab closed-loop Monte Carlo, sigma of the worst cross-boresight axis"})
                if control_mean:
                    new.append({"name": "Control mean error (gnc_lab Monte Carlo)", "kind": "bias",
                                "value": f"{abs(control_mean) / ARCSEC:.6g} arcsec", "knowledge": False,
                                "indices": ["APE"], "basis": "largest |mean| over runs and cross-boresight axes"})
            elif replace_knowledge and knowledge_sigma is not None and c["name"].startswith(replace_knowledge):
                new.append({**c, "name": c["name"] + " (gnc_lab Monte Carlo)",
                            "value": f"{knowledge_sigma / ARCSEC:.6g} arcsec"})
            else:
                new.append(c)
        b["contributors"] = new
    if not found:
        raise ValueError(f"no contributor starting with {replace!r} in {pointing_case}")
    return doc


def evaluate(doc: dict, eosat1_root=None, lang: str | None = None):
    """Run adcsbud on the modified case (written to a temporary file) and return its result."""
    from c2o_adcsbud.cases import run_pointing
    with tempfile.TemporaryDirectory(prefix="gnc_lab_verify_") as d:
        p = Path(d) / "pointing_mc.yaml"
        p.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
        return run_pointing(p, eosat1_root, lang)


def empirical_check(total_errors, requirement: float, percentile: float = 99.73) -> dict:
    v = np.asarray(total_errors, float)
    p = float(np.percentile(v, percentile))
    return {"percentile": percentile, "value_rad": p, "requirement_rad": requirement,
            "passed": bool(p <= requirement), "margin_pct": 100.0 * (requirement / p - 1.0) if p else None,
            "n_samples": int(v.size)}
