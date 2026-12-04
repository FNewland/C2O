"""EOSAT-1 examples reproduce volume S6's numbers (Chapters 8, 10, 11 and 12).

The expected values are read from the volume's own analysis results (read-only):
results_ch11_scrub.json, ch08_mitigation.out.json, results_ch12.json, results_ch11_tmr.json.
"""
import math

import pytest

from c2o_fpga_flow import seu, toolchain
from c2o_fpga_flow.cases import run_case
from fpga_flow_testutil import EXAMPLES, flow_results, needs_s6, s6_json, s6_value

pytestmark = needs_s6()
DAY, YEAR = 86400.0, 365.25 * 86400.0
TLAB = {1: "1 s", 10: "10 s", 60: "60 s", 600: "600 s", 3600: "3600 s", 86400: "86400 s"}
REL = 1e-9


def ch11(key):
    return s6_value("results_ch11_scrub.json", key)


def ch08(key):
    return s6_json("ch08_mitigation.out.json")[key]["value"]


# ------------------------------------------------------------------ Chapter 11 WE11.1
@pytest.fixture(scope="module")
def seu_res():
    return run_case(EXAMPLES / "eosat1_seu_ch11.yaml")


def test_seu_rates(seu_res):
    d = seu_res.data
    assert d["inputs"]["orbit_period_s"] == pytest.approx(ch11("T_orbit_s"), rel=REL)
    assert d["inputs"]["life_days"] == pytest.approx(ch11("life_days"), rel=REL)
    for case in ("D1_low", "D1_high", "simulator"):
        r = d["rates"][case]
        assert r["le_per_day"] == pytest.approx(ch11(f"Le_per_day_{case}"), rel=REL)
        assert r["mean_days_between"] == pytest.approx(ch11(f"mean_days_between_{case}"), rel=REL)
        assert r["p_interrupt_per_orbit"] == pytest.approx(ch11(f"P_interrupt_per_orbit_{case}"), rel=1e-6)
        assert r["interrupts_life"] == pytest.approx(ch11(f"interrupts_life_{case}"), rel=REL)
        assert r["p_no_interrupt_life"] == pytest.approx(ch11(f"P_no_interrupt_life_{case}"), rel=1e-6)
    for f in ("0.05", "0.3"):
        assert d["le_per_day_fe_range"][f] == pytest.approx(ch11(f"Le_per_day_fe{f}"), rel=REL)


def test_seu_scrub_table(seu_res):
    sc = seu_res.data["scrub"]
    for T, lab in TLAB.items():
        assert sc[lab]["U_simplex"] == pytest.approx(ch11(f"U_simplex_T{T}"), rel=REL)
        assert sc[lab]["outage_s_per_year"] == pytest.approx(ch11(f"outage_per_year_T{T}_s"), rel=REL)
        for G in (1, 100):
            assert sc[lab][f"tmr_rate_G{G}"] == pytest.approx(ch11(f"tmr_fail_rate_T{T}_G{G}"), rel=REL)
            assert sc[lab][f"P_tmr_life_G{G}"] == pytest.approx(ch11(f"P_tmr_fail_life_T{T}_G{G}"), rel=1e-6)
            assert sc[lab][f"P_tmr_orbit_G{G}"] == pytest.approx(ch11(f"P_tmr_fail_orbit_T{T}_G{G}"), rel=1e-6)
    t = seu_res.data["targets"]
    assert t["T_for_U_1e-05_s"] == pytest.approx(ch11("T_for_U1e-05"), rel=REL)
    assert t["T_for_U_1e-06_s"] == pytest.approx(ch11("T_for_U1e-06"), rel=REL)
    assert t["T_for_Ptmr_0.001_G1_s"] / 3600 == pytest.approx(ch11("T_for_Ptmr1e-3_G1_h"), rel=1e-6)


def test_seu_ports_and_monte_carlo(seu_res):
    d = seu_res.data
    assert d["port"]["bytes_per_s"] / 1e6 == pytest.approx(ch11("cfg_port_MB_s"))
    assert d["port"]["t_pass_s"] * 1e3 == pytest.approx(ch11("t_full_readback_ms"))
    for T in (1, 10, 60):
        assert d["port"]["duty_pct"][TLAB[T]] == pytest.approx(ch11(f"port_duty_T{T}_pct"))
    assert d["blind_scrub"]["t_pass_s"] == pytest.approx(ch11("t_blind_spi_quad_s"))
    mc = d["monte_carlo"]
    assert mc["p_analytic"] == pytest.approx(ch11("mc_tmr_P_analytic"), rel=1e-9)
    # second route: the tool's own Monte Carlo (numpy generator, seed 1111) within 4 standard errors
    assert abs(mc["p_mc"] - mc["p_analytic"]) < 4 * mc["std_err"]
    assert abs(mc["p_mc"] - ch11("mc_tmr_P")) < 4 * mc["std_err"]
    assert seu_res.passed


