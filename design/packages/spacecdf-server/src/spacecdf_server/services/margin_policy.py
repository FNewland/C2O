"""SpaceCDF — margin policy engine (replaces AI "consistency checking" of budgets).

Applies ``configs/margin_policy.yaml`` (ESA "Margin philosophy for science assessment
studies" issue 1.3, plus labelled C2O defaults) to the element tree and the design
parameters:

* mass: per-unit maturity margin (category A/B 5 %, C 10 %, D 20 %), a harness allowance of
  5 % of the mass with maturity margins less the harness already modelled as units, then the
  system margin (the gate's ladder step, or the study's own hold when that is larger) → the
  ONE "mass with margins" figure, compared with the CubeSat Design Specification limit or the
  study mass target (owner ruling 2026-12-14, logic audit P1 and P2);
* power: per-unit maturity margin + 20 % system margin, compared with the EOL array
  power when the design loop has produced it;
* propellant residual 2 %, tank volume +10 %;
* ΔV: 5 % on calculated manoeuvres, 100 % on orbit maintenance and attitude control;
* data handling: RAM ≤ 50 % used, CPU peak ≤ 50 %, storage margin (C2O default).

Pure function: ``evaluate_margins(elements, params, ...)`` → dict. No AI, no I/O
apart from the cached config and KB.
"""
from __future__ import annotations

from typing import Any

from . import rule_config as rc
from .rule_inputs import by_id, instances, kb_component, leaves_with, param, perf, qty

CONFIG = "margin_policy"

#: Review gates of the margin ladder, in maturity order.
LADDER_GATES = ("mdr", "prr", "srr", "pdr", "cdr")


def ladder(cfg: dict | None = None) -> dict[str, Any]:
    """The system margin ladder ("C2O default"): label, convention and one value per gate."""
    cfg = cfg or rc.load(CONFIG)
    lad = cfg["system_margin_ladder"]
    rows = []
    for g in LADDER_GATES:
        node = lad["by_gate"][g]
        ref = rc.ref_of(cfg, node)
        rows.append({"gate": g, "percent": float(node["value"]), "standard_ref": ref["standard_ref"],
                     "c2o_default": ref["c2o_default"]})
    return {"label": lad["label"], "convention": lad["convention"], "applies_to": lad.get("applies_to", []),
            "standard_ref": rc.ref_of(cfg, lad)["standard_ref"], "by_gate": rows}


def system_margin_percent(gate: str | None, resource: str = "mass", cfg: dict | None = None) -> float:
    """System margin (%) for ``resource`` at review ``gate`` (mdr/prr/srr/pdr/cdr).

    With no gate (or a gate outside the ladder) the flat ``mass``/``power`` value applies.
    """
    cfg = cfg or rc.load(CONFIG)
    g = (gate or "").strip().lower()
    if g == "mcr":   # the old name of MDR (ruling 3)
        g = "mdr"
    lad = cfg.get("system_margin_ladder") or {}
    if g in (lad.get("by_gate") or {}) and resource in (lad.get("applies_to") or ["mass", "power"]):
        return float(lad["by_gate"][g]["value"])
    return float(cfg[resource]["system_margin_percent"]["value"])


def _system_node(cfg: dict, gate: str | None, resource: str) -> dict:
    g = (gate or "").strip().lower()
    g = "mdr" if g == "mcr" else g
    by = (cfg.get("system_margin_ladder") or {}).get("by_gate") or {}
    return by[g] if g in by else cfg[resource]["system_margin_percent"]


