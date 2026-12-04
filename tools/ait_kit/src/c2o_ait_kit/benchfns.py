"""Functions the benchmark files in ``benchmarks/`` call (``method: c2o_ait_kit.benchfns:<name>``).

Each returns one number, so ``c2o_core.bench`` can compare it with the published
value. Paths are resolved from the C2O checkout (the EOSAT-1 configs, the
examples of this package, the simulator's published schema document read as text).
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from . import canonical, card as _card, catalog as _catalog, coverage as _cov, drd as _drd
from ._core import eosat1, i18n

PKG = Path(__file__).resolve().parents[2]
EXAMPLES = PKG / "examples" / "eosat1"


def drd_headings_covered(drd: str, case: str) -> int:
    """Number of the DRD's headings (or NCR fields) present in the document the case generates."""
    from .cases import run_case
    res = run_case(EXAMPLES / case, lang="en")
    d = _drd.load(drd)
    titles = {h["key"]: i18n.t(f"ait.drd.{drd}.{h['key']}", "en") for h in d.headings}
    return len(_drd.covered(res.markdown, d, titles))


def card_count(card: str, quantity: str, grammar: str = "strict") -> int:
    """A count from converting one EOSAT-1 card with default options."""
    from .procedure import build
    cat = _catalog.load()
    proc = build(_card.load(_card.find_card(card, cat.procedures_dir)), cat, grammar=grammar)
    return int(proc.counts[quantity])


def coverage_count(case: str, quantity: str) -> float:
    """A total from an EOSAT-1 coverage case (``steps``, ``tc``, ``verify``, ``steps_G`` ...)."""
    from .cases import run_coverage
    res = run_coverage(EXAMPLES / case)
    t = res.data["totals"]
    if quantity.startswith("steps_"):
        return t["by_class"][quantity[-1]]["steps"]
    if quantity == "duration_h":
        return res.data["duration"]["hours"]
    if quantity.startswith("variant_O"):
        return res.data["variants"][0]["by_class"]["O"]["steps"]
    return t[quantity]


def duration(n_tc: int, n_verify: int, setup_min: float, tc_min: float = 1.0, verify_min: float = 0.5) -> float:
    return _cov.duration_h(n_tc, n_verify, setup_min, tc_min, verify_min)


def schema_doc_example_problems() -> int:
    """Problems this tool's checker finds in the example of sim/docs/PROCEDURE_SCHEMA.md section 2."""
    root = eosat1.find_repo_root(Path(__file__))
    if root is None:
        raise FileNotFoundError("C2O checkout not found")
    text = (root / "sim" / "docs" / "PROCEDURE_SCHEMA.md").read_text(encoding="utf-8")
    block = re.search(r"## 2\. The schema\s+```yaml\n(.*?)```", text, re.S).group(1)
    doc = yaml.safe_load(block)
    return len(canonical.validate(doc["steps"])) + (0 if len(doc["steps"]) == 5 else 100)
