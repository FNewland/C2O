import json
import re

import pytest

from orbenv_testutil import BENCH, EXAMPLES, PKG
from c2o_orbenv import cli
from c2o_orbenv.cases import CaseError, run_case
from c2o_orbenv.validation import run_all


def test_all_examples_run(repo):
    for name in ("eosat1_density", "eosat1_lifetime_cira"):
        assert cli.main(["run", "--input", str(EXAMPLES / f"{name}.yaml")]) == 0


def test_out_dir_and_numbers(repo, tmp_path, capsys):
    assert cli.main(["density", "--input", str(EXAMPLES / "eosat1_density.yaml"), "--out", str(tmp_path),
                     "--plot", "--format", "json"]) == 0
    assert (tmp_path / "density_result.json").is_file()
    text = (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert "| rho table h=513 km F10.7=140 |" in text
    assert list(tmp_path.glob("*.png"))
    out = capsys.readouterr().out
    assert json.loads(out)["passed"] is True


def test_failing_limit_gives_exit_1(repo, tmp_path):
    case = (EXAMPLES / "eosat1_lifetime_cira.yaml").read_text(encoding="utf-8")
    case += 'checks: {max_lifetime: "4 yr"}\n'
    p = tmp_path / "c.yaml"
    p.write_text(case, encoding="utf-8")
    assert cli.main(["lifetime", "--input", str(p)]) == 1


def test_unknown_key_and_unitless_refused(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("schema: c2o.orbenv.lifetime/1\nh0: [513]\nballistic_coefficients_kg_m2: [77.9]\n", encoding="utf-8")
    with pytest.raises(CaseError):
        run_case(p)
    p.write_text("schema: c2o.orbenv.lifetime/1\nh0: ['513 km']\nballistic_coefficients_kg_m2: [77.9]\nbogus: 1\n",
                 encoding="utf-8")
    with pytest.raises(Exception):
        run_case(p)
    p.write_text("schema: c2o.orbenv.nothing/1\n", encoding="utf-8")
    with pytest.raises(CaseError):
        run_case(p)


def test_quick_commands(capsys):
    assert cli.main(["rho", "--h", "513 km", "--f107", "140"]) == 0
    assert "5.53" in capsys.readouterr().out
    assert cli.main(["flux", "--n", "1.6e13", "--v", "7685 m/s", "--temp", "1022 K", "--angle", "90 deg"]) == 0
    assert "ratio_to_nV: 0.037" in capsys.readouterr().out
    assert cli.main(["life", "--h0", "513 km", "--b", "77.9", "--f107", "140", "--r-ref", "6366.1 km"]) == 0
    assert "lifetime_yr: 5.284" in capsys.readouterr().out
    assert cli.main(["yields", "--set", "misse2"]) == 0
    assert cli.main(["data", "verify"]) == 0
    assert cli.main(["data", "list"]) == 0


def test_french_output(repo, capsys):
    cli.main(["run", "--input", str(EXAMPLES / "eosat1_lifetime_cira.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Durée de vie orbitale" in out and "Estimation d'ingénierie" in out


def test_french_catalogue_complete():
    import yaml
    en = yaml.safe_load((PKG / "src" / "c2o_orbenv" / "i18n" / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src" / "c2o_orbenv" / "i18n" / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_benchmarks_pass():
    res = run_all(BENCH)
    assert len(res) >= 13
    assert all(o.passed for o in res if o.ran), [(o.case.id, o.value) for o in res if o.ran and not o.passed]
    published = {o.case.id for o in res if o.case.status == "V"}
    # at least one published (V) case per method family
    for prefix in ("pymsis-", "bourassa-", "misse2-", "canx7-"):
        assert any(i.startswith(prefix) for i in published), prefix


def test_benchmark_files_cite_sources():
    import yaml
    for p in BENCH.glob("*.yaml"):
        d = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert d["citation"] and d["date_checked"], p
        if d["status"] == "V":
            assert d["url"].startswith("https://"), p


def test_validate_command(repo, capsys):
    assert cli.main(["validate", "--report", "json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    assert all(r["passed"] for r in doc["d3"])


def test_no_gpl_imports():
    for path in (PKG / "src" / "c2o_orbenv").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+smo_", text, re.M), path


def test_no_network_imports():
    for path in (PKG / "src" / "c2o_orbenv").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(urllib|requests|http|socket)", text, re.M), path
