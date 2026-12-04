import ast
import json
import re
from pathlib import Path

import pytest
import yaml

from c2o_fpga_flow import cli
from c2o_fpga_flow.cases import CaseError, run_case
from fpga_flow_testutil import BENCH, EXAMPLES, PKG

SRC = PKG / "src" / "c2o_fpga_flow"


def _case(tmp_path, text: str) -> Path:
    p = tmp_path / "case.yaml"
    p.write_text(text, encoding="utf-8")
    return p


def test_schema_and_unknown_keys(tmp_path):
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.fpga_flow.nothing/1\n"))
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.fpga_flow.tmr/1\nmodule_rate: 2000 FIT\nmission: 3 yr\nfoo: 1\n"))
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.fpga_flow.tmr/1\nmodule_rate: 2000 FIT\nmission: 3 yr\n"
                                 "register: {upset_rate_per_bit: 1 /day, clock: 80 MHz, extra: 1}\n"))


def test_bare_numbers_refused(tmp_path):
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.fpga_flow.tmr/1\nmodule_rate: 5.5e-13\nmission: 3 yr\n"))
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.fpga_flow.tmr/1\nmodule_rate: 2000 FIT\nmission: 3\n"))


def test_seu_cross_section_route(tmp_path):
    p = _case(tmp_path, """schema: c2o.fpga_flow.seu/1
config_bits: 1.0e+8
essential_fraction: 0.1
upset_rates:
  beam: {cross_section: "1e-14 cm2", flux: "1 /cm2/s"}
life: "1 yr"
scrub_periods: ["60 s"]
""")
    r = run_case(p)
    assert r.data["rates"]["beam"]["lambda_bit_per_day"] == pytest.approx(1e-14 * 86400)
    assert "engineering estimate" in r.labels


@pytest.mark.parametrize("name", ["eosat1_seu_ch11.yaml", "eosat1_edac_ch08.yaml", "eosat1_tmr_ch08.yaml",
                                  "eosat1_campaign_ch11.yaml"])
def test_cli_cases_and_numbers(tmp_path, name, capsys):
    code = cli.main(["run", "--input", str(EXAMPLES / name), "--out", str(tmp_path), "--format", "json"])
    assert code == 0
    out = json.loads(capsys.readouterr().out)
    assert out["passed"] and out["tool"] == "c2o_fpga_flow"
    nm = (tmp_path / "NUMBERS.md").read_text()
    assert nm.startswith("| Label | Value |") and "c2o_fpga_flow" in nm


def test_cli_wrong_command_for_schema(capsys):
    with pytest.raises(SystemExit):
        cli.main(["tmr", "--input", str(EXAMPLES / "eosat1_seu_ch11.yaml")])


def test_cli_french_and_plot(tmp_path, capsys):
    assert cli.main(["seu", "--input", str(EXAMPLES / "eosat1_seu_ch11.yaml"), "--lang", "fr",
                     "--out", str(tmp_path), "--plot"]) == 0
    out = capsys.readouterr().out
    assert "estimation d'ingénierie" in out and "Vérifications" in out and "période de nettoyage" in out
    assert list(tmp_path.glob("*.png"))


def test_cli_secded_and_tools(capsys):
    assert cli.main(["secded", "--word", "0x0801C000"]) == 0
    assert "0x0500710012" in capsys.readouterr().out
    assert cli.main(["tools", "--format", "json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert {r["program"] for r in rows} >= {"yosys", "nextpnr-ice40", "ghdl", "verilator", "iverilog"}


def test_validate_runs_every_benchmark(capsys):
    code = cli.main(["validate", "--report", "md"])
    out = capsys.readouterr().out
    assert code == 0, out
    assert out.count("\n| ") >= len(list(BENCH.glob("*.yaml")))
    assert "| FAIL |" not in out.split("## 2.")[0]


def test_every_benchmark_has_citation_and_status():
    for p in BENCH.glob("*.yaml"):
        b = yaml.safe_load(p.read_text())
        assert b["citation"] and b["status"] in ("V", "C", "closed form", "consistency"), p.name
        if b["status"] == "V":
            assert b["url"].startswith("https://"), p.name


def test_i18n_catalogues_complete_and_used_keys_exist():
    en = yaml.safe_load((SRC / "i18n" / "en.yaml").read_text())
    fr = yaml.safe_load((SRC / "i18n" / "fr.yaml").read_text())
    assert set(en) == set(fr)
    used = set()
    for f in SRC.glob("*.py"):
        txt = f.read_text()
        used |= set(re.findall(r'\bT\("([a-zA-Z0-9_.]+)"', txt))
        used |= set(re.findall(r'_t\("([a-zA-Z0-9_.]+)"', txt))
        used |= set(re.findall(r'_tr\(None\)\("([a-zA-Z0-9_.]+)"', txt))
    missing = {k for k in used if f"fpga_flow.{k}" not in en}
    assert not missing
    for k in en:   # placeholders agree between the languages
        assert set(re.findall(r"{(\w+)", en[k])) == set(re.findall(r"{(\w+)", fr[k])), k


def test_data_manifest_checksums():
    from c2o_fpga_flow.data import load_yaml, manifest, sha256_file, DATA_DIR
    for entry in manifest().values():
        assert sha256_file(DATA_DIR / entry["file"]) == entry["sha256"]
    assert load_yaml("devices.yaml")["devices"]["up5k"]["logic_cells"] == 5280


def test_licence_boundary():
    """No module imports sim/ code or a GPL/LGPL program in-process (TOOL_MAP principle 8)."""
    banned = ("smo_", "cocotb", "pyverilator", "ghdl", "verilator")
    for f in SRC.rglob("*.py"):
        tree = ast.parse(f.read_text())
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            for n in names:
                assert not n.startswith(banned), f"{f.name} imports {n}"
