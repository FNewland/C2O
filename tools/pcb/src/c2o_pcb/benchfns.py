"""Functions the benchmark files call (``method: c2o_pcb.benchfns:<name>``).

Each takes the benchmark's inputs (SI unless the name says otherwise) and returns the value in
the unit the benchmark states, so the comparison in ``c2o_core.bench`` is direct.
"""
from __future__ import annotations

from pathlib import Path

from . import copper, current, derating, impedance
from .powertree import Tree
from .qty import MIL, OZ_THICKNESS_M

EXAMPLES = Path(__file__).resolve().parents[2] / "examples" / "eosat1"


def sheet_resistance_mohm(thickness_m: float, t_k: float = copper.T20) -> float:
    return copper.sheet_resistance(thickness_m, t_k) * 1e3


def via_resistance_mohm(hole_m: float, plating_m: float, length_m: float, rho: float) -> float:
    return copper.via_resistance(hole_m, plating_m, length_m, rho_factor=rho / copper.RHO_IACS_20C) * 1e3


def ipc2221_current_a(width_mil: float, thickness_mil: float, dt_k: float, internal: bool) -> float:
    return current.ipc2221_current(width_mil * MIL, thickness_mil * MIL, dt_k, internal)


def brooks_adam_dt_k(current_a: float, width_mil: float, weight_oz: float, environment: str) -> float:
    return current.brooks_adam_dt(current_a, width_mil * MIL, weight_oz * OZ_THICKNESS_M, environment)[0]


def microstrip_hj_ohm(w_mil: float, h_mil: float, t_mil: float, er: float) -> float:
    return impedance.microstrip(w_mil * MIL, h_mil * MIL, er, t_mil * MIL)[0]


def stripline_cohn_ohm(b_over_w: float, er: float) -> float:
    return impedance.stripline_cohn(1.0, b_over_w, er)


def _tree(name: str, ideal: bool) -> Tree:
    from .cases import load_tree
    t = load_tree(EXAMPLES / name)
    if ideal:
        for e in t.elements:
            if e.type == "series":
                e.r = 0.0
    return t


def obc_board_input_w(option: str) -> float:
    """S6 WE13.2 board input power at 28.8 V, option A (LDO core) or B (buck core)."""
    t = _tree("obc_powertree.yaml" if option == "A" else "obc_powertree_buck.yaml", False)
    return t.solve(t.v["nom"]).p_in


def pdm_all_on_current_a(v_bus: float) -> float:
    """D4 Ch. 9: all nine lines on at the given bus voltage, every line power taken as constant
    power (as D4 does), no series drops."""
    t = _tree("pdm_powertree.yaml", True)
    for e in t.elements:
        if e.type == "load":
            e.model = "constant_power"
    return t.solve(v_bus).net_i[t.source]


def pdm_line_worst_current_a(line: str) -> float:
    """D4 Ch. 10 Table 10.2: worst-case steady current of one line (shed level, no drops)."""
    t = _tree("pdm_powertree.yaml", True)
    return t.design_currents()[1][line]["current_a"]


def stress_ratio(applied: float, rating: float) -> float:
    return applied / rating


def ecss_ceramic_min_rating_v(applied_v: float, t_case_c: float) -> float:
    std = derating.load_standard("ecss")
    return derating.min_rating(applied_v, std.rule("capacitor_ceramic", "voltage"), t_case_c)[0]


def eee_ceramic_selected_v(applied_v: float) -> float:
    std = derating.load_standard("eee-inst-002")
    series = [6.3, 10, 16, 25, 35, 50, 63, 100, 200, 250, 500]
    return derating.min_rating(applied_v, std.rule("capacitor_ceramic", "voltage"), 25.0, series)[1]