def test_seu_chapter7_rates_through_the_api():
    life = 3 * YEAR
    for k, lam in (("ch7_sdram", 3.2549e-9), ("ch7_gr712_sram", 4.15e-7)):
        le = seu.essential_upset_rate(1e8, 0.1, lam / DAY)
        assert le * DAY == pytest.approx(ch11(f"Le_per_day_{k}"), rel=REL)
        assert seu.simplex_unavailability(le, 60) == pytest.approx(ch11(f"U_simplex_T60_{k}"), rel=REL)
        assert seu.p_tmr_defeat(le, 60, 1, life) == pytest.approx(ch11(f"P_tmr_life_T60_G1_{k}"), rel=1e-6)
        assert seu.period_for_tmr(le, 1e-3, life) == pytest.approx(ch11(f"T_for_Ptmr1e-3_G1_{k}_s"), rel=1e-6)


def test_campaign_planning():
    d = run_case(EXAMPLES / "eosat1_campaign_ch11.yaml").data
    assert d["zero_failure"]["0.01"] == ch11("n_zero_fail_95_p0.01")
    assert d["zero_failure"]["0.001"] == ch11("n_zero_fail_95_p0.001")
    assert d["proportion"]["n"] == ch11("n_prop_1pct")
    assert d["proportion"]["halfwidth"] == pytest.approx(ch11("fi_halfwidth_4000"), rel=1e-4)
    assert d["poisson_upper"]["0"] == pytest.approx(ch11("poisson_upper95_k0"), rel=1e-9)
    assert d["poisson_upper"]["7"] == pytest.approx(ch11("poisson_upper95_k7"), rel=1e-9)
    b = d["beam"]
    for k, key in (("fluence_bit_cm2", "beam_fluence_bit_cm2"), ("flux_max_cm2_s", "beam_flux_max"),
                   ("time_bit_s", "beam_time_bit_s"), ("fluence_design_cm2", "beam_fluence_design_cm2"),
                   ("time_design_days", "beam_time_design_days"),
                   ("upsets_per_unit_fluence", "beam_upsets_per_unit_fluence")):
        assert b[k] == pytest.approx(ch11(key), rel=1e-9), k
    assert d["exhaustive_h"] == pytest.approx(ch11("t_exhaustive_ess_h"), rel=1e-12)


# ------------------------------------------------------------------ Chapter 8
NAMES = {"simulator": "simulator", "physics_quiet_LIS": "physics quiet LIS",
         "physics_quiet_FF400": "physics quiet FF400", "physics_worst_week": "physics worst week"}