def study_hold(policy: dict | None, gate: str | None, resource: str, cfg: dict | None = None) -> dict | None:
    """The study's system-margin hold for ``resource`` at ``gate``, or None.

    ``policy`` is ``study.margin_policy``; the hold applies at every ladder gate up to and including
    ``through_gate`` (no ``through_gate``: every gate), to the listed ``resources`` (default mass
    and power), and only when it is above the ladder's step (a hold never lowers the margin)."""
    ov = (policy or {}).get("study_override") if isinstance(policy, dict) else None
    if not isinstance(ov, dict) or ov.get("percent") in (None, ""):
        return None
    try:
        pct = float(ov["percent"])
    except (TypeError, ValueError):
        return None
    if resource not in (ov.get("resources") or ["mass", "power"]):
        return None
    g = (gate or "").strip().lower()
    g = "mdr" if g == "mcr" else g
    through = str(ov.get("through_gate") or "").strip().lower()
    if through and through in LADDER_GATES:
        if g not in LADDER_GATES or LADDER_GATES.index(g) > LADDER_GATES.index(through):
            return None
    ladder_pct = system_margin_percent(g or None, resource, cfg)
    if pct <= ladder_pct:
        return None
    return {"percent": pct, "through_gate": through or None, "rationale": ov.get("rationale") or "",
            "ladder_percent": ladder_pct}


def applied_system_margin(gate: str | None, resource: str = "mass", policy: dict | None = None,
                          cfg: dict | None = None) -> dict[str, Any]:
    """The system margin in force for ``resource`` at ``gate``: the larger of the ladder step and
    the study's hold (owner ruling 2026-12-14, logic audit P2).

    ``{percent, source: ladder | study_hold, ladder_percent}``. Every gate line, the roll-up and
    MP-MASS-01 read the margin here, so a study that holds 20 % through PDR is judged at 20 % by
    each of them."""
    ladder_pct = system_margin_percent(gate, resource, cfg)
    hold = study_hold(policy, gate, resource, cfg)
    if hold:
        return {"percent": float(hold["percent"]), "source": "study_hold", "ladder_percent": ladder_pct}
    return {"percent": ladder_pct, "source": "ladder", "ladder_percent": ladder_pct}


#: words that mark a unit as harness already modelled in the tree (English and French)
_HARNESS_WORDS = ("harness", "cable", "cabling", "wiring", "harnais", "câble", "câblage")


def is_harness(e: dict, index: dict[str, dict] | None = None) -> bool:
    """Whether a unit is harness modelled in the tree: a knowledge-base part of category
    ``harnesses``, a unit below a Harness subsystem, or a unit named harness or cable.

    The harness allowance (5 % of the mass with maturity margins) stands for harness that is not
    modelled yet, so what is modelled is taken off it (logic audit P1)."""
    kb = kb_component(e) or {}
    if str(kb.get("category") or "").lower() in ("harness", "harnesses"):
        return True
    name = str(e.get("name") or "").lower()
    if any(w in name for w in _HARNESS_WORDS):
        return True
    cur = e
    seen = 0
    while cur is not None and seen < 50:
        if cur.get("subsystem_domain") == "harness":
            return True
        cur = (index or {}).get(cur.get("parent_id") or "")
        seen += 1
    return False


def _category(e: dict, cfg: dict, resource: str = "mass") -> tuple[str, str]:
    """(category letter, how it was chosen: element | trl | no_kb).

    ``resource="power"`` first reads ``performance.power_maturity_category`` (wave 3: a unit's
    power figure can be less mature than its mass, e.g. an estimated transmit power, ESA R-P-11..13);
    without it the power margin follows the mass category."""
    cats = cfg["maturity_margins"]["categories"]
    if resource == "power":
        explicit = str(perf(e).get("power_maturity_category") or "").strip().upper()
        if explicit in cats:
            return explicit, "element"
    explicit = str(perf(e).get("maturity_category") or "").strip().upper()
    if explicit in cats:
        return explicit, "element"
    kb = kb_component(e) or {}
    trl = e.get("trl") if e.get("trl") is not None else kb.get("trl")
    heritage = bool(e.get("heritage_json") or kb.get("heritage_missions"))
    if trl is None and not kb:
        return cfg["category_from_trl"].get("no_kb_component", "D"), "no_kb"
    trl = int(trl or 0)
    for r in cfg["category_from_trl"]["rules"]:
        if trl >= int(r.get("min_trl", 0)) and (heritage or not r.get("requires_heritage")):
            return r["category"], "trl"
    return "D", "trl"


