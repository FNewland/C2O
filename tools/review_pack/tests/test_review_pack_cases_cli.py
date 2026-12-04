"""Command line: every EOSAT-1 example through the CLI with the exit status its content implies."""
import csv
import io
import json
import shutil

import pytest
import yaml

from review_pack_testutil import BENCH, EXAMPLES, PKG
from c2o_review_pack import cli


def test_build_pdr_example(tmp_path, capsys):
    out = tmp_path / "PDR"
    rc = cli.main(["build", "--input", str(EXAMPLES / "pdr" / "pack_pdr.yaml"), "--out", str(out)])
    assert rc == 1                                    # mass margin negative at PDR (D2 9A), as se_trace reports
    md = capsys.readouterr().out
    assert "**Recommended outcome: GO WITH ACTIONS**" in md
    assert "| mass | d1_table_8_4 | 14.947 kg | 12.00 kg | -2.947 kg | -24.6 % |" in md
    rows = list(csv.reader(io.StringIO((out / "rid_sheet.csv").read_text(encoding="utf-8"))))
    assert rows[0][0] == "RID" and rows[1][0] == "PDR-RID-NEW-01"
    assert json.loads((out / "pack.json").read_text(encoding="utf-8"))["result"]["gates"]["outcome"] == "GO WITH ACTIONS"
    sums = (out / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    assert len(sums) == 5 and all(len(s.split()[0]) == 64 for s in sums)


def test_build_ar_example(capsys):
    rc = cli.main(["build", "--input", str(EXAMPLES / "ar" / "pack_ar.yaml"), "--format", "json"])
    d = json.loads(capsys.readouterr().out)
    assert rc == 1 and d["result"]["gates"]["outcome"] == "NO GO"
    v = d["result"]["vcd"]
    assert (v["due"], v["closed"], len(v["open_due"]), len(v["open_iov"])) == (20, 14, 6, 3)


def test_evm_example(tmp_path, capsys):
    rc = cli.main(["evm", "--input", str(EXAMPLES / "evm_month15.yaml"), "--format", "json", "--out", str(tmp_path),
                   "--plot"])
    d = json.loads(capsys.readouterr().out)
    assert rc == 0 and round(d["result"]["indicators"]["cpi"], 3) == 0.857
    assert round(d["result"]["earned_schedule"]["ieac_t"], 1) == 34.1
    assert "EOSAT-1 Phase B to D (D2 X-11): CPI" in (tmp_path / "NUMBERS.md").read_text(encoding="utf-8")
    assert (tmp_path / "review_pack_evm.png").is_file()


def test_risks_items_gates_commands(capsys):
    assert cli.main(["risks", "--input", str(EXAMPLES / "risks_x09.yaml"), "--review", "PDR"]) == 0
    out = capsys.readouterr().out
    assert "| R-01 | 5 | 4 | 20 | critical | E4 very high |" in out
    assert cli.main(["items", "--input", str(EXAMPLES / "ar" / "items_ar.yaml"), "--review", "AR"]) == 0
    assert "Open at the AR | 6 (major 2)" in capsys.readouterr().out
    assert cli.main(["gates", "--input", str(EXAMPLES / "pdr" / "gates_pdr_d1.yaml")]) == 0
    assert "NOT READY" in capsys.readouterr().out   # auto criteria are open without a pack


def test_run_dispatch(capsys):
    assert cli.main(["run", "--input", str(EXAMPLES / "evm_month15.yaml"), "--format", "yaml"]) == 0
    assert yaml.safe_load(capsys.readouterr().out)["kind"] == "evm"
    assert cli.main(["run", "--input", str(EXAMPLES / "pdr" / "pack_pdr.yaml"), "--format", "json"]) == 1


def test_stamp_and_stale_commands(repo, tmp_path, capsys):
    cfg = tmp_path / "eosat1"
    shutil.copytree(repo / "sim" / "configs" / "eosat1", cfg)
    m = tmp_path / "results.yaml"
    res = tmp_path / "run.json"
    res.write_text('{"exit_status": 0}', encoding="utf-8")
    m.write_text(yaml.safe_dump({"schema": "c2o.review_pack.results/1", "results": [
        {"id": "R1", "file": "run.json", "inputs": ["subsystems/eps.yaml"], "supports": ["SR-PWR-001"]}]}),
        encoding="utf-8")
    assert cli.main(["stamp", "--input", str(m), "--eosat1", str(cfg)]) == 0
    assert cli.main(["stale", "--input", str(m), "--eosat1", str(cfg)]) == 0
    eps = cfg / "subsystems" / "eps.yaml"
    eps.write_text(eps.read_text(encoding="utf-8").replace("capacity_wh:", "capacity_wh: 90.0 #", 1), encoding="utf-8")
    capsys.readouterr()
    assert cli.main(["stale", "--input", str(m), "--eosat1", str(cfg)]) == 1
    assert "| R1 | STALE | subsystems/eps.yaml | SR-PWR-001 |" in capsys.readouterr().out


def test_gates_import_from_spacecdf(repo, tmp_path, capsys):
    rc = cli.main(["gates-import", "--spacecdf", str(repo / "design" / "configs" / "gate_exit_criteria.yaml"),
                   "--review", "AR", "--out", str(tmp_path)])
    doc = yaml.safe_load((tmp_path / "gates_ar.yaml").read_text(encoding="utf-8"))
    assert rc == 0 and doc["review"] == "AR" and [c["id"] for c in doc["criteria"]][:2] == ["AR-RR-01", "AR-RR-02"]
    assert all(c["priority"] == "must" for c in doc["criteria"])
    assert cli.main(["gates", "--input", str(tmp_path / "gates_ar.yaml")]) == 0


def test_validate_and_listing_commands(tmp_path, capsys):
    assert cli.main(["validate"]) == 0
    table = capsys.readouterr().out
    assert table.count("| pass |") == len(list(BENCH.glob("*.yaml"))) and "FAIL" not in table
    assert cli.main(["reviews"]) == 0 and "| PDR | Preliminary design review |" in capsys.readouterr().out
    assert cli.main(["schemes"]) == 0 and "ecss_m_st_80c_example" in capsys.readouterr().out
    assert cli.main(["schemes", "d1_5x5"]) == 0 and "min_score: 16" in capsys.readouterr().out
    assert cli.main(["rid-sheet", "--input", str(EXAMPLES / "pdr" / "pack_pdr.yaml"), "--lang", "fr"]) == 0
    assert capsys.readouterr().out.startswith("RID,Revue,Émetteur,")


def test_french_pack(capsys):
    cli.main(["build", "--input", str(EXAMPLES / "pdr" / "pack_pdr.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "**Décision recommandée : GO AVEC ACTIONS**" in out and "| R-01 |" in out and "critique" in out
    assert "Revue de conception préliminaire" in out and "marge mass/d1_table_8_4 à la PDR" in out


def test_french_catalogue_is_complete():
    en = yaml.safe_load((PKG / "src" / "c2o_review_pack" / "i18n" / "en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src" / "c2o_review_pack" / "i18n" / "fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    import re
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k


def test_data_manifest_hashes():
    import hashlib
    data = PKG / "src" / "c2o_review_pack" / "data"
    man = yaml.safe_load((data / "MANIFEST.yaml").read_text(encoding="utf-8"))
    listed = {f["file"] for f in man["files"]}
    assert listed == {p.relative_to(data).as_posix() for p in data.rglob("*.yaml") if p.name != "MANIFEST.yaml"}
    for f in man["files"]:
        assert hashlib.sha256((data / f["file"]).read_bytes()).hexdigest() == f["sha256"], f["file"]


def test_bad_input_is_refused(tmp_path):
    p = tmp_path / "x.yaml"
    p.write_text("schema: c2o.other/1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="not a review_pack input"):
        cli.main(["run", "--input", str(p)])
