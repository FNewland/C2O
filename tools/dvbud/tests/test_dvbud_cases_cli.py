"""Case files, CLI, French catalogue, benchmarks, data manifest, licence boundary."""
import hashlib
import json
import re

import pytest
import yaml

from dvbud_testutil import BENCH, EXAMPLES, PKG
from c2o_core import bench
from c2o_dvbud import cli
from c2o_dvbud.cases import CaseError, run_case

SRC = PKG / "src" / "c2o_dvbud"


@pytest.mark.parametrize("path", sorted(BENCH.glob("*.yaml")), ids=lambda p: p.stem)
def test_benchmark_file(path):
    r = bench.Benchmark.from_yaml(path).run()
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"
    assert r.case.citation and r.case.date_checked
    if r.case.status == "V":
        assert r.case.url.startswith("https://")


def test_budget_cli_json_and_numbers(tmp_path, capsys, repo):
    rc = cli.main(["budget", "--input", str(EXAMPLES / "eosat1_budget.yaml"), "--format", "json",
                   "--out", str(tmp_path), "--plot"])
    assert rc == 0
    d = json.loads(capsys.readouterr().out)
    # iodine baseline: impulsive lines + eccentricity at its arc efficiency (the
    # disposal arc loss is reported in the propellant check)
    assert d["passed"] and round(d["result"]["total_m_s"], 2) == 64.28
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "dv total with margins" in text and "c2o_dvbud" in text and "engineering estimate" in text
    assert (tmp_path / "budget_result.json").is_file() and (tmp_path / "dvbud_budget.png").is_file()


def test_budget_fails_when_margin_negative(tmp_path, repo):
    doc = yaml.safe_load((EXAMPLES / "eosat1_budget.yaml").read_text(encoding="utf-8"))
    doc["checks"]["min_margin_m_s"] = "400 m/s"        # more than the iodine load can give
    p = tmp_path / "b.yaml"
    p.write_text(yaml.safe_dump(doc), encoding="utf-8")
    res = run_case(p)
    assert not res.passed
    assert cli.main(["run", "--input", str(p)]) == 1


def test_french_output(capsys, repo):
    cli.main(["budget", "--input", str(EXAMPLES / "eosat1_budget.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Lignes du bilan" in out and "estimation d'ingénierie" in out
    assert "Sous-total déterministe" in out


def test_french_catalogue_complete():
    en = yaml.safe_load((SRC / "i18n" / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((SRC / "i18n" / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:   # same placeholders
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k
    # every key used in the code exists
    used = set()
    for path in SRC.glob("*.py"):
        used |= {f"dvbud.{m}" for m in re.findall(r'M_\("([\w.]+)"', path.read_text(encoding="utf-8"))}
    assert used <= set(en), used - set(en)


def test_quick_commands(capsys):
    assert cli.main(["rocket", "--m0", "12.4 kg", "--isp", "208", "--dv", "34.32 m/s", "--thrust", "0.33 N",
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["propellant_kg"] == pytest.approx(0.2069, abs=1e-4)
    assert cli.main(["rocket", "--m0", "12.4 kg", "--isp", "208", "--mp", "0.4 kg", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["dv_m_s"] == pytest.approx(66.88, abs=0.005)
    assert cli.main(["perigee", "--alt", "513 km", "--perigee", "390 km", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["dv_m_s"] == pytest.approx(34.32, abs=0.005)
    assert cli.main(["hohmann", "--from", "513 km", "--to", "390 km", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["dv_total_m_s"] == pytest.approx(68.8, abs=0.05)
    assert cli.main(["lifetime", "--alt", "513 km", "--B", "77.9", "--scale", "solar_minimum",
                     "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["lifetime_yr"] == pytest.approx(14.15, abs=0.005)


def test_validate_command(capsys):
    assert cli.main(["validate"]) == 0
    assert "| pass |" in capsys.readouterr().out


def test_unknown_key_and_bare_number_refused(tmp_path):
    p = tmp_path / "a.yaml"
    p.write_text("schema: c2o.dvbud.budget/1\npropulsion: {sc_dry_mass_kg: 12}\ncolour: blue\n", encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
    q = tmp_path / "b.yaml"
    q.write_text("schema: c2o.dvbud.disposal/1\norbit: {altitude: 513}\n"
                 "spacecraft: {ballistic_coefficient_kg_m2: 77.9}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="give a unit"):
        run_case(q)
    r = tmp_path / "c.yaml"
    r.write_text("schema: c2o.dvbud.thermal/1\n", encoding="utf-8")
    with pytest.raises(CaseError, match="not a dvbud case"):
        run_case(r)


def test_case_with_explicit_propulsion_and_lines(tmp_path):
    """A non-EOSAT-1 system in the prop.yaml key convention, every line kind, no config needed."""
    p = tmp_path / "x.yaml"
    p.write_text("""schema: c2o.dvbud.budget/1
propulsion: {sc_dry_mass_kg: 20, propellant_mass_kg: 2.0, propellant_density_kg_m3: 1000,
  tank_volume_cm3: 3000, tank_pressure_bol_bar: 20, tank_pressure_eol_bar: 6.67,
  isp_bol_s: 220, isp_eol_s: 200, thrust_bol_n: 1.0}
orbit: {altitude: "600 km", period: "96.7 min"}
drag: {rho: "1.45e-13 kg/m3", mass: "21 kg", cd: 2.2, area: "0.1 m2"}
lines:
  - {name: drag, kind: drag_makeup, years: "3 yr"}
  - {name: raise, kind: sma_change, da: "2 km"}
  - {name: transfer, kind: hohmann, target_altitude: "620 km"}
  - {name: plane, kind: plane_change, di: "0.1 deg"}
  - {name: cam, kind: cam, separation: "1 km", after: 2, events: 4}
  - {name: disposal, kind: perigee_lowering, perigee: "250 km", burns: 3, margin_inline: false}
margins: [{name: m, pct: 10, base: subtotal}]
""", encoding="utf-8")
    res = run_case(p)
    d = res.data
    assert d["total_m_s"] == pytest.approx(1.1 * d["subtotal_m_s"])
    assert len(d["lines"]) == 6 and res.passed
    assert any(l["method_status"] == "engineering estimate" for l in d["lines"])   # cam
    assert "dvbud.note.cam_estimate" in res.notes


def test_data_manifest_sha():
    man = yaml.safe_load((SRC / "data" / "MANIFEST.yaml").read_text(encoding="utf-8"))
    for name, e in man["tables"].items():
        data = (SRC / "data" / e["file"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == e["sha256"], name


def test_no_gpl_imports_and_no_network():
    for path in SRC.glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path
        assert not re.search(r"^\s*(from|import)\s+(urllib|requests|http|socket)", text, re.M), path