def maturity(e: dict, cfg: dict | None = None, resource: str = "mass") -> dict[str, Any]:
    """The element's maturity category and margin: the ONE source (F3, rule EB-01).

    ``{category, percent, category_from: element|trl|no_kb, label{en,fr}, standard_ref}``.
    ``e`` may be an element dict or a KB part wrapped as ``{"trl", "kb_component_id",
    "heritage_json"}``. Element ``margin_percent`` columns are kept equal to ``percent``.
    """
    cfg = cfg or rc.load(CONFIG)
    cat, how = _category(e, cfg, resource)
    node = cfg["maturity_margins"]["categories"][cat]
    return {"category": cat, "percent": float(node["percent"]), "category_from": how,
            "label": node.get("label"), "standard_ref": rc.ref_of(cfg, cfg["maturity_margins"])["standard_ref"]}


def maturity_percent(e: dict, resource: str = "mass") -> float:
    """Shorthand for ``maturity(e, resource=...)["percent"]`` (never raises: 20 % if the policy is unreadable)."""
    try:
        return maturity(e, resource=resource)["percent"]
    except Exception:  # noqa: BLE001 — a broken policy file must not break element writes
        return 20.0


def convention(cfg: dict | None = None) -> dict[str, Any]:
    """The margin convention and ladder label shown next to every budget."""
    cfg = cfg or rc.load(CONFIG)
    lad = cfg["system_margin_ladder"]
    return {"label": lad["label"], "convention": lad["convention"], "standard_ref": rc.ref_of(cfg, lad)["standard_ref"]}


def _units(elements: list[dict], field: str, cfg: dict) -> list[dict]:
    cats = cfg["maturity_margins"]["categories"]
    rows = []
    idx = by_id(elements)
    for e in leaves_with(elements, field):
        cat, how = _category(e, cfg, "power" if field.startswith("power") else "mass")
        # per spacecraft: the unit's quantity × the quantity of each subsystem above it
        n = instances(e, idx)
        cbe = float(e.get(field) or 0) * n
        pct = float(cats[cat]["percent"])
        row = {"element_id": e["id"], "name": e.get("name", ""), "quantity": n,
               "cbe": round(cbe, 4), "category": cat, "category_from": how,
               "margin_percent": pct, "with_margin": round(cbe * (1 + pct / 100), 4)}
        if field == "mass_kg" and is_harness(e, idx):
            row["harness"] = True
        rows.append(row)
    rows.sort(key=lambda r: -r["cbe"])
    return rows


def _val(node: dict) -> float:
    return float(node["value"])


