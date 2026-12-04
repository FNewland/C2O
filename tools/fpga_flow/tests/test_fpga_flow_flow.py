"""The flow wrapper with the external programs (each test skips when its programs are absent)."""
import pytest

from c2o_fpga_flow import flow, toolchain
from c2o_fpga_flow.flow import HDL_DIR
from fpga_flow_testutil import needs


@needs("yosys")
@pytest.mark.parametrize("top,ff", [("counter16", 16), ("counter_30s_12mhz", 29)])
def test_register_counts_closed_form(tmp_path, top, ff):
    r = flow.synth([HDL_DIR / "counter.v"], top, workdir=tmp_path)
    assert r.counts["ff"] == ff
    assert "yosys" in r.version.lower()


@needs("yosys")
def test_tmr_merge_detected(tmp_path):
    keep = flow.synth([HDL_DIR / "tmr.v"], "tmr_keep16", workdir=tmp_path / "k").counts
    naive = flow.synth([HDL_DIR / "tmr.v"], "tmr_naive16", workdir=tmp_path / "n").counts
    simplex = flow.synth([HDL_DIR / "tmr.v"], "simplex16", workdir=tmp_path / "s").counts
    assert (simplex["ff"], naive["ff"], keep["ff"]) == (16, 16, 48)


@needs("yosys")
def test_parameter_override_and_vhdl_refused(tmp_path):
    r = flow.synth([HDL_DIR / "counter.v"], "modcounter", params={"MOD": 1000}, workdir=tmp_path)
    assert r.counts["ff"] == 10                  # ceil(log2(1000))
    with pytest.raises(flow.FlowError):
        flow.synth([HDL_DIR / "tb_counter.vhd"], "tb_counter_vhd", workdir=tmp_path / "v")


@needs("yosys", "nextpnr-ice40", "icepack", "icetime")
def test_pnr_bitstream_and_icetime_second_route(tmp_path):
    s = flow.synth([HDL_DIR / "tmr.v"], "tmr_keep16", workdir=tmp_path)
    p = flow.pnr(s.json_path, "tmr_keep16", freq_hz=12e6, seed=1, workdir=tmp_path)
    assert p.fmax_mhz > 12 and p.logic_cells >= 48
    assert p.utilization["ICESTORM_LC"]["available"] == 5280
    b = flow.bitstream(p.asc_path)
    assert b["bytes"] == 104090                  # UP5K bitstream size is fixed by the device
    est = flow.icetime(p.asc_path, "up5k", 12e6)
    assert est == pytest.approx(p.fmax_mhz, rel=0.25)


@needs("iverilog", "vvp")
def test_iverilog_parameter_passing(tmp_path):
    r = flow.simulate("iverilog", [HDL_DIR / "counter.v", HDL_DIR / "tb_counter.v"], "tb_counter",
                      {"N": 77}, tmp_path)
    assert flow.extract(r.output, {"q": r"q=(\d+)"})["q"] == 77


@needs("ghdl")
def test_ghdl_generic(tmp_path):
    r = flow.simulate("ghdl", [HDL_DIR / "tb_counter.vhd"], "tb_counter_vhd", {"N": 50}, tmp_path)
    assert flow.extract(r.output, {"q": r"q=(\d+)"})["q"] == 50


@needs("verilator")
def test_verilator_generic(tmp_path):
    r = flow.simulate("verilator", [HDL_DIR / "counter.v", HDL_DIR / "tb_counter.v"], "tb_counter",
                      {"N": 33}, tmp_path)
    assert flow.extract(r.output, {"q": r"q=(\d+)"})["q"] == 33


@needs("sby")
def test_formal_pass_and_mutant(tmp_path):
    src = [HDL_DIR / "vote.sby", HDL_DIR / "vote_formal.v"]
    assert flow.formal("vote.sby", src, "good", tmp_path / "g")["status"] == "PASS"
    m = flow.formal("vote.sby", src, "mutant", tmp_path / "m")
    assert m["status"] == "FAIL" and m["counterexample_in_basecase"]


def test_derive_must_match(tmp_path):
    with pytest.raises(flow.FlowError):
        flow.stage([HDL_DIR / "counter.v"], tmp_path,
                   [{"name": "x.v", "from": "counter.v", "replace": [["no such text", "y"]]}])
    names = flow.stage([HDL_DIR / "counter.v"], tmp_path,
                       [{"name": "c2.v", "from": "counter.v", "replace": [["MOD = 65536", "MOD = 100"]]}])
    assert names == ["counter.v", "c2.v"] and "MOD = 100" in (tmp_path / "c2.v").read_text()
    with pytest.raises(FileNotFoundError):
        flow.stage([tmp_path / "missing.v"], tmp_path)


def test_missing_program_raises(monkeypatch):
    monkeypatch.setenv("PATH", "/nonexistent")
    assert toolchain.find("yosys") is None
    with pytest.raises(toolchain.ToolNotFound):
        flow.synth([HDL_DIR / "counter.v"], "counter16")
    assert all(r["build"] == "-" for r in toolchain.report())


def test_toolchain_order(monkeypatch):
    assert toolchain.order("native") == ("native", "yowasp")
    assert toolchain.order("yowasp-only") == ("yowasp",)
    monkeypatch.setenv("C2O_FPGA_TOOLCHAIN", "native")
    assert toolchain.order() == ("native", "yowasp")
    with pytest.raises(ValueError):
        toolchain.order("vivado")
