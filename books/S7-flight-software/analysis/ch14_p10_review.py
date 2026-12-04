#!/usr/bin/env python3
"""Ch. 14 WE14.3 -- measurable inputs to a Power-of-Ten style review of the S6 dispatcher.

Parses sim/packages/smo-simulator/src/smo_simulator/service_dispatch.py with the ast module
and reports, for the whole file and for ServiceDispatcher._handle_s6 and the helpers it
calls (_decode_mem_request, _crc16_ccitt):
  * function length in lines (P10 rule 4 asks for no more than about 60 lines per function);
  * number of 'except Exception' (and bare except) handlers;
  * number of assert statements (P10 rule 5 asks for an average of two per function);
  * number of 'while' loops and of recursion (P10 rules 1 and 2);
  * number of independent CRC-16 implementations across the simulator source tree.
Writes ch14_p10_review.json.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SRC = REPO / "sim/packages/smo-simulator/src/smo_simulator/service_dispatch.py"
S6_FUNCS = ("_handle_s6", "_decode_mem_request", "_crc16_ccitt")


def main():
    text = SRC.read_text(encoding="utf-8")
    tree = ast.parse(text)
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    lengths = {f.name: f.end_lineno - f.lineno + 1 for f in funcs}
    broad = 0
    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler):
            if n.type is None or (isinstance(n.type, ast.Name) and n.type.id in ("Exception", "BaseException")):
                broad += 1
    asserts = sum(isinstance(n, ast.Assert) for n in ast.walk(tree))
    whiles = sum(isinstance(n, ast.While) for n in ast.walk(tree))
    recursive = []
    for f in funcs:
        for n in ast.walk(f):
            if (not f.name.startswith("__") and isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute) and n.func.attr == f.name):
                recursive.append(f.name)
                break
    s6 = {name: lengths.get(name) for name in S6_FUNCS}
    s6_nodes = [f for f in funcs if f.name in S6_FUNCS]
    s6_asserts = sum(isinstance(n, ast.Assert) for f in s6_nodes for n in ast.walk(f))
    s6_returns_fail = sum(1 for f in s6_nodes for n in ast.walk(f)
                          if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                          and n.func.attr == "generate_s1_exec_fail")
    # CRC-16 implementations in the simulator packages
    crc_impls = []
    for p in (REPO / "sim/packages").rglob("*.py"):
        try:
            t = p.read_text(encoding="utf-8")
        except Exception:  # noqa: BLE001
            continue
        for m in re.finditer(r"def (_?crc16\w*)\(", t):
            crc_impls.append(f"{p.relative_to(REPO)}::{m.group(1)}")
    out = {
        "file": str(SRC.relative_to(REPO)),
        "lines": text.count("\n"),
        "functions": len(funcs),
        "functions_over_60_lines": sum(1 for v in lengths.values() if v > 60),
        "longest_functions": sorted(lengths.items(), key=lambda kv: -kv[1])[:5],
        "broad_except_handlers": broad,
        "assert_statements": asserts,
        "while_loops": whiles,
        "recursive_functions": sorted(set(recursive)),
        "s6_function_lengths": s6,
        "s6_assert_statements": s6_asserts,
        "s6_explicit_failure_reports": s6_returns_fail,
        "crc16_implementations": sorted(crc_impls),
    }
    (HERE / "ch14_p10_review.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
