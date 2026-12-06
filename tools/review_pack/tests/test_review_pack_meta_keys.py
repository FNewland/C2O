"""A case downloaded from the tools host or a worked example carries the provenance keys
``context`` and ``seeded_from`` (TOOLS_WEB section 11); the command line runs it as it is."""
import shutil

import pytest
import yaml

from c2o_review_pack import cli

EX = __import__("pathlib").Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def _exit(path, out):
    try:
        return cli.main(["run", "--input", str(path), "--out", str(out)])
    except SystemExit as exc:          # argparse or a tool that exits
        return exc.code


def _absolute(v, base):
    """The pack names files relative to its folder; point them at the repository copies."""
    if isinstance(v, dict):
        return {k: _absolute(x, base) for k, x in v.items()}
    if isinstance(v, list):
        return [_absolute(x, base) for x in v]
    if isinstance(v, str) and v.endswith(".yaml") and (base / v).is_file():
        return str((base / v).resolve())
    return v


@pytest.mark.parametrize("name", ['ar/pack_ar.yaml'])
def test_provenance_keys_are_ignored(name, tmp_path):
    shutil.copytree(EX, tmp_path / "ex")
    plain = _exit(EX / name, tmp_path / "o1")
    p = tmp_path / "ex" / name
    doc = _absolute(yaml.safe_load(p.read_text(encoding="utf-8")), (EX / name).parent)
    doc["context"] = {"phase": "B", "element": "1000 Space segment"}
    doc["seeded_from"] = [{"tool": "orbenv", "case": "x.yaml", "output": "rho", "value": 1.0, "into": "rho"}]
    p.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    assert _exit(p, tmp_path / "o2") == plain
