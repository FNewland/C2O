"""Case files (the EOSAT-1 examples reproduce S8), CLI, French output, validation report,
licence boundary and catalogue parity."""
import json
import re

import pytest
import yaml

from sclink_testutil import BENCH, EXAMPLES, PKG
from c2o_sclink import cli
from c2o_sclink.cases import CaseError, run_case

# example -> {dotted path in the result: (S8 value, tolerance)}
S8_VALUES = {
    "eosat1_downlink_ladder.yaml": {
        "margins.5.0.Troll.HIGH.margin_db": (25.97, 0.005), "margins.5.0.Iqaluit.SAFE.margin_db": (50.05, 0.005),
        "margins.5.0.Iqaluit.LOW.margin_db": (38.0, 0.01), "margins.10.0.Iqaluit.HIGH.margin_db": (31.6, 0.06),
        "margins.90.0.Iqaluit.HIGH.margin_db": (43.6, 0.06), "design_table.cn0_dbhz": (80.65, 0.005),
        "design_table.range_km": (2110.8, 0.05), "design_table.atm_db": (2.87, 0.005),
        "worst.margin_db": (25.97, 0.005), "occupied_bandwidth.SAFE.occupied_bw_khz": (3.11, 0.005),
        "occupied_bandwidth.LOW.occupied_bw_khz": (49.76, 0.005),
        "occupied_bandwidth.HIGH.occupied_bw_khz": (99.51, 0.005)},
    "eosat1_downlink_pattern.yaml": {"pattern.by_station.Troll.HIGH.minimum.margin_db": (24.39, 0.005),
                                     "pattern.by_station.Troll.HIGH.gain_dbi.0": (1.42, 0.005)},
    "eosat1_beacon.yaml": {"design_table.cn0_dbhz": (61.20, 0.005), "design_table.margin_db": (29.10, 0.005)},
    "eosat1_uplink.yaml": {"design_table.cn0_dbhz": (85.34, 0.01), "design_table.margin_db": (39.71, 0.005),
                           "design_table.gt_dbk": (-26.03, 0.005)},
    "eosat1_uplink_e5.yaml": {"design_table.margin_db": (40.12, 0.005), "receiver_noise.tsys_input_k": (649.2, 0.05),
                              "receiver_noise.tsys_port_k": (728.4, 0.1)},
    "eosat1_antennas.yaml": {"uhf_dipole.directivity_dbi": (2.15, 0.005), "short_dipole.directivity_dbi": (1.76, 0.005),
                             "hemisphere.directivity_dbi": (3.01, 0.005), "patch_e2.q": (1.23, 0.005),
                             "patch_e2.angle_for_gain_deg.3.0": (58.6, 0.1), "patch_e1.design.width_mm": (45.2, 0.05),
                             "patch_e1.design.length_mm": (35.8, 0.05), "patch_e1.design.eps_eff": (3.35, 0.005),
                             "pair.fraction_below.3.0": (0.521, 0.001), "pair.fraction_below.0.0": (0.297, 0.001),
                             "pair.min_gain_dbi": (-10.0, 1e-6), "antenna_temperature.t_ant_k": (245.8, 0.05)},
    "eosat1_margin_statistics.yaml": {"worst_case_db": (20.72, 0.005), "rss_adverse_db": (23.76, 0.005),
                                      "mean_db": (25.06, 0.005), "sigma_db": (0.94, 0.005),
                                      "mean_minus_2sigma_db": (23.18, 0.005), "mean_minus_3sigma_db": (22.25, 0.005),
                                      "mc_p2p275pct_db": (23.25, 0.005), "mc_p0p135pct_db": (22.60, 0.005)},
    "eosat1_data_volume.yaml": {"passes_complete": (103, 0), "passes_per_day": (51.5, 0.01)},
}


def _get(d, path):
    parts = path.split(".")
    i = 0
    while i < len(parts):
        for j in range(len(parts), i, -1):          # keys may contain dots ("5.0", "3.0")
            k = ".".join(parts[i:j])
            if isinstance(d, dict) and k in d:
                d, i = d[k], j
                break
            if isinstance(d, list) and k.isdigit():
                d, i = d[int(k)], j
                break
        else:
            raise KeyError(path)
    return d


@pytest.mark.parametrize("name", sorted(S8_VALUES))
def test_eosat1_examples_reproduce_s8(repo, name):
    res = run_case(EXAMPLES / name)
    assert res.passed, [c for c in res.checks if not c.passed]
    data = res.as_dict()["result"]
    for path, (ref, tol) in S8_VALUES[name].items():
        assert _get(data, path) == pytest.approx(ref, abs=tol), (name, path)
    assert res.rows and all(r.tool == "c2o_sclink" for r in res.rows)
    assert not res.estimates                       # every method used has a passing benchmark


def test_every_example_is_tested():
    assert {p.name for p in EXAMPLES.glob("*.yaml")} == set(S8_VALUES)