def test_edac_ch08():
    res = run_case(EXAMPLES / "eosat1_edac_ch08.yaml")
    d = res.data
    for mine, book in NAMES.items():
        r = d["rates"][mine]
        assert r["upsets_per_day"] == pytest.approx(ch08(f"rate {book}"), rel=1e-12)
        for lab, bl in (("20 min", "20 min"), ("24 h", "24 h")):
            assert r["scrub"][lab]["ue_per_year"] == pytest.approx(ch08(f"UE/yr {book} scrub {bl}"), rel=1e-6)
            assert r["scrub"][lab]["mtbue_years"] == pytest.approx(ch08(f"MTBUE {book} scrub {bl}"), rel=1e-6)
        for y in ("2 yr", "3 yr"):
            assert r["no_scrub"][y] == pytest.approx(ch08(f"expected UE words, no scrub, {y}, {book}"), rel=1e-6)
    assert d["max_scrub_period_h"]["approx"] == pytest.approx(
        ch08("max scrub period for 1e-3 UE/yr at worst-week rate"), rel=1e-9)
    assert d["max_scrub_period_h"]["exact"] == pytest.approx(d["max_scrub_period_h"]["approx"], rel=1e-4)
    ev = d["events"]["worst_week"]
    assert ev["20 min"] == pytest.approx(ch08("expected UE words during one worst week, 20-min scrub"), rel=1e-6)
    assert ev["24 h"] == pytest.approx(ch08("expected UE words during one worst week, 24 h scrub"), rel=1e-6)
    sc = d["symbol_code"]
    assert sc["rates"]["simulator"]["20 min"] == pytest.approx(
        ch08("RS(12,8) UE per year, 20 min, simulator rate"), rel=1e-6)
    assert sc["events"]["worst_week"]["20 min"] == pytest.approx(ch08("RS(12,8) UE per worst week, 20 min"), rel=1e-6)
    assert sc["events"]["worst_week"]["24 h"] == pytest.approx(ch08("RS(12,8) UE per worst week, 24 h"), rel=1e-6)
    se = d["scrub_engine"]
    assert se["bandwidth_kB_s"] == pytest.approx(ch08("scrub bandwidth 20 min (256 MiB data)"), rel=1e-12)
    assert se["share_of_bus_peak_pct"] == pytest.approx(ch08("scrub share of 320 MB/s peak"), rel=1e-12)
    r12 = s6_json("results_ch12.json")["eosat1_scrub"]
    assert se["min_full_pass_s"] == pytest.approx(r12["min_full_pass_s_at_80MHz"], rel=1e-12)
    assert se["gap_cycles"] == pytest.approx(r12["gap_cycles_for_20min"], rel=1e-12)
    assert se["duty"] == pytest.approx(r12["duty_for_20min"], rel=1e-12)
    assert d["mbe_per_day"]["poisson"] == pytest.approx(ch08("GR712RC MBE rate, Poisson pair term"), rel=1e-4)
    assert d["mbe_per_day"]["pair_bound"] == pytest.approx(ch08("GR712RC MBE rate without the 1/2"), rel=1e-12)
    mc = d["monte_carlo"]
    assert mc["p_mc"] == pytest.approx(mc["p_analytic"], rel=0.05)
    assert res.passed


def test_tmr_ch08():
    d = run_case(EXAMPLES / "eosat1_tmr_ch08.yaml").data
    pairs = {"R_simplex": "simplex R, 3 yr, 2000 FIT", "R_tmr": "TMR R (perfect voter)",
             "R_tmr_voter": "TMR R with 100 FIT voter", "crossover_years": "TMR crossover time ln2/lambda",
             "voter_break_even_fit": "voter rate that cancels TMR gain at 3 yr",
             "unreliability_ratio": "unreliability simplex / TMR"}
    for k, b in pairs.items():
        assert d[k] == pytest.approx(ch08(b), rel=1e-9), k
    for beta in ("0.01", "0.05", "0.1"):
        assert d["beta"][beta] == pytest.approx(ch08(f"TMR R with common-cause beta = {beta}"), rel=1e-12)
    reg = d["register"]
    assert reg["fail_rate_per_bit_year"] == pytest.approx(ch08("TMR register fail rate, voted every clock"), rel=1e-9)
    assert reg["p_simplex_unrefreshed"] == pytest.approx(
        ch08("simplex register upset probability, 3 yr, never rewritten"), rel=1e-9)
    assert reg["p_tmr_unrefreshed"] == pytest.approx(ch08("TMR register (no refresh) failure probability, 3 yr"),
                                                     rel=1e-9)
    mc = d["monte_carlo"]
    assert abs(mc["R_tmr_voter_mc"] - d["R_tmr_voter"]) < 4 * mc["std_err"]
    assert d["partitioned_optimum"]["reliability"] == pytest.approx(0.988, abs=5e-4)


# ------------------------------------------------------------------ Chapters 10-12: the flow
def _book_versions() -> bool:
    """True when Yosys 0.71 and nextpnr 0.11 are in use, the versions S6 ran: then resource
    counts and Fmax must equal the book exactly; otherwise only the version-independent ones."""
    return ("0.71" in toolchain.version("yosys")) and ("0.11" in toolchain.version("nextpnr-ice40"))


@pytest.fixture(scope="module")
def flows(tmp_path_factory):
    if not (toolchain.find("yosys") and toolchain.find("nextpnr-ice40")):
        pytest.skip("Yosys and nextpnr-ice40 are not installed")
    return flow_results(str(tmp_path_factory.mktemp("eosat1_flows")))


