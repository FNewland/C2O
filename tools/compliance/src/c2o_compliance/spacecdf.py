"""Access to SpaceCDF's Phase 0/A debris models (``spacecdf-common``, MIT).

TOOL_MAP T20: the compliance report is a thin layer over SpaceCDF's ``assess_disposal``
(disposal lifetime with solar-cycle scenarios, drag device, ISED checks) and
``reentry_casualty`` (DAS-like screening). The tool imports them rather than re-implementing
them (TOOL_MAP section 0); MIT to MIT keeps the licence boundary (principle 8).

``spacecdf-common`` is optional: when it is not installed, it is looked for in a C2O checkout at
``design/packages/spacecdf-common/src``. Functions that need it raise
:class:`SpaceCDFUnavailable`.
"""
from __future__ import annotations

import importlib
import sys
from functools import lru_cache
from pathlib import Path


class SpaceCDFUnavailable(ImportError):
    pass


def _src_dir() -> Path | None:
    for parent in Path(__file__).resolve().parents:
        src = parent / "design" / "packages" / "spacecdf-common" / "src"
        if (src / "spacecdf_common" / "physics" / "disposal.py").is_file():
            return src
    return None


@lru_cache(maxsize=4)
def module(name: str):
    """``spacecdf_common.physics.<name>`` (``disposal`` or ``debris``)."""
    full = f"spacecdf_common.physics.{name}"
    try:
        return importlib.import_module(full)
    except ImportError:
        pass
    src = _src_dir()
    if src is None:
        raise SpaceCDFUnavailable(
            f"{full} is needed: pip install -e design/packages/spacecdf-common (MIT)")
    if str(src) not in sys.path:
        sys.path.append(str(src))
    try:
        return importlib.import_module(full)
    except ImportError as exc:  # pragma: no cover - broken checkout
        raise SpaceCDFUnavailable(f"{full} found at {src} but not importable: {exc}") from exc


def disposal():
    return module("disposal")


def debris():
    return module("debris")


def available() -> bool:
    try:
        disposal()
        debris()
        return True
    except SpaceCDFUnavailable:
        return False


def version() -> str:
    try:
        import spacecdf_common
        return str(getattr(spacecdf_common, "__version__", "?"))
    except ImportError:  # pragma: no cover
        return "?"