def test_cli_run_writes_numbers_and_figure(repo, tmp_path, capsys):
    assert cli.main(["budget", "--input", str(EXAMPLES / "eosat1_downlink_ladder.yaml"), "--format", "json",
                     "--out", str(tmp_path), "--plot"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and d["methods"]["budget"] == "benchmarked"
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "Troll HIGH margin at 5 deg" in text and "c2o_sclink" in text
    assert list(tmp_path.glob("sclink_budget*.png"))
    assert cli.main(["antenna", "--input", str(EXAMPLES / "eosat1_antennas.yaml"), "--out", str(tmp_path),
                     "--plot", "--format", "yaml"]) == 0
    assert list(tmp_path.glob("sclink_patterns*.png"))


def test_failing_check_gives_exit_1(repo, tmp_path):
    p = tmp_path / "b.yaml"
    p.write_text("schema: c2o.sclink.budget/1\nfrom_eosat1: downlink\nelevations: ['5 deg']\n"
                 "checks: {min_margin_db: 30.0}\n", encoding="utf-8")
    assert cli.main(["run", "--input", str(p)]) == 1


def test_generic_case_without_eosat1(tmp_path):
    p = tmp_path / "g.yaml"
    p.write_text(yaml.safe_dump({
        "schema": "c2o.sclink.budget/1", "title": "X-band test",
        "orbit": {"altitude": "550 km", "earth_radius": "6371 km"},
        "link": {"frequency": "8.2 GHz", "tx_power": "2 W", "tx_gain_dbi": 6.0, "tx_loss_db": 1.0,
                 "rx": {"g_t_dbk": 30.0}, "atmosphere": {"model": "constant", "zenith_db": 1.0},
                 "polarization_loss_db": 0.5, "implementation_loss_db": 2.0, "required_ebn0_db": 10.0},
        "tiers": [{"name": "DL", "rate": "10 Mbps", "coding": "CONV"}],
        "elevations": ["10 deg"]}), encoding="utf-8")
    r = run_case(p)
    assert r.data["link"]["eirp_dbw"] == pytest.approx(10 * 0.30103 + 5.0, abs=1e-4)
    assert r.data["margins"][10.0]["link"]["DL"]["margin_db"] == pytest.approx(r.data["design_table"]["margin_db"])
    assert "occupied_bandwidth" in r.data


def test_bad_inputs_refused(tmp_path):
    p = tmp_path / "u.yaml"
    p.write_text("schema: c2o.sclink.budget/1\norbit: {altitude: 513}\nlink: {frequency: '2 GHz', tx_power: '1 W', "
                 "rx: {g_t_dbk: 0}}\ntiers: [{name: A, rate: '1 kbps'}]\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.sclink.budget/1\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.sclink.budget/1\norbit: {altitude: '513 km'}\nlink: {frequency: '2 GHz', "
                 "tx_power: '1 W', rx: {g_t_dbk: 0}, feed: 1}\ntiers: [{name: A, rate: '1 kbps'}]\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.sclink.budget/1\nfrom_eosat1: uplink\n", encoding="utf-8")
    with pytest.raises(CaseError, match="ground_eirp_dbw"):
        run_case(p)


def test_quick_commands(capsys):
    assert cli.main(["range", "--altitude", "513 km", "--elevation", "5 deg", "--frequency", "2200 MHz",
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["slant_range_km"] == pytest.approx(2110.8, abs=0.05) and d["fspl_db"] == pytest.approx(165.79, abs=0.005)
    assert cli.main(["ber", "--target", "1e-5", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["required_ebn0_db"] == pytest.approx(9.59, abs=0.005)
    assert cli.main(["pointing", "--offset", "5 deg", "--hpbw", "10 deg"]) == 0
    assert cli.main(["polloss", "--ar1-db", "inf", "--ar2-db", "0"]) == 0
    assert cli.main(["vswr", "--vswr", "1.5"]) == 0
    assert cli.main(["methods"]) == 0
    assert cli.main(["data"]) == 0
    out = capsys.readouterr().out
    assert "3.0102999" in out and "benchmarked" in out


def test_validate_report(capsys):
    assert cli.main(["validate", "--report", "md"]) == 0
    out = capsys.readouterr().out
    assert out.count("| pass |") == len(list(BENCH.glob("*.yaml")))
    assert "`atm_itu` | ITU-R P.676 gas and P.618 rain loss (SpaceCDF reduced-order functions) | - | engineering estimate" in out
    assert "FAIL" not in out


def test_validation_md_is_current(capsys):
    """VALIDATION.md sections 1 and 2 are the output of the validate command."""
    cli.main(["validate", "--report", "md"])
    out = capsys.readouterr().out
    text = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    strip = lambda s: re.sub(r"\| [-+0-9.e]+( [A-Za-z/0-9]+)? \| ±", "| X | ±", s)
    for line in out.splitlines():
        if line.startswith("| ") and "Computed" not in line:
            assert strip(line) in strip(text), line


def test_french_output_and_catalogue(repo, capsys):
    cli.main(["run", "--input", str(EXAMPLES / "eosat1_downlink_ladder.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Distance oblique" in out and "PIRE" in out and "Marge" in out
    en = yaml.safe_load((PKG / "src/c2o_sclink/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_sclink/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:   # same placeholders in both languages
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k
    used = set()
    for path in (PKG / "src" / "c2o_sclink").glob("*.py"):
        used |= set(re.findall(r"""["'](sclink\.[a-z_.0-9]+)["']""", path.read_text(encoding="utf-8")))
    used = {u for u in used if not u.endswith(".")}
    assert used <= set(en), used - set(en)


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_sclink").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
