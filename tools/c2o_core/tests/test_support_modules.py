"""margins, numbers, bench, plotting, i18n, external, data, casefile, cli."""
import math
import sys
from pathlib import Path

import pytest

from c2o_core import bench, casefile, cli, data, external, i18n, margins, numbers, plotting

PKG = Path(__file__).resolve().parents[1]


# --- margins -------------------------------------------------------------------
def test_mos():
    assert margins.mos(300e6, 100e6, fos=1.25) == pytest.approx(1.4)
    assert margins.mos(125.0, 100.0, 1.25) == pytest.approx(0.0)
    assert margins.mos(100.0, 0.0) == math.inf
    with pytest.raises(ValueError):
        margins.mos(1.0, 1.0, 0.0)


def test_budget_margins():
    assert margins.margin_pct(45.1, 28.8) == pytest.approx(56.6, abs=0.1)
    assert margins.ratio(45.1, 28.8) == pytest.approx(1.57, abs=0.005)
    assert margins.margin_vs_allocation(12.0, 10.0, 0.10) == pytest.approx(1 / 12)


def test_margin_policy():
    pol = margins.MarginPolicy.from_yaml(PKG / "examples" / "margin_policy.example.yaml")
    chk = pol.check("mass", "B", "modified", allocation=12.0, cbe=9.0)
    assert chk.contingency == 0.10 and chk.required == 0.20
    assert chk.margin == pytest.approx((12 - 9.9) / 12)
    assert not chk.passed            # 17.5 % < 20 %
    assert pol.check("mass", "B", "off_the_shelf", 12.0, 9.0).passed
    with pytest.raises(KeyError):
        pol.contingency("power", "modified")


# --- numbers -------------------------------------------------------------------
def test_numbers_md(tmp_path):
    sha = numbers.inputs_sha({"alt_m": 513e3, "beta": 0.0})
    assert sha == numbers.inputs_sha({"beta": 0.0, "alt_m": 513e3}) and len(sha) == 64
    rows = [numbers.NumberRow(0.376402, "-", "Eclipse fraction, beta 0", "c2o_core", "0.1.0",
                              sha, "closed form = numerical (2e-5)", when="2026-12-01"),
            numbers.NumberRow(0.85, "-", "Inherent degradation", "c2o_core", "0.1.0", sha, "",
                              kind="assumed", basis="[ASSUMPTION: eps.yaml value]",
                              when="2026-12-01")]
    p = numbers.write_numbers_md(rows, tmp_path / "NUMBERS.md", title="Numbers")
    numbers.write_numbers_md(rows[:1], p, append=True)
    text = p.read_text()
    assert text.count("| Label |") == 1 and text.count("Eclipse fraction") == 2
    assert "[ASSUMPTION: eps.yaml value]" in text and sha[:12] in text
    with pytest.raises(ValueError):
        numbers.NumberRow(1, "", "x", "t", "v", sha, "", kind="assumed")
    with pytest.raises(ValueError):
        numbers.NumberRow(1, "", "x", "t", "v", sha, "", kind="guessed")


# --- bench ----------------------------------------------------------------------
def test_benchmarks_all_pass():
    cases = bench.load_dir(PKG / "benchmarks")
    assert len(cases) >= 4
    results = bench.run(cases)
    assert all(r.passed for r in results), [(r.case.id, r.value) for r in results]
    md = bench.report(results, "md")
    assert md.count("| pass |") == len(results)
    assert "\\|beta\\|" in md                 # pipes in titles are escaped
    assert '"passed": true' in bench.report(results, "json")


def test_bench_detects_failure():
    b = bench.Benchmark.from_dict({
        "schema": "c2o.benchmark/1", "id": "x", "title": "x", "method": "c2o_core.margins:ratio",
        "inputs": {"capability": 4.0, "demand": 2.0}, "expected": 2.5, "tolerance": {"rel": 0.01},
        "citation": "test"})
    r = b.run()
    assert r.value == 2.0 and not r.passed
    with pytest.raises(ValueError):
        bench.Benchmark.from_dict({"schema": "c2o.benchmark/1", "id": "y", "bogus": 1})


# --- plotting -------------------------------------------------------------------
def test_plotting_style_and_save(tmp_path, repo):
    import matplotlib.pyplot as plt
    family = plotting.apply_style()
    fonts = repo / "design/docs/assets/fonts"
    expected = "Montserrat" if list(fonts.glob("Montserrat-*.ttf")) else "DejaVu Sans"
    assert family == expected
    fig, ax = plt.subplots()
    ax.plot([0, 1], [0, 1])
    ax.set_xlabel(plotting.label("axis.beta_deg", "fr"))
    name = plotting.figure_name("S2", 3, 1, "beta_year")
    out = plotting.save(fig, name, tmp_path, lang="fr")
    assert out.name == "fig_S2_03_1_beta_year_fr.png" and out.stat().st_size > 1000
    img = plt.imread(out)
    assert img[0, 0, :3].min() > 0.99          # white background
    with pytest.raises(ValueError):
        plotting.figure_name("S2", 3, 1, "Bad Slug")


