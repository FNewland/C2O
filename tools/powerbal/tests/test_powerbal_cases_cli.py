"""Case files, CLI, examples, validation report, French, licence boundary, SpaceCDF limiting case."""
import json
import math
import re

import pytest

from powerbal_testsupport import BENCH, EXAMPLES, PKG
from c2o_powerbal import cli
from c2o_powerbal.cases import CaseError, run_case

EOS = sorted((EXAMPLES / "eosat1").glob("*.yaml"))


@pytest.mark.parametrize("path", EOS + [EXAMPLES / "d1_eosat3u_sizing.yaml"], ids=lambda p: p.stem)
def test_examples_reproduce_their_sources(path, repo):
    res = run_case(path)
    assert res.passed, [c for c in res.checks if not c.passed]
    assert any("reproduces" in c.name for c in res.checks)


def test_cli_writes_numbers_and_plot(tmp_path, repo, capsys):
    assert cli.main(["balance", "--input", str(EXAMPLES / "eosat1" / "eosat1_balance.yaml"),
                     "--out", str(tmp_path), "--plot", "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["passed"] and d["methods"]["soc_stepping"] == "benchmarked"
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "energy margin per orbit" in text and "c2o_powerbal" in text
    assert list(tmp_path.glob("*.png"))


def test_failing_margin_exits_1(tmp_path, repo):
    p = tmp_path / "b.yaml"
    p.write_text("schema: c2o.powerbal.balance/1\nsource: eosat1\nloads: {orbit_average: \"44 W\"}\n"
                 "checks: {min_margin_ratio: 1.10}\n", encoding="utf-8")
    assert cli.main(["run", "--input", str(p)]) == 1


def test_generic_case_without_eosat1(tmp_path):
    p = tmp_path / "a.yaml"
    p.write_text("""schema: c2o.powerbal.array/1
loss_stack: {cell_efficiency: 0.30, inherent_degradation: 0.9, mppt_efficiency: 0.97}
geometry: {faces: {pz: "0.05 m2"}, wing_py: "0.06 m2", wing_my: "0.06 m2", wing_law: track}
orbit: {alt: "550 km", points: [{name: b0, beta: "0 deg", f_ecl: auto}, {name: b60, beta: "60 deg", f_ecl: auto}]}
""", encoding="utf-8")
    r = run_case(p)
    k = 1361 * 0.30 * 0.9 * 0.97
    f0 = r.data["components"]
    assert r.data["values"]["K_BOL_W_m2"] == pytest.approx(k)
    from c2o_core.orbit import eclipse_fraction
    assert f0["BOL_b0"]["wings"] == pytest.approx(k * 0.12 * (1 - eclipse_fraction(550e3, 0.0)))
    assert f0["BOL_b60"]["wings"] == pytest.approx(k * 0.12 * 0.5 * (1 - eclipse_fraction(550e3, math.radians(60))))


def test_bare_number_and_unknown_keys_refused(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("schema: c2o.powerbal.battery/1\nbattery: {capacity: 100, soc_0_v: 24, soc_100_v: 33.6}\n"
                 "profile: {segments: [{duration: \"1 h\", power: \"-10 W\"}]}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(p)
    p.write_text("schema: c2o.powerbal.array/1\nloss_stack: {cell_efficiency: 0.3, colour: blue}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.powerbal.array/1\nlosses: {}\n", encoding="utf-8")
    with pytest.raises(Exception, match="unknown keys"):
        run_case(p)
    p.write_text("schema: c2o.powerbal.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError):
        run_case(p)


def test_eosat1_reference_in_a_case(tmp_path, repo):
    p = tmp_path / "r.yaml"
    p.write_text("schema: c2o.powerbal.battery/1\n"
                 "battery: {capacity: {eosat1: \"subsystems/eps.yaml:battery.capacity_wh\"}, soc_0_v: \"24 V\", "
                 "soc_100_v: \"33.6 V\", soc_start: 1.0}\n"
                 "profile: {segments: [{duration: \"30 min\", power: \"-20 W\"}]}\n", encoding="utf-8")
    r = run_case(p)
    assert r.data["values"]["soc_end"] == pytest.approx(1 - 10 / 100)


def test_quick_commands(capsys):
    assert cli.main(["d1chain", "--p-sun", "13.5 W", "--p-ecl", "4.5 W", "--t-sun", "58.8 min",
                     "--t-ecl", "35.8 min", "--theta", "23 deg"]) == 0
    assert "p_bol_w: 21.449" in capsys.readouterr().out
    assert cli.main(["battsize", "--p-ecl", "4.5 W", "--t-ecl", "35.8 min", "--dod", "0.25", "--eta-dis", "0.95"]) == 0
    assert "11.30" in capsys.readouterr().out
    assert cli.main(["data"]) == 0


def test_validate_report(capsys):
    assert cli.main(["validate", "--report", "md"]) == 0
    out = capsys.readouterr().out
    assert out.count("| pass |") == len(list(BENCH.glob("*.yaml")))
    assert "`remaining_factor` | remaining factor from the JPL fits | - | engineering estimate" in out
    assert "FAIL" not in out


def test_validation_md_is_current(capsys):
    """VALIDATION.md section 1 is the output of the validate command."""
    cli.main(["validate", "--report", "md"])
    out = capsys.readouterr().out
    text = (PKG / "VALIDATION.md").read_text(encoding="utf-8")
    strip = lambda s: re.sub(r"\| [-+0-9.e]+( [A-Za-z/0-9]+)? \| ±", "| X | ±", s)
    for line in out.splitlines():
        if line.startswith("| ") and "Computed" not in line:
            assert strip(line) in strip(text), line


def test_french_output_and_catalogue(capsys, repo):
    cli.main(["sizing", "--input", str(EXAMPLES / "eosat1" / "eosat1_sizing.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Dimensionnement de la batterie" in out and "reproduit" in out
    import yaml
    en = yaml.safe_load((PKG / "src/c2o_powerbal/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_powerbal/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:   # same placeholders in both languages
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_powerbal").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_spacecdf_phase_a_limiting_case(repo):
    """TOOL_MAP section 0: the Phase B tool at SpaceCDF's Phase A limiting case gives SpaceCDF's answer.
    No payload, no heater: SpaceCDF's battery is P t_e / DoD and its array carries
    P + 1.2 x recharge at the round-trip efficiency 0.90, on flux x eta x 0.98 x 0.90 x (1-d)^n."""
    pytest.importorskip("spacecdf_common")
    from spacecdf_common.physics.power import compute_power_budget
    from c2o_powerbal import sizing as S
    T, fe, P = 5669.3, 0.37, 25.0
    r = compute_power_budget(fe, 1 - fe, T, 3.0, platform_power_w=P, payload_power_w=0.0,
                             heater_power_eclipse_w=0.0, cell_efficiency=0.295, battery_max_dod=0.30)
    assert S.battery_energy(P, fe * T, 0.30) / 3600 == pytest.approx(r.battery_capacity_wh, rel=1e-12)
    assert S.cycles_per_year(T) * 3 == pytest.approx(r.num_eclipse_cycles, rel=1e-12)
    p_eol = S.array_power_eol(P, P, (1 - fe) * T, fe * T, 1.0, 0.90 / 1.2)
    area = S.array_area(S.array_power_bol(p_eol, 0.975 ** 3), 0.295, 0.0, 0.98 * 0.90)
    assert area == pytest.approx(r.sa_area_m2, rel=1e-12)
