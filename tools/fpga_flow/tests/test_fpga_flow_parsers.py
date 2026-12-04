"""Report parsers on saved reports: S6's own Yosys, nextpnr and SymbiYosys output files
(read in place) and synthetic documents. Needs no external program."""
import json

import pytest

from c2o_fpga_flow import flow
from fpga_flow_testutil import S6A, needs_s6

pytestmark = needs_s6()


@pytest.mark.parametrize("top,ff,lut,carry,lc,fmax", [
    ("cnt_simplex", 16, 16, 14, 19, 102.46), ("cnt_ltmr", 48, 32, 14, 83, 63.09),
    ("cnt_gtmr", 48, 112, 42, 117, 71.45)])
def test_ch11_stat_and_pnr_logs(top, ff, lut, carry, lc, fmax):
    cells = flow.parse_stat_text((S6A / "hdl_ch11" / f"{top}.stat").read_text())
    c = flow.classify_cells(cells)
    assert (c["ff"], c["lut4"], c["carry"]) == (ff, lut, carry)
    p = flow.parse_nextpnr_log((S6A / "hdl_ch11" / f"{top}_s1.pnr").read_text())
    assert p["logic_cells"] == lc and p["fmax_mhz"] == pytest.approx(fmax)
    assert p["logic_cells_available"] == flow.devices()["devices"]["up5k"]["logic_cells"]


def test_ch12_reports_match_results_json():
    r = json.loads((S6A / "results_ch12.json").read_text())
    for top, ref in r["synth"].items():
        b = S6A / "hdl_ch12" / "build"
        c = flow.classify_cells(flow.parse_stat_text((b / f"{top}.stat").read_text()))
        assert (c["lut4"], c["ff"], c["carry"], c["bram"]) == (ref["lut4"], ref["ff"], ref["carry"], ref["bram"])
        rep = flow.parse_nextpnr_report((b / f"{top}_rep.json").read_text())
        assert round(rep["fmax_mhz"], 1) == ref["fmax_mhz"]
        assert rep["utilization"]["ICESTORM_LC"]["used"] == ref["logic_cells"]


@pytest.mark.parametrize("run,status,base", [("tmr_single", "PASS", False), ("tmr_two", "FAIL", True),
                                             ("wdt_full_prove", "PASS", False), ("wdt_mut_prove", "FAIL", True),
                                             ("wdt_small_cover", "PASS", False)])
def test_sby_logs(run, status, base):
    r = flow.parse_sby((S6A / "hdl_ch12" / "build" / run / "logfile.txt").read_text())
    assert r["status"] == status and r["counterexample_in_basecase"] == base


def test_stat_json_drops_hierarchy_entries():
    doc = {"modules": {"\\vote3": {}, "\\tmr_keep16": {}},
           "design": {"num_cells_by_type": {"$scopeinfo": 1, "SB_DFFSR": 48, "SB_LUT4": 32, "vote3": 1}}}
    assert flow.parse_stat_json(doc) == {"SB_DFFSR": 48, "SB_LUT4": 32}
    old = "   Number of cells: 3\n     SB_LUT4                         80\n     SB_DFFSR 31\n"
    assert flow.parse_stat_text(old) == {"SB_LUT4": 80, "SB_DFFSR": 31}


def test_extract_and_icetime_parsers():
    out = "bite at cycle 74 early='0'\nbite at cycle 108 early='1'\nRESULT N=5 q=12\n"
    ex = flow.extract(out, {"bites": {"regex": r"bite at cycle (\d+) early='(\d)'", "all": True},
                            "q": r"q=(\d+)", "none": r"zzz(\d)"})
    assert ex == {"bites": [[74, 0], [108, 1]], "q": 12, "none": None}
    assert flow.parse_icetime("// Timing estimate: 16.26 ns (61.51 MHz)") == 61.51