def test_plotting_falls_back_to_dejavu(monkeypatch, tmp_path):
    monkeypatch.setenv("C2O_FONT_DIR", str(tmp_path))     # empty dir: no Montserrat
    assert plotting.apply_style() == "DejaVu Sans"


# --- i18n -----------------------------------------------------------------------
def test_i18n(tmp_path):
    assert i18n.t("bench.pass", "en") == "pass"
    assert i18n.t("bench.pass", "fr") == "conforme"
    assert "62.0" in i18n.t("margin.pass", "fr", margin=62.0, required=20.0)
    assert i18n.t("cli.data.ok", "fr", name="x") == "x : somme de contrôle correcte"
    # English fallback, shown with a catalogue that has no French entry (the core's own
    # catalogue has been complete in French since 2026-12-15)
    (tmp_path / "en.yaml").write_text('test.only_en: "{name}: English only"\n', encoding="utf-8")
    i18n.register(tmp_path)
    try:
        assert i18n.t("test.only_en", "fr", name="x") == "x: English only"
        st = i18n.status()
        assert "test.only_en" in st["fr"]["missing"] and st["fr"]["fallbacks_used"] >= 1
        assert st["en"]["missing"] == []
    finally:
        i18n._dirs.remove(tmp_path)
        i18n._cache = None
    with pytest.raises(KeyError):
        i18n.t("no.such.key")
    with pytest.raises(ValueError):
        i18n.t("bench.pass", "de")


# --- external -------------------------------------------------------------------
def test_run_external(tmp_path):
    script = "import pathlib; t = pathlib.Path('in.txt').read_text(); " \
             "pathlib.Path('out.txt').write_text(t.upper()); print('done')"
    r = external.run_external([sys.executable, "-c", script], {"in.txt": "eosat"},
                              workdir=tmp_path / "w")
    assert r.ok and r.stdout.strip() == "done"
    assert (r.files["out.txt"]).read_text() == "EOSAT"
    assert r.version.startswith("Python") and r.provenance()["returncode"] == 0
    with pytest.raises(TypeError):
        external.run_external("echo hi")
    with pytest.raises(external.ExternalProgramNotFound):
        external.run_external(["no-such-program-c2o"])
    with pytest.raises(ValueError):
        external.run_external([sys.executable, "-c", "pass"], {"../x": "y"}, workdir=tmp_path / "z")


# --- data -----------------------------------------------------------------------
def test_data_tables(monkeypatch):
    res = data.verify_all()   # igrf14 added 2026-12-04
    assert res["eclipse_cylindrical_beta0"] is True and all(res.values())
    t = data.table("eclipse_cylindrical_beta0")
    assert t.shape == (15, 3) and data.columns("eclipse_cylindrical_beta0")[0] == "alt_km"
    from c2o_core import orbit
    row = t[t[:, 0] == 500][0]
    assert row[1] == pytest.approx(orbit.eclipse_fraction(500e3, 0.0), abs=1e-6)
    real = data.entry

    def bad(name):
        e = dict(real(name))
        e["sha256"] = "0" * 64
        return e
    monkeypatch.setattr(data, "entry", bad)
    with pytest.raises(data.ChecksumError):
        data.table("eclipse_cylindrical_beta0")


# --- casefile -------------------------------------------------------------------
def test_casefile(tmp_path, cfg):
    p = tmp_path / "case.yaml"
    p.write_text("schema: c2o.demo.case/1\n"
                 "alt: 513 km\n"
                 "mass: {eosat1: aocs.mass_properties.mass_kg}\n"
                 "isp: {eosat1: 'subsystems/prop.yaml:isp_s'}\n")
    c = casefile.load_case(p, "c2o.demo.case/1", allowed={"alt", "mass", "isp"},
                           dims={"alt": "length"}, eosat1=cfg)
    assert c["alt"] == 513000.0 and c["mass"] == 12.0 and c["isp"] == 1165.0
    assert "aocs.yaml" in c["_provenance"]["mass"]
    with pytest.raises(casefile.CaseError):
        casefile.load_case(p, "c2o.demo.case/2")
    with pytest.raises(casefile.CaseError):
        casefile.load_case(p, "c2o.demo.case/1", allowed={"alt"})
    assert "| alt |" in casefile.dump_result({"alt": 1}, "md")


# --- cli ------------------------------------------------------------------------
def test_cli(capsys, repo):
    root = str(repo / "sim/configs/eosat1")
    assert cli.main(["eosat1", "get", "orbit.yaml:altitude_km", "--eosat1", root]) == 0
    assert "513000.0" in capsys.readouterr().out
    assert cli.main(["eosat1", "check", "--eosat1", root]) == 0
    assert cli.main(["--format", "json", "orbit", "eclipse", "--alt", "513 km"]) == 0
    assert '"fraction": 0.376' in capsys.readouterr().out
    assert cli.main(["validate"]) == 0
    assert cli.main(["data", "verify"]) == 0
    assert cli.main(["i18n", "status"]) == 0
    assert cli.main(["constants"]) == 0
