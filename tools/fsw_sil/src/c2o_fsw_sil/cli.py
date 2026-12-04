"""Command line: ``c2o-fsw_sil <command> ...``.

    c2o-fsw_sil run       --input case.yaml          (dispatch on the schema line)
    c2o-fsw_sil ownership --input obsw.yaml          (what the external OBSW serves)
    c2o-fsw_sil budget    --input budget.yaml        (packet sizes and HK rates, EOSAT-1 vs PUS-C)
    c2o-fsw_sil compat    --input compat.yaml        (PUS compatibility vectors and findings)
    c2o-fsw_sil sil       --input sil_case.yaml [--mode proxy|replace|reference]
    c2o-fsw_sil obsw      --config obsw.yaml --mode proxy ...   (run the external OBSW process)
    c2o-fsw_sil encode    --tc HK_REQUEST --arg sid=1 [--seq 1] [--profile eosat1]
    c2o-fsw_sil decode    --hex "18 01 C0 01 00 04 20 11 01 7A 41" [--profile eosat1]
    c2o-fsw_sil card      --card commissioning/eps_checkout.md [--steps 1,2,7]
    c2o-fsw_sil findings  [--class defect]
    c2o-fsw_sil validate  [--report md|json|yaml] [--document]

Common options: ``--format md|json|yaml``, ``--lang en|fr``, ``--eosat1 PATH``, ``--out DIR``
(writes ``<kind>_result.<fmt>`` and appends rows to ``DIR/NUMBERS.md``), ``--plot`` (accepted;
this tool draws no figures). Exit status 1 when a check fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

from . import __version__
from . import compat as C
from . import packets as P
from . import services as S
from ._core import bench, i18n, numbers
from .cases import CaseResult, render_md, run_budget, run_case, run_compat, run_obsw, run_sil
from .database import as_int, load as load_db

PKG = Path(__file__).resolve().parent
BENCH_DIR = PKG.parents[1] / "benchmarks"
i18n.register(PKG / "i18n")


def _dump(obj, fmt: str) -> str:
    plain = json.loads(json.dumps(obj, default=str))
    return json.dumps(plain, indent=2) if fmt == "json" else yaml.safe_dump(plain, sort_keys=False,
                                                                            allow_unicode=True)


def _emit(res: CaseResult, a) -> int:
    body = render_md(res, a.lang) if a.format == "md" else _dump(res.as_dict(), a.format)
    print(body)
    if a.out:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{res.kind}_result.{a.format}").write_text(body, encoding="utf-8")
        if res.rows:
            path = numbers.write_numbers_md(res.rows, out / "NUMBERS.md", append=True)
            print(i18n.t("fsw_sil.numbers_written", a.lang, path=path), file=sys.stderr)
    return 0 if res.passed else 1


def _args(items: list[str]) -> dict:
    out = {}
    for it in items or []:
        k, _, v = it.partition("=")
        try:
            out[k] = as_int(v) if not any(c in v for c in ".eE") or v.lower().startswith("0x") else float(v)
        except ValueError:
            out[k] = float(v)
    return out


def validation_document(lang: str | None = None) -> str:
    """VALIDATION.md body: benchmarks, independent routes, EOSAT-1 numbers, findings."""
    results = bench.run(bench.load_dir(BENCH_DIR))
    n_pass = sum(r.passed for r in results)
    lines = [f"# {i18n.t('fsw_sil.validation_title', lang)}", "",
             f"Written by `c2o-fsw_sil validate --document` (c2o_fsw_sil {__version__}). "
             f"Benchmarks: {n_pass}/{len(results)} pass. spacepackets: "
             f"{C.spacepackets_version() or 'not installed (cross-checks skipped)'}.", "",
             "Status column: **V** = source read and confirmed with WebFetch on 2026-12-04; "
             "**consistency** = agreement with a number a C2O volume already publishes in its NUMBERS.md.", "",
             "## 1. Benchmark files (`benchmarks/*.yaml`)", "", bench.report(results, "md").rstrip(), ""]
    lines += [Path(PKG / "data" / "validation_routes.md").read_text(encoding="utf-8").rstrip(), ""]
    lines += ["## 5. PUS compatibility findings (`c2o-fsw_sil findings`)", "",
              "| ID | Item | EOSAT-1 | PUS-C | Effect | Evidence | Class |", "|---|---|---|---|---|---|---|"]
    for f in C.FINDINGS:
        lines.append("| " + " | ".join(x.replace("|", "\\|") for x in
                                         (f.id, f.item, f.eosat1, f.pus_c, f.effect, f.evidence, f.severity)) + " |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="c2o-fsw_sil", description="Flight software in the loop (C2O T23)")
    p.add_argument("--version", action="version", version=f"c2o-fsw_sil {__version__}")
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--format", choices=("md", "json", "yaml"), default="md")
    common.add_argument("--lang", choices=i18n.LANGS, default=None)
    common.add_argument("--eosat1", default=None, help="EOSAT-1 config root (default sim/configs/eosat1)")
    common.add_argument("--out", default=None, help="write the result and NUMBERS.md here")
    common.add_argument("--plot", action="store_true", help="accepted; this tool draws no figures")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "ownership", "budget", "compat", "sil"):
        sp = sub.add_parser(name, parents=[common], help=f"{name} case file")
        sp.add_argument("--input", required=True)
        if name == "sil":
            sp.add_argument("--mode", choices=("proxy", "replace", "reference"), default=None)
    so = sub.add_parser("obsw", help="run the external OBSW process")
    from .runtime import add_args, run_from_args
    add_args(so)
    se = sub.add_parser("encode", parents=[common], help="build a telecommand from the catalogue")
    se.add_argument("--tc", required=True)
    se.add_argument("--arg", action="append", default=[], help="name=value (repeatable)")
    se.add_argument("--seq", type=int, default=1)
    se.add_argument("--apid", type=int, default=1)
    se.add_argument("--profile", choices=sorted(P.PROFILES), default="eosat1")
    sd = sub.add_parser("decode", parents=[common], help="decode a packet given in hex")
    sd.add_argument("--hex", required=True)
    sd.add_argument("--profile", choices=sorted(P.PROFILES), default="eosat1")
    sc = sub.add_parser("card", parents=[common], help="steps of an operations card in SIL scope")
    sc.add_argument("--card", required=True)
    sc.add_argument("--steps", default="")
    sc.add_argument("--grammar", choices=("strict", "lenient"), default="lenient")
    sf = sub.add_parser("findings", parents=[common], help="EOSAT-1 PUS dialect against PUS-C")
    sf.add_argument("--class", dest="klass", choices=("deviation", "defect", "doc", "info"), default=None)
    sv = sub.add_parser("validate", parents=[common], help="run the benchmark cases")
    sv.add_argument("--report", choices=("md", "json", "yaml"), default="md")
    sv.add_argument("--dir", default=str(BENCH_DIR))
    sv.add_argument("--document", action="store_true", help="print the whole VALIDATION.md")

    a = p.parse_args(argv)
    if a.cmd == "obsw":
        return run_from_args(a)
    lang = a.lang

    if a.cmd in ("run", "ownership", "budget", "compat", "sil"):
        fn = {"run": run_case, "ownership": run_obsw, "budget": run_budget, "compat": run_compat,
              "sil": run_sil}[a.cmd]
        kw = {"mode": a.mode} if a.cmd == "sil" and a.mode else {}
        if a.cmd == "sil":
            from .harness import SimUnavailable
            try:
                res = fn(a.input, a.eosat1, **kw)
            except SimUnavailable as e:
                print(i18n.t("fsw_sil.sim_unavailable", lang, reason=e), file=sys.stderr)
                return 2
        else:
            res = fn(a.input, a.eosat1, **kw)
        return _emit(res, a)

    if a.cmd == "encode":
        db = load_db(a.eosat1)
        svc, sub_, data = db.encode_args(a.tc, _args(a.arg))
        raw = P.build_tc(a.apid, svc, sub_, data, seq=a.seq, prof=a.profile)
        info = {"tc": a.tc, "service": svc, "subtype": sub_, "profile": a.profile, "octets": len(raw),
                "hex": P.hexs(raw), "crc": f"0x{P.crc16(raw[:-2]):04X}"}
        print(_dump(info, a.format if a.format != "md" else "yaml"), end="")
        return 0

    if a.cmd == "decode":
        db = load_db(a.eosat1)
        raw = bytes.fromhex(a.hex.replace(" ", ""))
        pk = P.parse(raw, a.profile)
        info = S.describe(pk, db) | {"problems": C.check_packet(raw, a.profile),
                                     "first_octet": f"0x{pk.first_octet:02X}" if pk.first_octet is not None else None}
        print(_dump(info, a.format if a.format != "md" else "yaml"), end="")
        return 0 if not info["problems"] else 1

    if a.cmd == "card":
        from .siltest import steps_from_card
        db = load_db(a.eosat1)
        only = [s.strip() for s in a.steps.split(",") if s.strip()] or None
        steps = steps_from_card(a.card, db, only, a.grammar)
        print(f"# {i18n.t('fsw_sil.card_title', lang, card=a.card)}\n")
        print(f"| {i18n.t('fsw_sil.card_cols', lang)} |\n|---|---|---|---|")
        for st in steps:
            tc = f"{st.tc} {st.args}" if st.tc else "-"
            ver = "; ".join(f"{v['param']} {v['op']} {v['value']:g} ({v['within_s']:g} s)" for v in st.verify)
            op = "; ".join(st.operator) or "-"
            print(f"| {st.name} | {tc} | {ver or '-'} | {op} |")
        return 0

    if a.cmd == "findings":
        print(f"# {i18n.t('fsw_sil.findings_title', lang)}\n")
        print("| " + i18n.t("fsw_sil.findings_head", lang) + " |\n|---|---|---|---|")
        for f in C.findings(a.klass):
            print(f"| {f.id} | {i18n.t(f'fsw_sil.finding.{f.id}.item', lang)} | "
                  f"{i18n.t(f'fsw_sil.class.{f.severity}', lang)} | {i18n.t(f'fsw_sil.finding.{f.id}.effect', lang)} |")
        return 0

    if a.cmd == "validate":
        if a.document:
            print(validation_document(lang), end="")
            return 0
        results = bench.run(bench.load_dir(a.dir))
        print(bench.report(results, a.report), end="")
        return 0 if all(r.passed for r in results) else 1
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
