"""Budget margins at a review, read through tool T1 (``c2o_se_trace``).

Each budget file (``c2o.se_trace.budget/1``) is evaluated under each of its policies at the
review: the file's own snapshot for that review when it has one (it keeps the measured flag),
otherwise a snapshot at the review with the phase the review reads margins under
(``reviews.margin_phase``, or the pack's ``phase:``). No margin arithmetic is repeated here.
"""
from __future__ import annotations

from pathlib import Path

from . import _core  # noqa: F401  (puts c2o_se_trace on the path in a checkout)
from ._core import i18n
from c2o_se_trace import budgets as _b  # noqa: E402


def evaluate(paths: list[str | Path], review: str, phase: str, cfg=None, lang: str | None = None) -> dict:
    rows, checks, findings = [], [], []
    for p in paths:
        try:
            b = _b.load_budget(p, cfg)
        except (_b.BudgetError, ValueError, KeyError) as e:
            findings.append(f"{Path(p).name}: {e}")
            continue
        snap = next((s for s in b.snapshots if s.review.upper() == review), None) or _b.Snapshot(review, phase)
        for pname in b.policies:
            pol = _b.load_policy(pname)
            try:
                r = _b.mass_snapshot(b, snap, pol) if b.kind == "allocation" else _b.capability_snapshot(b, snap, pol)
            except (_b.BudgetError, KeyError) as e:
                findings.append(f"{b.budget} under {pol.name} at phase {snap.phase}: {e}")
                continue
            row = {"budget": b.budget, "kind": b.kind, "policy": pol.name, "phase": snap.phase,
                   "unit": b.unit, "title": b.title, "file": Path(p).name, "passed": bool(r["passed"])}
            if b.kind == "allocation":
                row.update(total=r["total"], allocation=r["allocation"], margin=r["margin"],
                           margin_pct=r["margin_pct"], allocation_for_zero_margin=r["allocation_for_zero_margin"],
                           system_margin_pct=r["system_margin_pct"])
                detail = i18n.t("review_pack.margins.detail_alloc", lang, budget=b.budget, policy=pol.name,
                                unit=b.unit, total=f"{r['total']:.3f}", alloc=f"{r['allocation']:.2f}",
                                margin=f"{r['margin']:+.3f}", pct=f"{r['margin_pct']:+.1f}")
            else:
                row.update(capability=r["capability"], demand=r["demand"], required=r["required"],
                           margin=r["margin"], margin_pct=r["margin_pct_of_required"],
                           margin_vs_capability_pct=r["margin_vs_capability_pct"])
                if "thresholds" in r and snap.phase in r["thresholds"]:
                    row["threshold_pct"] = r["thresholds"][snap.phase]["min_pct"]
                thr = (i18n.t("review_pack.margins.detail_thr", lang, v=f"{row['threshold_pct']:g}")
                       if "threshold_pct" in row else "")
                detail = i18n.t("review_pack.margins.detail_cap", lang, budget=b.budget, policy=pol.name,
                                unit=b.unit, cap=f"{r['capability']:.2f}", req=f"{r['required']:.2f}",
                                margin=f"{r['margin']:+.2f}", cd=f"{r['margin_vs_capability_pct']:.1f}", thr=thr)
            row["detail"] = detail
            rows.append(row)
            checks.append((f"{b.budget}/{pol.name}", bool(r["passed"]), detail))
    return {"rows": rows, "checks": checks, "findings": findings}