def test_flow_ch12_synthesis(flows):
    res = flows["eosat1_flow_ch12.yaml"]
    ref = s6_json("results_ch12.json")
    d = res.data["designs"]
    for top, r in ref["synth"].items():
        assert d[top]["ff"] == r["ff"] and d[top]["bram"] == r["bram"], top
        assert d[top]["fmax_mhz"] > 12
        if _book_versions():
            assert (d[top]["lut4"], d[top]["carry"], d[top]["logic_cells"]) == (r["lut4"], r["carry"], r["logic_cells"])
            assert round(d[top]["fmax_mhz"], 1) == r["fmax_mhz"]
    if _book_versions():
        assert d["parity32_default"]["lut4"] == ref["parity32_lut4"]["abc9_default"]
        assert d["parity32_noabc"]["lut4"] == ref["parity32_lut4"]["noabc"]
        assert d["wdt_top"]["bitstream_bytes"] == ref["bitstream_bytes_wdt"]
        assert res.data["ratios"]["TMR overhead, logic cells"] == pytest.approx(ref["tmr_overhead"]["lc_ratio"], abs=0.005)
    assert d["parity32_default"]["lut4"] >= ref["parity32_lut4"]["bound"]
    w = res.data["watchdog_sizing"]
    assert w["counter_bits"] == ref["wdt_counter_bits"] == 29
    assert w["timeout_cycles"] == 360_000_000 and w["window_cycles"] == 6_000_000
    assert res.data["ratios"]["TMR overhead, flip-flops (preserved copies / simplex)"] == ref["tmr_overhead"]["ff_ratio"]
    assert res.passed, [c for c in res.checks if not c.passed]


def test_flow_ch12_verification(flows):
    res = flows["eosat1_verify_ch12.yaml"]
    ref = s6_json("results_ch12.json")
    if res.skipped:
        pytest.skip("; ".join(res.skipped))
    sims = res.data["simulations"]
    assert [tuple(x) for x in sims["ghdl_wdt"]["model"]] == [tuple(x) for x in ref["ghdl_wdt"]["bites_model"]]
    ex = sims["secded_check"]["extracted"]
    assert (ex["single"], ex["double"]) == (ref["cocotb_secded"]["single_errors"], ref["cocotb_secded"]["double_errors"])
    assert ex["codeword"].upper() == ref["cocotb_secded"]["codeword_0x0801C000"][2:].upper()
    for lab in "ABC":
        got, book = sims[f"scrub_{lab}"]["extracted"], ref["scrub_campaign"][lab]
        for k in ("injected", "visits", "corrected", "uncorrectable"):
            assert got[k] == book[k], (lab, k)          # Icarus $random: the same sequence as S6
        m = sims[f"scrub_{lab}"]["model"]
        assert m["expected_unc_closed_form"] == pytest.approx(book["expected_unc_closed_form"], rel=1e-9)
    for name, book in (("wdt_small_prove", "wdt_small_prove"), ("wdt_full_prove", "wdt_full_prove"),
                       ("wdt_small_cover", "wdt_small_cover"), ("wdt_mutant_prove", "wdt_mutant_prove"),
                       ("tmr_single_event", "tmr_single_event"), ("tmr_two_copies", "tmr_two_copies")):
        assert res.data["formal"][name]["status"] == ref["formal"][book]["status"], name
    assert res.data["ratios"]["Uncorrectable per visit, B over A (m^2 law: 4)"] == pytest.approx(
        ref["scrub_ratio_B_over_A_per_visit"], rel=1e-9)
    assert res.passed, [c for c in res.checks if not c.passed]


def test_flow_ch11_tmr_overhead(flows):
    res = flows["eosat1_tmr_overhead_ch11.yaml"]
    ref = s6_json("results_ch11_tmr.json")
    d = res.data["designs"]
    for top in ("cnt_simplex", "cnt_ltmr", "cnt_gtmr"):
        c = ref["cells"][top]
        assert (d[top]["ff"], d[top]["lut4"], d[top]["carry"]) == (c["SB_DFF"], c["SB_LUT4"], c["SB_CARRY"])
        if _book_versions():
            assert d[top]["logic_cells"] == ref["pnr"][top]["logic_cells"]
            assert d[top]["fmax_mhz_seeds"] == pytest.approx(ref["pnr"][top]["fmax_MHz_seeds"], abs=0.01)
            assert d[top]["fmax_mhz"] == pytest.approx(ref["pnr"][top]["fmax_MHz_median"], abs=0.01)
    assert res.passed, [c for c in res.checks if not c.passed]
    assert math.isclose(res.data["ratios"]["Global TMR / simplex, LUT4"], 7.0)
