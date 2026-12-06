"""YAML case files -> results, NUMBERS.md rows and pass/fail checks.

Schemas (TOOL_MAP principle 3; unknown keys are errors):

* ``c2o.fsw_sil.obsw/1``      an external OBSW configuration; the result is its
                              ownership table (which TCs, SIDs, events and parameters
                              it serves, its monitors and actions)
* ``c2o.fsw_sil.budget/1``    packet sizes and HK bit rates of chosen SIDs under the
                              EOSAT-1 dialect and PUS-C, against a rate tier
* ``c2o.fsw_sil.compat/1``    PUS compatibility vectors (build or parse, expected
                              octets), the spacepackets cross-check and the findings
* ``c2o.fsw_sil.sil_test/1``  a SIL run against the simulator (``siltest.py``)
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from . import _core as _c2o_core_path  # noqa: F401,E402  (puts c2o_core on the path)
from c2o_core.casefile import without_meta  # provenance keys context, seeded_from  # noqa: E402

from . import TOOL, __version__
from . import compat as C
from . import packets as P
from . import services as S
from ._core import i18n, numbers
from .database import Database, as_int, load as load_db
from .obsw import Obsw, ObswConfig


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    rows: list[numbers.NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    def as_dict(self) -> dict:
        return {"kind": self.kind, "title": self.title, "tool": TOOL, "version": __version__,
                "passed": self.passed,
                "checks": [{"name": c.name, "passed": c.passed, "detail": c.detail} for c in self.checks],
                "result": self.data}


def _read(path: Path) -> dict:
    d = without_meta(yaml.safe_load(Path(path).read_text(encoding="utf-8")))
    if not isinstance(d, dict):
        raise CaseError(f"{path}: a case file is a mapping")
    return d


def _keys(d: dict, allowed: set[str], path) -> None:
    unknown = set(d) - allowed - {"schema"}
    if unknown:
        raise CaseError(f"{path}: unknown keys {sorted(unknown)}")


def _row(value, unit, label, inputs, check, kind="calculated", basis="") -> numbers.NumberRow:
    return numbers.NumberRow(value=value, unit=unit, label=label, tool=TOOL, version=__version__,
                             inputs_sha=numbers.inputs_sha(inputs), check=check, kind=kind, basis=basis)


def _expected(res: CaseResult, expected: dict, got: dict) -> None:
    for k, want in (expected or {}).items():
        if isinstance(want, dict):
            val, tol, src = want["value"], float(want.get("tol", 0)), want.get("source", "")
        else:
            val, tol, src = want, 0.0, ""
        have = got.get(k)
        ok = have is not None and abs(float(have) - float(val)) <= tol
        res.checks.append(Check(f"expected {k}", ok, f"{have} vs {val} ± {tol:g} {src}".strip()))


# ---------------------------------------------------------------- obsw
def run_obsw(path, eosat1=None, db: Database | None = None) -> CaseResult:
    db = db or load_db(eosat1)
    d = _read(path)
    try:
        cfg = ObswConfig.from_dict(d, db)
    except (ValueError, KeyError) as e:
        raise CaseError(f"{path}: {e}") from e
    o = Obsw(cfg, db)
    res = CaseResult("obsw", cfg.name, {})
    rows = []
    for sid, h in cfg.hk.items():
        rows.append(["S3 [3,5/6/27/31]", f"SID {sid} {db.hk[sid].name}",
                     f"{h['interval_s']:g} s, {6 + 9 + db.hk[sid].data_octets + 2} octets"])
    rows.append(["S17 [17,1]", "all", "TM[17,2]"])
    rows.append(["S5 [5,5/6]", ", ".join(f"0x{a:04X}" if a == b else f"0x{a:04X}-0x{b:04X}"
                                        for a, b in cfg.events_owned), "event ID u16"])
    rows.append(["S20 [20,1]", f"{len(o.reported_params)} parameters", "TM[20,2]"])
    rows.append(["S20 [20,3]", ", ".join(f"0x{p:04X} {db.param_name(p)}" for p in cfg.settable) or "none",
                 "range-checked, written to the simulator"])
    res.tables.append(("ownership", ["Service", "Owned", "Notes"], rows))
    mon = [[db.param_name(m.param_id), m.low, m.high, m.repetition,
            f"0x{m.event:04X} {db.events.get(m.event, {}).get('name', '')}", m.source] for m in cfg.monitors]
    res.tables.append(("monitors", ["Parameter", "Low", "High", "Repetition", "Event", "Source"], mon))
    act = [[f"0x{a.on_event:04X}", a.mnemonic, a.args, a.reason] for a in cfg.actions]
    res.tables.append(("actions", ["On event", "TC to the simulator", "Args", "Reason"], act))
    res.data = {"apid": cfg.apid, "profile": cfg.profile, "sids": list(cfg.hk),
                "events_owned": [[a, b] for a, b in cfg.events_owned],
                "reported_params": len(o.reported_params), "settable": [f"0x{p:04X}" for p in cfg.settable],
                "monitors": len(cfg.monitors), "actions": len(cfg.actions),
                "database": db.provenance}
    res.checks.append(Check("monitor parameters are reported", all(
        m.param_id in o.reported_params for m in cfg.monitors), "every monitored parameter is in an owned SID"))
    return res


# ---------------------------------------------------------------- budget
def run_budget(path, eosat1=None, db: Database | None = None) -> CaseResult:
    db = db or load_db(eosat1)
    d = _read(path)
    _keys(d, {"title", "sids", "profiles", "tier_bps", "tier_name", "checks", "expected", "source", "note"}, path)
    sids = [int(s) for s in d.get("sids", [1])]
    profs = [str(p) for p in d.get("profiles", ["eosat1", "pus-c"])]
    tier = float(d.get("tier_bps", 16000))
    res = CaseResult("budget", str(d.get("title", "HK packet budget")), {})
    rows, got = [], {}
    totals = {p: 0.0 for p in profs}
    for sid in sids:
        if sid not in db.hk:
            raise CaseError(f"{path}: SID {sid} not in hk_structures.yaml")
        h = db.hk[sid]
        cells = [sid, h.name, f"{h.interval_s:g}"]
        for p in profs:
            oct_ = 6 + P.profile(p).tm_sec_len + h.data_octets + 2
            bps = oct_ * 8 / h.interval_s
            totals[p] += bps
            cells += [oct_, round(bps, 3)]
            got[f"sid{sid}_{p}_octets"] = oct_
            got[f"sid{sid}_{p}_bps"] = bps
            res.rows.append(_row(oct_, "octet", f"TM[3,25] SID {sid} packet length ({p})",
                                 {"sid": sid, "profile": p, "db": db.provenance["telemetry/hk_structures.yaml"]},
                                 "sum of pack formats + headers; checked against the simulator's packets "
                                 "(test_fsw_sil_sim.py) and S7 NUMBERS"))
            res.rows.append(_row(bps, "bit/s", f"TM[3,25] SID {sid} rate ({p})", {"sid": sid, "profile": p},
                                 "octets x 8 / interval"))
        rows.append(cells)
    head = ["SID", "Name", "Interval (s)"] + [x for p in profs for x in (f"Octets {p}", f"bit/s {p}")]
    res.tables.append(("packets", head, rows))
    frac = {p: totals[p] / tier for p in profs}
    res.tables.append((f"totals ({d.get('tier_name', 'tier')} {tier:g} bit/s)",
                       ["Profile", "Total (bit/s)", "Fraction of tier"],
                       [[p, round(totals[p], 3), round(frac[p], 5)] for p in profs]))
    for p in profs:
        got[f"total_{p}_bps"] = totals[p]
        got[f"fraction_{p}"] = frac[p]
        res.rows.append(_row(totals[p], "bit/s", f"HK total of SIDs {sids} ({p})", {"sids": sids, "profile": p},
                             "sum of per-SID rates"))
    if "eosat1" in profs and "pus-c" in profs:
        got["pusc_extra_bps"] = totals["pus-c"] - totals["eosat1"]
        res.rows.append(_row(got["pusc_extra_bps"], "bit/s", "Extra HK rate of full PUS-C headers",
                             {"sids": sids}, "4 octets x 8 / interval per SID (closed form)"))
    lim = (d.get("checks") or {}).get("max_fraction_of_tier")
    if lim is not None:
        for p in profs:
            res.checks.append(Check(f"HK fraction of tier ({p})", frac[p] <= float(lim),
                                    f"{frac[p]:.4f} <= {float(lim):g}"))
    _expected(res, d.get("expected") or {}, got)
    res.data = got
    return res


# ---------------------------------------------------------------- compat
def _build(b: dict, db: Database) -> bytes:
    kind = b.get("kind", "tc")
    prof = b.get("profile", "eosat1")
    data = bytes.fromhex(str(b.get("data_hex", "")))
    if b.get("tc"):
        svc, sub, data = db.encode_args(b["tc"], b.get("args") or {})
        return P.build_tc(int(b.get("apid", 1)), svc, sub, data, seq=int(b.get("seq", 0)), prof=prof,
                          ack=b.get("ack"))
    if kind == "tc":
        return P.build_tc(int(b.get("apid", 1)), int(b["service"]), int(b["subtype"]), data,
                          seq=int(b.get("seq", 0)), prof=prof, ack=b.get("ack"), source_id=int(b.get("source_id", 0)))
    if kind == "hk":
        vals = {as_int(k): float(v) for k, v in (b.get("values") or {}).items()}
        return P.build_tm(int(b.get("apid", 1)), 3, 25, db.hk[int(b["sid"])].pack(vals), seq=int(b.get("seq", 0)),
                          obt=float(b.get("obt", 0.0)), prof=prof)
    if kind == "s1":
        return P.build_tm(int(b.get("apid", 1)), 1, int(b["subtype"]),
                          S.s1_data(int(b["subtype"]), int(b.get("tc_apid", 1)), int(b["tc_seq"]),
                                    int(b.get("code", 0)), str(b.get("reason", ""))),
                          seq=int(b.get("seq", 0)), obt=float(b.get("obt", 0.0)), prof=prof)
    if kind == "tm":
        return P.build_tm(int(b.get("apid", 1)), int(b["service"]), int(b["subtype"]), data,
                          seq=int(b.get("seq", 0)), obt=float(b.get("obt", 0.0)), prof=prof)
    raise CaseError(f"unknown build kind {kind!r}")


def run_compat(path, eosat1=None, db: Database | None = None) -> CaseResult:
    db = db or load_db(eosat1)
    d = _read(path)
    _keys(d, {"title", "vectors", "spacepackets", "findings", "source", "note", "checks"}, path)
    res = CaseResult("compat", str(d.get("title", "PUS compatibility")), {})
    rows = []
    spv = C.spacepackets_version() if d.get("spacepackets", True) else None
    sp_rows = []
    for v in d.get("vectors", []):
        name = str(v["name"])
        prof = v.get("profile", (v.get("build") or {}).get("profile", "eosat1"))
        if "build" in v:
            raw = _build(v["build"], db)
        else:
            raw = bytes.fromhex(str(v["parse_hex"]))
        probs = C.check_packet(raw, prof)
        ok = True
        detail = []
        if "expect_hex" in v:
            want = bytes.fromhex(str(v["expect_hex"]))
            same = raw == want
            ok &= same
            detail.append("octets equal" if same else f"got {P.hexs(raw)}")
        if "expect_len" in v:
            ok &= len(raw) == int(v["expect_len"])
            detail.append(f"{len(raw)} octets")
        want_probs = [str(x) for x in v.get("expect_problems", [])]
        if want_probs:
            hit = all(any(w in p for p in probs) for w in want_probs)
            ok &= hit
            detail.append(("problems as expected: " if hit else "problems differ: ") + "; ".join(probs))
        elif probs:
            ok = False
            detail.append("; ".join(probs))
        if "expect" in v:
            pk = P.parse(raw, prof)
            for k, want in v["expect"].items():
                have = getattr(pk, k, None)
                if have != want:
                    ok = False
                    detail.append(f"{k} {have} != {want}")
        rows.append([name, prof, len(raw), P.hexs(raw), "pass" if ok else "FAIL", "; ".join(detail)])
        res.checks.append(Check(f"vector {name}", ok, "; ".join(detail)))
        if spv:
            try:
                h = C.sp_parse_header(raw)
                mine = P.parse(raw, prof)
                agree = (h["crc_ok"] == mine.crc_ok and h["packet_len"] == len(raw) and h["apid"] == mine.apid
                         and h["seq"] == mine.seq)
                sp_rows.append([name, h["pus_version"], h["crc_ok"], h["packet_len"], "agrees" if agree else "DIFFERS"])
                res.checks.append(Check(f"spacepackets reads {name}", agree, str(h)))
            except Exception as e:  # noqa: BLE001
                sp_rows.append([name, "-", "-", "-", f"error: {e}"])
                res.checks.append(Check(f"spacepackets reads {name}", False, str(e)))
    res.tables.append(("vectors", ["Vector", "Profile", "Octets", "Hex", "Result", "Detail"], rows))
    if sp_rows:
        res.tables.append((f"spacepackets {spv}", ["Vector", "PUS version read", "CRC ok", "Length",
                                                   "Agreement"], sp_rows))
    if d.get("findings", True):
        res.tables.append(("findings", ["ID", "Item", "EOSAT-1", "PUS-C", "Effect", "Evidence", "Class"],
                           [[f.id, f.item, f.eosat1, f.pus_c, f.effect, f.evidence, f.severity]
                            for f in C.FINDINGS]))
    for p in ("eosat1", "pus-c"):
        o = C.overhead_octets(p)
        res.rows.append(_row(o["tm"], "octet", f"Fixed TM packet overhead ({p})", {"profile": p},
                             "6 primary + secondary header + 2 CRC (closed form)"))
        res.rows.append(_row(o["tc"], "octet", f"Fixed TC packet overhead ({p})", {"profile": p},
                             "6 primary + secondary header + 2 CRC (closed form)"))
    res.data = {"vectors": len(rows), "spacepackets": spv, "findings": [f.id for f in C.FINDINGS],
                "overhead": {p: C.overhead_octets(p) for p in ("eosat1", "pus-c")}}
    return res


# ---------------------------------------------------------------- sil
def run_sil(path, eosat1=None, db: Database | None = None, mode: str | None = None) -> CaseResult:
    from . import siltest
    db = db or load_db(eosat1)
    case = siltest.load_case(path, db)
    out = siltest.run(case, db, mode=mode)
    res = CaseResult("sil", case.title, {"run": out})
    rows = []
    for s in out.get("steps", []):
        lat = s.get("s1_latency_s", {})
        rows.append([s["name"], s.get("verification", ""), ", ".join(
            f"{c['param']} {c['op']} {c['value']:g}: {'ok' if c['passed'] else 'NO'} ({c['last']})"
            for c in s.get("verify", [])), ", ".join(f"0x{e:04X}" for e in s.get("events_seen", [])),
            lat.get("1.1", ""), "pass" if s["passed"] else "FAIL"])
        res.checks.append(Check(s["name"], s["passed"], str(s.get("failure") or "")))
    res.tables.append((f"steps ({out['mode']})", ["Step", "S1", "Telemetry checks", "Events", "TM[1,1] after (s)",
                                                  "Result"], rows))
    if case.compare and (mode or case.mode) != "reference":
        ref = siltest.run(case, db, mode="reference")
        cmp_ = siltest.compare(out, ref, case.compare_exclude)
        res.data["reference"] = ref
        res.data["comparison"] = cmp_
        res.tables.append(("comparison with the simulator's own on-board model",
                           ["Step", "Same", "Differences"],
                           [[r["step"], r["same"], "; ".join(r["differences"])] for r in cmp_["rows"]]))
        res.checks.append(Check("WE15.3: identical to the reference run", cmp_["identical"],
                                f"{sum(r['same'] for r in cmp_['rows'])}/{cmp_['n']} steps identical"))
    lats = [s["s1_latency_s"]["1.1"] for s in out.get("steps", []) if "1.1" in s.get("s1_latency_s", {})]
    if lats:
        med = sorted(lats)[len(lats) // 2]
        res.rows.append(_row(med, "s", f"Median TC -> TM[1,1] wall time, {out['mode']} mode, x{out['speed']:g}",
                             {"case": str(path), "mode": out["mode"]}, "measured in one run", kind="estimated",
                             basis="[ENGINEERING ESTIMATE: wall-clock measurement on the test host]"))
    exp = case.expected
    if exp:
        got = {"steps": len(out.get("steps", [])), "failed": sum(not s["passed"] for s in out.get("steps", []))}
        _expected(res, exp, got)
    mx = case.checks.get("max_failed_steps")
    if mx is not None:
        n = sum(not s["passed"] for s in out.get("steps", []))
        res.checks.append(Check("failed steps", n <= int(mx), f"{n} <= {mx}"))
    return res


RUNNERS = {"c2o.fsw_sil.obsw/1": run_obsw, "c2o.fsw_sil.budget/1": run_budget,
           "c2o.fsw_sil.compat/1": run_compat, "c2o.fsw_sil.sil_test/1": run_sil}


def run_case(path, eosat1=None, **kw) -> CaseResult:
    d = _read(Path(path))
    fn = RUNNERS.get(d.get("schema"))
    if fn is None:
        raise CaseError(f"{path}: unknown schema {d.get('schema')!r}; one of {sorted(RUNNERS)}")
    return fn(path, eosat1, **kw)


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def _tr(kind: str, text: str, lang: str | None) -> str:
    """Translate a table name or column heading when the catalogue has it (else keep it)."""
    head, sep, tail = text.partition(" (")
    try:
        return i18n.t(f"fsw_sil.{kind}.{_slug(head)}", lang) + (sep + tail if sep else "")
    except KeyError:
        return text


def render_md(res: CaseResult, lang: str | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        out += [f"## {_tr('table', name, lang)}", ""]
        out.append("| " + " | ".join(_tr("col", h, lang) for h in head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
        out.append("")
    if res.checks:
        out += [f"## {i18n.t('fsw_sil.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("fsw_sil.pass" if c.passed else "fsw_sil.fail", lang)
            out.append(f"- **{mark}** {c.name}: {c.detail}")
        out.append("")
    return "\n".join(out)