def evaluate_margins(
    elements: list[dict],
    params: dict[str, Any] | None = None,
    *,
    mass_limit_kg: float | None = None,
    mass_limit_ref: dict[str, Any] | None = None,
    gate: str | None = None,
    study_policy: dict | None = None,
) -> dict[str, Any]:
    """Margin policy applied to the design. ``mass_limit_kg`` is the CDS or target limit.

    ``gate`` (mdr/prr/srr/pdr/cdr) picks the system margin from the ladder; without it the
    flat ``system_margin_percent`` applies. ``study_policy`` is ``study.margin_policy``: a hold
    recorded there replaces the ladder step where it is larger (:func:`applied_system_margin`).
    """
    cfg = rc.load(CONFIG)
    params = params or {}
    checks: list[dict] = []
    mm_ref = rc.ref_of(cfg, cfg["maturity_margins"])

    # ------------------------------------------------------------------ mass
    m = cfg["mass"]
    units = _units(elements, "mass_kg", cfg)
    cbe = sum(u["cbe"] for u in units)
    maturity = sum(u["with_margin"] for u in units)
    # The harness allowance stands for harness not modelled yet: harness and cable units already
    # in the tree are taken off it (never below zero), so nothing is counted twice.
    harness_allowance = maturity * _val(m["harness_percent"]) / 100
    harness_modelled = sum(u["with_margin"] for u in units if u.get("harness"))
    harness = max(0.0, harness_allowance - harness_modelled)
    nominal_dry = maturity + harness
    sys_mass_node = _system_node(cfg, gate, "mass")
    sys_mass = applied_system_margin(gate, "mass", study_policy, cfg)
    sys_mass_pct = sys_mass["percent"]
    system = nominal_dry * sys_mass_pct / 100
    total_dry = nominal_dry + system
    prop = param(params, "propulsion.propellant_mass_kg") or param(params, "mass.propellant_kg")
    residual = (prop or 0) * _val(m["propellant_residual_percent"]) / 100
    total_wet = total_dry + (prop or 0) + residual
    mass = {
        "units": units, "cbe_kg": round(cbe, 3), "with_maturity_kg": round(maturity, 3),
        "harness_kg": round(harness, 3), "harness_allowance_kg": round(harness_allowance, 3),
        "harness_modelled_kg": round(harness_modelled, 3), "nominal_dry_kg": round(nominal_dry, 3),
        "system_margin_kg": round(system, 3), "total_dry_kg": round(total_dry, 3),
        "propellant_kg": prop, "propellant_residual_kg": round(residual, 3) if prop else None,
        "total_wet_kg": round(total_wet, 3), "limit_kg": mass_limit_kg,
        "system_margin_percent": sys_mass_pct, "system_margin_source": sys_mass["source"],
        "ladder_percent": sys_mass["ladder_percent"],
    }
    hold_en = " (study hold)" if sys_mass["source"] == "study_hold" else ""
    hold_fr = " (marge retenue par l’étude)" if sys_mass["source"] == "study_hold" else ""
    sys_ref = rc.ref_of(cfg, sys_mass_node)
    if not units:
        checks.append(rc.check_item(
            "MP-MASS-01", {"en": "Mass with margins", "fr": "Masse avec marges"}, "not_evaluated",
            {"en": "No space-segment element carries a mass yet.",
             "fr": "Aucun élément du segment spatial n’a encore de masse."}, sys_ref))
    elif mass_limit_kg:
        ok = total_wet <= mass_limit_kg
        checks.append(rc.check_item(
            "MP-MASS-01", {"en": "Mass with margins within the limit", "fr": "Masse avec marges dans la limite"},
            "pass" if ok else "fail",
            {"en": f"{rc.fmt(total_wet, 2)} kg with maturity margins, the harness allowance "
                   f"({_val(m['harness_percent']):g} %, less the harness already modelled) and the system margin "
                   f"({sys_mass_pct:g} %{hold_en}) vs limit {rc.fmt(mass_limit_kg, 2)} kg.",
             "fr": f"{rc.fmt_fr(total_wet, 2)} kg avec les marges de maturité, la provision de harnais "
                   f"({_val(m['harness_percent']):g} %, moins le harnais déjà modélisé) et la marge système "
                   f"({sys_mass_pct:g} %{hold_fr}) pour une limite de {rc.fmt_fr(mass_limit_kg, 2)} kg."},
            mass_limit_ref or sys_ref, value=round(total_wet, 3), limit=mass_limit_kg, unit="kg"))
    else:
        checks.append(rc.check_item(
            "MP-MASS-01", {"en": "Mass with margins within the limit", "fr": "Masse avec marges dans la limite"},
            "not_evaluated",
            {"en": f"{rc.fmt(total_wet, 2)} kg with margins; no form factor or mass target to compare with.",
             "fr": f"{rc.fmt_fr(total_wet, 2)} kg avec marges ; ni facteur de forme ni masse cible pour comparer."},
            sys_ref, value=round(total_wet, 3), unit="kg"))
    # Units whose maturity category had to be guessed from "no KB part" are worth a look.
    guessed = [u for u in units if u["category_from"] == "no_kb"]
    if guessed:
        checks.append(rc.check_item(
            "MP-MASS-02", {"en": "Maturity category set for every unit", "fr": "Catégorie de maturité définie pour chaque unité"},
            "warn",
            {"en": f"{len(guessed)} unit(s) without a KB part or TRL are treated as new designs (category D, 20 %).",
             "fr": f"{len(guessed)} unité(s) sans pièce de la base ni TRL sont traitées comme des conceptions nouvelles (catégorie D, 20 %)."},
            rc.ref_of(cfg, cfg["category_from_trl"]), count=len(guessed),
            element_ids=[u["element_id"] for u in guessed]))

    # ------------------------------------------------------------------ power
    p = cfg["power"]
    punits = _units(elements, "power_avg_w", cfg)
    p_cbe = sum(u["cbe"] for u in punits)
    p_mat = sum(u["with_margin"] for u in punits)
    sys_power_node = _system_node(cfg, gate, "power")
    sys_power = applied_system_margin(gate, "power", study_policy, cfg)
    sys_power_pct = sys_power["percent"]
    p_sys = p_mat * sys_power_pct / 100
    p_total = p_mat + p_sys
    available = param(params, "power.sa_power_eol_w")
    # The array is sized on the WORST SUNLIT MODE, not the orbit average (course textbook
    # §8.4.4 and ch. 21 rule of thumb; Franz's ruling 2026-11-06): in sunlight it must carry
    # the loads and recharge the battery. The design loop's sunlit demand is that case; the
    # maturity factor of the units and the system margin are applied to it. Without it the
    # orbit-average sum of the units is the fallback, said so in the message.
    sunlit = param(params, "power.total_sunlight_w")
    mat_factor = (p_mat / p_cbe) if p_cbe > 0 else 1.0
    basis = "sunlit" if sunlit else "orbit_average"
    p_demand = (sunlit * mat_factor) if sunlit else p_mat
    p_sys_d = p_demand * sys_power_pct / 100
    p_check = p_demand + p_sys_d
    power = {"units": punits, "cbe_w": round(p_cbe, 3), "with_maturity_w": round(p_mat, 3),
             "system_margin_w": round(p_sys, 3), "total_w": round(p_total, 3), "available_eol_w": available,
             "system_margin_percent": sys_power_pct, "system_margin_source": sys_power["source"],
             "ladder_percent": sys_power["ladder_percent"],
             "sizing_basis": basis, "sizing_demand_w": round(p_check, 3)}
    pref = rc.ref_of(cfg, sys_power_node)
    title = {"en": "Worst sunlit-mode power with margins within EOL generation",
             "fr": "Puissance du mode ensoleillé le plus exigeant, avec marges, sous la production en fin de vie"}
    if (punits or sunlit) and available:
        ok = p_check <= available
        what_en = "worst sunlit-mode demand" if sunlit else "orbit-average demand (no sunlit mode yet)"
        what_fr = "demande du mode ensoleillé le plus exigeant" if sunlit else "demande moyenne orbitale (pas encore de mode ensoleillé)"
        checks.append(rc.check_item(
            "MP-PWR-01", title,
            "pass" if ok else "fail",
            {"en": f"{rc.fmt(p_check)} W {what_en} with maturity and system ({sys_power_pct:g} %) "
                   f"margins vs {rc.fmt(available)} W EOL array power.",
             "fr": f"{rc.fmt_fr(p_check)} W de {what_fr} avec les marges de maturité et système "
                   f"({sys_power_pct:g} %) pour {rc.fmt_fr(available)} W produits en fin de vie."},
            pref, value=round(p_check, 2), limit=available, unit="W"))
    else:
        checks.append(rc.check_item(
            "MP-PWR-01", title,
            "not_evaluated",
            {"en": "Needs the sunlit power demand (or unit power values) and the EOL array power from the design loop.",
             "fr": "Il faut la demande de puissance au soleil (ou les puissances des unités) et la puissance du générateur en fin de vie (boucle de conception)."},
            pref, value=round(p_check, 2) if (punits or sunlit) else None, unit="W"))

    # ------------------------------------------------------------------ ΔV
    dv = cfg["delta_v"]
    classes = dv.get("parameter_classes") or {}
    margin_of = {"calculated_manoeuvre": dv["calculated_manoeuvre_percent"],
                 "orbit_maintenance": dv["orbit_maintenance_percent"],
                 "attitude_control": dv["attitude_control_percent"]}
    dv_rows = []
    for cls, pids in classes.items():
        if cls not in margin_of:
            continue
        for pid in pids or []:
            v = param(params, pid)
            if v is None or v <= 0:
                continue
            pct = _val(margin_of[cls])
            dv_rows.append({"parameter": pid, "class": cls, "delta_v_ms": v, "margin_percent": pct,
                            "with_margin_ms": round(v * (1 + pct / 100), 2),
                            **{k: rc.ref_of(cfg, margin_of[cls])[k] for k in ("standard_ref", "c2o_default")}})
    dv_total = sum(r["with_margin_ms"] for r in dv_rows)
    dv_avail = param(params, "propulsion.delta_v_total_ms")
    delta_v = {"rows": dv_rows, "total_with_margin_ms": round(dv_total, 2), "available_ms": dv_avail}
    dvref = rc.ref_of(cfg, dv["calculated_manoeuvre_percent"])
    if dv_rows and dv_avail is not None:
        ok = dv_avail >= dv_total
        checks.append(rc.check_item(
            "MP-DV-01", {"en": "ΔV capability covers ΔV with margins", "fr": "Le ΔV disponible couvre le ΔV avec marges"},
            "pass" if ok else "fail",
            {"en": f"{rc.fmt(dv_avail)} m/s available vs {rc.fmt(dv_total)} m/s needed with margins.",
             "fr": f"{rc.fmt_fr(dv_avail)} m/s disponibles pour {rc.fmt_fr(dv_total)} m/s nécessaires avec marges."},
            dvref, value=dv_avail, limit=round(dv_total, 2), unit="m/s"))
    elif dv_rows:
        checks.append(rc.check_item(
            "MP-DV-01", {"en": "ΔV capability covers ΔV with margins", "fr": "Le ΔV disponible couvre le ΔV avec marges"},
            "not_evaluated",
            {"en": f"{rc.fmt(dv_total)} m/s needed with margins; propulsion capability not computed yet.",
             "fr": f"{rc.fmt_fr(dv_total)} m/s nécessaires avec marges ; capacité de propulsion pas encore calculée."},
            dvref, limit=round(dv_total, 2), unit="m/s"))

    # ------------------------------------------------------------------ data handling
    dh = cfg["data_handling"]
    ram_used, ram_cap, cpu_peak = _obc_figures(elements, params)
    if ram_used is not None and ram_cap:
        pct = 100 * ram_used / ram_cap
        lim = _val(dh["ram_max_used_percent"])
        checks.append(rc.check_item(
            "MP-DH-01", {"en": "On-board RAM use", "fr": "Utilisation de la mémoire vive embarquée"},
            "pass" if pct <= lim else "fail",
            {"en": f"{rc.fmt(pct, 0)} % of RAM used (limit {lim:g} %).",
             "fr": f"{rc.fmt_fr(pct, 0)} % de la mémoire vive utilisée (limite {lim:g} %)."},
            rc.ref_of(cfg, dh["ram_max_used_percent"]), value=round(pct, 1), limit=lim, unit="%"))
    if cpu_peak is not None:
        lim = _val(dh["cpu_max_peak_percent"])
        checks.append(rc.check_item(
            "MP-DH-02", {"en": "Processor peak load", "fr": "Charge de pointe du processeur"},
            "pass" if cpu_peak <= lim else "fail",
            {"en": f"Peak CPU load {rc.fmt(cpu_peak, 0)} % (limit {lim:g} %).",
             "fr": f"Charge de pointe {rc.fmt_fr(cpu_peak, 0)} % (limite {lim:g} %)."},
            rc.ref_of(cfg, dh["cpu_max_peak_percent"]), value=cpu_peak, limit=lim, unit="%"))
    need = param(params, "data.storage_required_gb")
    cap = _obc_storage_gb(elements)
    if need is not None and cap:
        smargin = _val(dh["storage_margin_percent"]) if "storage_margin_percent" in dh else 50.0
        ok = cap >= need * (1 + smargin / 100)
        checks.append(rc.check_item(
            "MP-DH-03", {"en": "Mass-memory storage margin", "fr": "Marge de stockage en mémoire de masse"},
            "pass" if ok else "fail",
            {"en": f"{rc.fmt(cap, 1)} GB on board vs {rc.fmt(need, 2)} GB needed + {smargin:g} %.",
             "fr": f"{rc.fmt_fr(cap, 1)} Go à bord pour {rc.fmt_fr(need, 2)} Go nécessaires + {smargin:g} %."},
            rc.ref_of(cfg, dh.get("storage_margin_percent", {"source": "c2o_default"})),
            value=cap, limit=round(need * (1 + smargin / 100), 2), unit="GB"))

    policy = {
        "maturity_margins": {c: {"percent": v["percent"], "label": v["label"]}
                             for c, v in cfg["maturity_margins"]["categories"].items()},
        "maturity_ref": mm_ref["standard_ref"],
        **{f"{sect}.{k}": {"value": v["value"], **{kk: rc.ref_of(cfg, v)[kk] for kk in ("standard_ref", "c2o_default")}}
           for sect in ("mass", "power", "delta_v", "data_handling", "thermal")
           for k, v in cfg[sect].items() if isinstance(v, dict) and "value" in v},
    }
    lad = ladder(cfg)
    g = (gate or "").strip().lower()
    system_margin = {"gate": "mdr" if g == "mcr" else (g or None), "mass_percent": sys_mass_pct,
                     "power_percent": sys_power_pct, "mass_source": sys_mass["source"],
                     "power_source": sys_power["source"], "ladder_mass_percent": sys_mass["ladder_percent"],
                     "ladder_power_percent": sys_power["ladder_percent"], "label": lad["label"],
                     "convention": lad["convention"], "ladder": lad["by_gate"]}
    return {"policy": policy, "system_margin": system_margin, "mass": mass, "power": power, "delta_v": delta_v,
            "checks": checks, "summary": rc.summarise(checks)}


