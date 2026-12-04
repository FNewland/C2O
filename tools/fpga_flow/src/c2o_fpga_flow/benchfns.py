"""Entry points for the benchmark files in ``benchmarks/`` (``c2o_core.bench`` calls
``method(**inputs)`` and compares the returned float with the expected value).

Benchmarks whose method needs an external program raise ``ToolNotFound`` when it is
absent; ``c2o-fpga_flow validate`` reports them as skipped rather than failed.
"""
from __future__ import annotations

import math
import tempfile

from . import edac, flow, models, seu, stats, tmr

HDL = flow.HDL_DIR
DAY = 86400.0


# ---------------------------------------------------------------- TMR
def tmr_partitioned(r0: float, m: int, r_voter: float = 1.0) -> float:
    return tmr.r_tmr_partitioned(float(r0), int(m), float(r_voter))


def tmr_partitioned_optimum(r0: float, r_voter: float, output: str = "reliability") -> float:
    m, r = tmr.optimum_partitions(float(r0), float(r_voter))
    return float(m) if output == "modules" else r


def tmr_r(r: float) -> float:
    return tmr.r_tmr(float(r))


def tmr_mttf_ratio(lam: float) -> float:
    return tmr.mttf_tmr(lam) / tmr.mttf_simplex(lam)


# ---------------------------------------------------------------- upsets and EDAC
def sigma_per_bit(sigma_device_cm2: float, n_bits: float) -> float:
    return seu.cross_section_per_bit(float(sigma_device_cm2), float(n_bits))


def mbe_per_day(seu_rate_per_s: float, words: float, t_access_s: float,
                convention: str = "pair_bound") -> float:
    return edac.mbe_rate(seu_rate_per_s, words, t_access_s, convention) * DAY


def p_ge2(x: float) -> float:
    return edac.p_ge2(float(x))


def mtbue_years(rate_per_s: float, words: float, period_s: float) -> float:
    return 1.0 / (edac.ue_rate(rate_per_s, words, period_s) * 365.25 * DAY)


def scrub_campaign_closed_form(depth: int, gap: int, p_ppm: float, visits: int) -> float:
    period = depth * (4 + gap)
    m = p_ppm * 1e-6 * period / depth
    return edac.p_ge2(m) * visits


def p_tmr_config_life(n_bits: float, fe: float, lam_bit_per_day: float, period_s: float,
                      partitions: int, life_years: float) -> float:
    le = seu.essential_upset_rate(n_bits, fe, lam_bit_per_day / DAY)
    return seu.p_tmr_defeat(le, period_s, int(partitions), life_years * 365.25 * DAY)


def secded_codeword(word: int) -> float:
    return float(models.secded_encode(int(word)))


# ---------------------------------------------------------------- statistics
def poisson_upper(k: int, conf: float) -> float:
    return stats.poisson_upper(int(k), float(conf))


def zero_failure_trials(p: float, conf: float) -> float:
    return float(stats.zero_failure_trials(float(p), float(conf)))


# ---------------------------------------------------------------- flow (external programs)
def synth_count(design: str, top: str, resource: str, device: str = "up5k",
                options: list | None = None) -> float:
    """Resource count of a shipped benchmark design after Yosys synthesis."""
    src = [HDL / d for d in design.split(",")]
    with tempfile.TemporaryDirectory(prefix="c2o_fpga_bench_") as wd:
        r = flow.synth(src, top, device, options or [], workdir=wd)
        return float(r.counts[resource])


def pnr_available_logic_cells(device: str = "up5k", package: str = "sg48") -> float:
    """Logic-cell capacity nextpnr reports for the device (checks data/devices.yaml)."""
    with tempfile.TemporaryDirectory(prefix="c2o_fpga_bench_") as wd:
        s = flow.synth([HDL / "counter.v"], "counter16", device, workdir=wd)
        p = flow.pnr(s.json_path, "counter16", device, package, 12e6, 1, workdir=wd)
        return float(p.utilization["ICESTORM_LC"]["available"])


def sim_counter(simulator: str, n: int) -> float:
    with tempfile.TemporaryDirectory(prefix="c2o_fpga_bench_") as wd:
        if simulator == "ghdl":
            r = flow.simulate("ghdl", [HDL / "tb_counter.vhd"], "tb_counter_vhd", {"N": n}, wd)
        else:
            r = flow.simulate(simulator, [HDL / "counter.v", HDL / "tb_counter.v"], "tb_counter",
                              {"N": n}, wd)
        v = flow.extract(r.output, {"q": r"RESULT N=\d+ q=(\d+)"})["q"]
        return float(v) if v is not None else math.nan


def counter_bits(states: float) -> float:
    return float(math.ceil(math.log2(states)))




def formal_pass(sby: str, task: str) -> float:
    """1.0 when SymbiYosys proves the shipped property, 0.0 when it finds a counterexample."""
    with tempfile.TemporaryDirectory(prefix="c2o_fpga_bench_") as wd:
        r = flow.formal(sby, [HDL / sby, HDL / "vote_formal.v"], task, wd)
        return {"PASS": 1.0, "FAIL": 0.0}.get(r["status"], math.nan)
