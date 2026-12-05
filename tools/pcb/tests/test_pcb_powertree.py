"""Power tree: energy balance, S6 WE13.2, D4 Ch. 9 and Table 10.2 recomputed by hand."""
import pytest
import yaml

from pcb_testutil import EXAMPLES
from c2o_pcb.cases import load_tree, run_case
from c2o_pcb.powertree import Element, Tree


@pytest.mark.parametrize("name", ["pdm_powertree.yaml", "obc_powertree.yaml", "obc_powertree_buck.yaml"])
def test_energy_balance(name):
    t = load_tree(EXAMPLES / name)
    for c in ("min", "nom", "max"):
        r = t.solve(t.v[c])
        assert r.p_in == pytest.approx(sum(r.load_p.values()) + sum(r.loss.values()), rel=1e-9)


def test_s6_options_by_hand():
    pc, pio, pot, eta = 1.25, 0.25, 0.40, 0.85
    a = t = load_tree(EXAMPLES / "obc_powertree.yaml").solve(28.8)
    assert a.p_in == pytest.approx(3.3 * ((pio + pot) / 3.3 + pc / 1.8) / eta, rel=1e-12)
    b = load_tree(EXAMPLES / "obc_powertree_buck.yaml").solve(28.8)
    assert b.p_in == pytest.approx((pio + pot + pc / eta) / eta, rel=1e-12)
    assert a.p_in - b.p_in == pytest.approx(0.97, abs=0.005)        # S6 NUMBERS: difference 0.97 W
    del t


def test_d4_table_10_2_by_hand(repo):
    cfg = repo / "sim" / "configs" / "eosat1"
    eps = yaml.safe_load((cfg / "subsystems" / "eps.yaml").read_text(encoding="utf-8"))
    sim = yaml.safe_load((cfg / "simulation.yaml").read_text(encoding="utf-8"))["eps"]
    t = load_tree(EXAMPLES / "pdm_powertree.yaml")
    for e in t.elements:
        if e.type == "series":
            e.r = 0.0
    _, loads = t.design_currents()
    shed = sim["load_shed"]["levels_v"]
    vmax = max(eps["battery"]["soc_100_v"], sim["bus_protection"]["ov_v"])
    power = {"obc": eps["obc_power_w"], "ttc_rx": eps["transponder_rx_power_w"],
             "ttc_tx": eps["transponder_hi_power_w"], "payload": eps["payload_power_w"],
             "fpa_cooler": eps["fpa_cooler_power_w"], **sim["line_power_w"]}
    trips = dict(sim["overcurrent"]["thresholds_a"])
    power["prop"], trips["prop"] = 14.0, 0.8      # D4 prints the former monopropellant line (case file note)
    for ln, p in power.items():
        if ln.startswith("htr"):
            i = p / eps["battery"]["voltage_nom"] ** 2 * vmax
        else:
            i = p / shed.get(ln, eps["battery"]["soc_0_v"])
        assert loads[ln]["current_a"] == pytest.approx(i, abs=1e-3), ln
        assert loads[ln]["trip_a"] == trips[ln]
    assert min(d["trip_ratio"] for d in loads.values()) == pytest.approx(1.49, abs=0.005)   # prop, D4


def test_pdm_example_and_finding_f_pcb_1():
    r = run_case(EXAMPLES / "pdm_powertree.yaml")
    assert r.passed
    mn = r.data["corners"]["min"]
    # resistive heaters draw less at 24 V; with drops the all-on input is 3.07 A, not D4's 3.21 A
    assert mn["i_in_A"] == pytest.approx(3.066, abs=0.002)
    assert r.data["design_current_A"]["L_FPA_COOLER"] == pytest.approx(15.0 / mn["net_v"]["L_FPA_COOLER"])


def test_structure_errors():
    t = Tree("V", {"min": 1, "nom": 1, "max": 1}, [Element("a", "load", "X", power=1.0)])
    assert t.check() and "no source" in t.check()[0]
    t = Tree("V", {"min": 5, "nom": 5, "max": 5}, [Element("l", "ldo", "V", "O", v_out=6.0),
                                                   Element("x", "load", "O", power=1.0)])
    with pytest.raises(ValueError, match="below output"):
        t.solve(5.0)
