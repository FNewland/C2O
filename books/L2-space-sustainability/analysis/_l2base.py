"""Shared loader: imports analysis/00_baseline_check.py as a module (its file name starts with a
digit, so a plain import does not work). Used by the ch13-ch15 and appendix scripts."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("l2base", HERE / "00_baseline_check.py")
base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(base)
