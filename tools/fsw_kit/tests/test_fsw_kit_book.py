"""The tool against S7's own analysis outputs (read as JSON; the scripts are not run because
they write their outputs into books/, which this tool may not change)."""
import pytest

from fsw_kit_testutil import S7, s7_json
from c2o_fsw_kit import dictionary as dct
from c2o_fsw_kit import inversion as inv
from c2o_fsw_kit import pus, sched


@pytest.fixture(scope="module")
def ch03(repo):
    return s7_json("ch03_rta.json")


def test_ch03_rta(ch03):
    ts = [sched.Task(n, T / 1000, C / 1000) for n, T, C in zip(("RG-A", "RG-1", "RG-S"), ch03["periods_ms"],
                                                                ch03["wcet_ms"])]
    rs = sched.rta(ts)
    assert [round(r.response * 1000, 6) for r in rs] == ch03["RTA_ms"] == ch03["sim_worst_ms"]
    assert round(sched.utilisation(ts), 4) == ch03["U_total"]
    assert round(sched.ll_bound(3), 4) == ch03["LL_bound_n3"]
    assert round(sched.ll_bound(1000), 4) == ch03["LL_bound_n1000"]
    assert round(sched.max_wcet(ts, "RG-A", ["RG-1"]) * 1000) == ch03["max_CA_for_RG1_ms"]
    assert round(sched.max_wcet(ts, "RG-A", ["RG-S"]) * 1000) == ch03["max_CA_for_RGS_ms"]
    k = sched.breakdown_factor(ts)
    assert k == pytest.approx(ch03["breakdown_k"], abs=1e-3)                 # book steps k by 0.001
    assert k * sched.utilisation(ts) == pytest.approx(ch03["breakdown_U"], abs=2e-4)
    assert sched.simulate(ts).busy_fraction == pytest.approx(ch03["busy_fraction_sim"])
    p31 = [sched.Task(f"t{i}", T, C) for i, (T, C) in enumerate(((20, 4), (50, 10), (100, 25), (200, 30)))]
    assert [r.response for r in sched.rta(p31)] == ch03["P3_1_RTA"] == ch03["P3_1_sim"]
    sc = sched.rta(sched.scaled(ts, 84 / 29))
    assert [round(r.response * 1000, 1) for r in sc] == ch03["P3_5_RTA_ms"]
    we = ch03["WE3_2"]
    kick = sched.watchdog_kick_interval(1.0, rs[1].response, 0.060)
    assert round(kick * 1000) == we["kick_interval_max_ms"]
    assert sched.missed_kicks_tolerated(we["watchdog_ms"] / 1000, kick) == we["missed_kicks_tolerated"]
    for lim in ch03["WE3_2_limiting"]:
        two = [sched.Task("A", 0.5, lim["C_A_ms"] / 1000), sched.Task("1", 1.0, 0.12)]
        assert sched.rta(two)[1].schedulable == lim["RG1_meets_deadline"]


def test_ch03_inversion(repo):
    j = s7_json("ch03_inversion.json")
    jobs = [inv.Job(t["n"], t["p"], t["r"], [("cs", "mutex", d) if k == "cs" else ("cpu", d) for k, d in t["seg"]],
                    t["D"]) for t in j["tasks"]]
    for p_tool, p_book in (("none", "none"), ("pip", "PIP"), ("ipcp", "IPCP")):
        assert inv.simulate_jobs(jobs, p_tool).response == j[p_book]["response_ms"]
    jobs[1].segments = [("cpu", 50.0)]
    assert inv.simulate_jobs(jobs, "none").response["H"] == j["P3_8"]["none"]
    assert inv.simulate_jobs(jobs, "pip").response["H"] == j["P3_8"]["PIP"]


def test_ch06_we63(cfg_root):
    w = s7_json("ch06_pus_core.json")["we63"]
    e, x = dct.load_eosat1(cfg_root), dct.load_xtce(cfg_root / "xtce" / "eosat1.xml")
    d = dct.diff(e, x, sections=("commands", "telemetry"))
    assert len(e.commands) == w["tc_catalog"] and len(x.commands) == w["xtce_metacommands"]
    assert d.sections["commands"].only_a == w["catalog_not_in_xtce"]
    assert d.sections["commands"].only_b == w["xtce_not_in_catalog"]
    # The 2026-12 iodine thruster retired 5 propulsion parameters and added 6 (and one
    # event); S7's printed JSON predates it, so either the book value or book + 1 holds
    # until the S7 analysis is re-run.
    assert len(e.telemetry) in (w["parameters_yaml"], w["parameters_yaml"] + 1)
    assert len(x.telemetry) in (w["xtce_parameters"], w["xtce_parameters"] + 1)
    assert len(d.sections["telemetry"].only_a) == w["params_missing_in_xtce"]
    assert d.hk["sids"] == w["hk_sids"] and d.hk["containers"] == w["xtce_hk_container_sids"]
    assert d.hk["without_container"] == w["hk_sids_without_container"]
    assert len(e.events) in (w["events"], w["events"] + 1)
    assert sum(1 for c in e.commands.values() if c.service == 8) == w["tc_service8"]


def test_ch04_service_counts(cfg_root):
    m = s7_json("ch04_service_map.json")
    cov = pus.coverage(cfg_root)
    assert m["n_services"] == cov.totals["configured_services"]
    for r in m["rows"]:
        assert cov.row(r["service"]).n_tc == r["tcs"]
    gaps_cfs = sum(cov.row(r["service"]).n_tc for r in m["rows"] if r["cfs_fit"] == "gap")
    assert gaps_cfs == m["tcs_in_gap_services_cfs"] == 49


def test_appendix_a_table(repo):
    """Appendix A Table A.1 read as text: TCs and TC subtypes per service."""
    text = (S7 / "chapters" / "91_appendix_a_pus.md").read_text(encoding="utf-8")
    cov = pus.coverage(repo / "sim" / "configs" / "eosat1")
    n = 0
    for line in text.splitlines():
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) == 5 and parts[0].isdigit() and parts[3] != "reports only":
            s = int(parts[0])
            assert cov.row(s).n_tc == int(parts[2])
            assert list(cov.row(s).tc_subtypes) == [int(x) for x in parts[3].split(",")]
            n += 1
    assert n == 14