def _obc_elements(elements: list[dict]) -> list[dict]:
    out = []
    for e in leaves_with(elements, "mass_kg") + [x for x in elements if x.get("subsystem_domain") == "obc"]:
        kb = kb_component(e) or {}
        if kb.get("category") == "obc" or e.get("subsystem_domain") == "obc" or "obc" in (e.get("name") or "").lower():
            out.append(e)
    return out


def _obc_figures(elements: list[dict], params: dict) -> tuple[float | None, float | None, float | None]:
    """(RAM used MB, RAM capacity MB, CPU peak %) from parameters or OBC element performance."""
    ram_used = param(params, "data.ram_used_mb")
    ram_cap = param(params, "data.ram_capacity_mb")
    cpu = param(params, "data.cpu_peak_percent")
    for e in _obc_elements(elements):
        pf = perf(e)
        kb = (kb_component(e) or {}).get("performance") or {}
        ram_used = ram_used if ram_used is not None else _num(pf.get("ram_used_mb"))
        ram_cap = ram_cap or _num(pf.get("ram_mb")) or _num(kb.get("ram_mb"))
        cpu = cpu if cpu is not None else _num(pf.get("cpu_peak_percent"))
    return ram_used, ram_cap, cpu


def _obc_storage_gb(elements: list[dict]) -> float | None:
    for e in _obc_elements(elements):
        pf = perf(e)
        kb = (kb_component(e) or {}).get("performance") or {}
        for src in (pf, kb):
            for k in ("storage_gb", "mass_memory_gb", "flash_gb"):
                v = _num(src.get(k))
                if v:
                    return v
    return None


def _num(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None
