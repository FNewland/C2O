"""PUS-C service and subservice coverage of a mission's TM/TC database.

The standard's message types are data: ``data/ecss_e_st_70_41c.yaml`` lists every
TC[s,n] and TM[s,n] defined in ECSS-E-ST-70-41C (15 April 2016) clause 8, with
the subservice whose clause 6 requirements specify it. The mission side is read
from the EOSAT-1 configuration through ``c2o_core.eosat1``:

* ``mcs/pus_services.yaml`` - the services the mission configures, their labels
  and capacities;
* ``commands/tc_catalog.yaml`` - every telecommand with its service and subtype
  (S8 functions by ``func_id``; S2 devices by the ``device_id`` field);
* reports (TM): ``TM[3,25]`` when housekeeping structures exist, ``TM[5,1..4]``
  from the event severities (INFO, LOW, MEDIUM, HIGH map to 1..4), every
  ``TM[s,n]`` or ``TM(s,n)`` named in a telecommand description, and any list the
  caller declares (``tm_declared``). The configuration has no report catalogue,
  so the TM side is a lower bound.

Each mission subtype is classed ``standard`` (defined by the standard for that
service), ``mission`` (subtype >= 128, the range the standard leaves to missions)
or ``nonstandard`` (below 128 and not defined by the standard: a finding).
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import yaml

from ._core import eosat1

DATA = Path(__file__).resolve().parent / "data"
STANDARDS = {"ecss-e-st-70-41c": DATA / "ecss_e_st_70_41c.yaml"}
SEVERITY_SUBTYPE = {"INFO": 1, "LOW": 2, "MEDIUM": 3, "HIGH": 4}
_TM_RE = re.compile(r"TM\s*[\[(]\s*(\d+)\s*,\s*(\d+)\s*[\])]")


class PusError(ValueError):
    pass


@dataclass
class Message:
    kind: str
    service: int
    subtype: int
    subservice: str
    clause: str
    spec_clause: str
    title: str


@dataclass
class Standard:
    id: str
    document: str
    url: str
    status: str
    date_checked: str
    mission_subtype_min: int
    names: dict[int, str]
    subservices: dict[int, list[str]]
    messages: dict[tuple[str, int, int], Message]
    path: Path

    def of(self, kind: str, service: int) -> list[Message]:
        return [m for (k, s, _), m in sorted(self.messages.items()) if k == kind and s == service]

    def cite(self) -> str:
        return f"{self.document} [{self.status}, {self.date_checked}]"


def load_standard(which: str | Path = "ecss-e-st-70-41c") -> Standard:
    path = STANDARDS.get(str(which), Path(which))
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.fsw_kit.pus_standard/1":
        raise PusError(f"{path}: schema must be c2o.fsw_kit.pus_standard/1")
    msgs, names, subs = {}, {}, {}
    for s, sv in doc["services"].items():
        s = int(s)
        names[s] = sv["name"]
        subs[s] = list(sv["subservices"])
        for m in sv["messages"]:
            if m["subservice"] not in subs[s]:
                raise PusError(f"{path}: TM/TC[{s},{m['subtype']}] names unknown subservice {m['subservice']!r}")
            key = (m["kind"], s, int(m["subtype"]))
            if key in msgs:
                raise PusError(f"{path}: duplicate {key}")
            msgs[key] = Message(m["kind"], s, int(m["subtype"]), m["subservice"], m["clause"],
                                m["spec_clause"], m["title"])
    return Standard(doc["id"], doc["document"], doc["url"], str(doc["status"]), str(doc["date_checked"]),
                    int(doc["mission_subtype_min"]), names, subs, msgs, Path(path))


@dataclass
class Finding:
    id: str
    text: str


@dataclass
class ServiceRow:
    service: int
    label: str
    standard_name: str
    configured: bool
    capacities: dict
    n_tc: int
    tc_subtypes: dict[int, int]                 # subtype -> number of catalogue entries
    tm_subtypes: list[int]
    tc_classes: dict[int, str]                  # subtype -> standard | mission | nonstandard
    tm_classes: dict[int, str]
    std_tc: int
    std_tm: int
    std_tc_used: int
    std_tm_used: int

    def as_dict(self) -> dict:
        return dict(self.__dict__)


@dataclass
class SubserviceRow:
    service: int
    subservice: str
    std_tc: list[int]
    std_tm: list[int]
    used_tc: list[int]
    used_tm: list[int]

    @property
    def tc_fraction(self) -> float | None:
        return len(self.used_tc) / len(self.std_tc) if self.std_tc else None

    def as_dict(self) -> dict:
        d = dict(self.__dict__)
        d["tc_fraction"] = self.tc_fraction
        return d


@dataclass
class Coverage:
    standard: Standard
    services: list[ServiceRow]
    subservices: list[SubserviceRow]
    totals: dict
    findings: list[Finding] = field(default_factory=list)
    provenance: dict = field(default_factory=dict)

    def row(self, service: int) -> ServiceRow:
        return next(r for r in self.services if r.service == service)

    def as_dict(self) -> dict:
        return {"standard": self.standard.document, "totals": self.totals,
                "services": [r.as_dict() for r in self.services],
                "subservices": [r.as_dict() for r in self.subservices],
                "findings": [f.__dict__ for f in self.findings], "provenance": self.provenance}


def _classify(std: Standard, kind: str, service: int, subtype: int) -> str:
    if (kind, service, subtype) in std.messages:
        return "standard"
    if subtype >= std.mission_subtype_min:
        return "mission"
    return "nonstandard"


def coverage(root: str | Path | None = None, standard: str | Path = "ecss-e-st-70-41c",
             tm_declared: Iterable[tuple[int, int]] = ()) -> Coverage:
    std = load_standard(standard)
    cfg = eosat1.load(root, numbers=None) if root else eosat1.load(numbers=None)
    svc_cfg = cfg.raw("mcs/pus_services.yaml")["services"]
    configured = {}
    for k, v in svc_cfg.items():
        m = re.fullmatch(r"s(\d+)", str(k))
        if not m:
            raise PusError(f"mcs/pus_services.yaml: service key {k!r} is not s<n>")
        configured[int(m.group(1))] = v or {}
    tc = cfg.raw("commands/tc_catalog.yaml")["commands"]
    by_service: dict[int, Counter] = {}
    for c in tc:
        by_service.setdefault(int(c["service"]), Counter())[int(c["subtype"])] += 1
    tm: dict[int, set[int]] = {}
    tm_src: dict[tuple[int, int], str] = {}

    def add_tm(s, st, src):
        tm.setdefault(s, set()).add(st)
        tm_src.setdefault((s, st), src)
    if cfg.raw("telemetry/hk_structures.yaml").get("structures"):
        add_tm(3, 25, "telemetry/hk_structures.yaml")
    for e in cfg.raw("events/event_catalog.yaml")["events"]:
        sev = str(e.get("severity"))
        if sev in SEVERITY_SUBTYPE:
            add_tm(5, SEVERITY_SUBTYPE[sev], "events/event_catalog.yaml severity")
    for c in tc:
        for m in _TM_RE.finditer(str(c.get("description", ""))):
            add_tm(int(m.group(1)), int(m.group(2)), f"tc_catalog.yaml {c['name']}")
    for s, st in tm_declared:
        add_tm(int(s), int(st), "declared")

    services = sorted(set(configured) | set(by_service) | set(tm))
    rows, subrows, findings = [], [], []
    for s in services:
        tcs = dict(sorted(by_service.get(s, Counter()).items()))
        tms = sorted(tm.get(s, set()))
        cfgv = configured.get(s, {})
        caps = {k: v for k, v in cfgv.items() if k not in ("label", "enabled", "description")}
        if "stores" in caps:
            caps["stores"] = [{"id": x.get("id"), "name": x.get("name"),
                               "capacity_packets": x.get("capacity_packets")} for x in caps["stores"]]
        tc_cls = {st: _classify(std, "TC", s, st) for st in tcs}
        tm_cls = {st: _classify(std, "TM", s, st) for st in tms}
        std_tc = [m.subtype for m in std.of("TC", s)]
        std_tm = [m.subtype for m in std.of("TM", s)]
        rows.append(ServiceRow(s, str(cfgv.get("label", "")), std.names.get(s, "(not a standard service)"),
                               s in configured, caps, sum(tcs.values()), tcs, tms, tc_cls, tm_cls,
                               len(std_tc), len(std_tm), sum(1 for st in tcs if st in std_tc),
                               sum(1 for st in tms if st in std_tm)))
        for sub in std.subservices.get(s, []):
            stc = [m.subtype for m in std.of("TC", s) if m.subservice == sub]
            stm = [m.subtype for m in std.of("TM", s) if m.subservice == sub]
            subrows.append(SubserviceRow(s, sub, stc, stm, [x for x in stc if x in tcs], [x for x in stm if x in tms]))
        if s not in configured:
            findings.append(Finding("not-configured", f"service {s} has telecommands or reports but is not in "
                                                      "mcs/pus_services.yaml"))
        if s in configured and not tcs:
            findings.append(Finding("no-tc", f"service {s} ({cfgv.get('label', '')}) is configured and has no "
                                             "telecommand in the catalogue"))
        if s not in std.names:
            findings.append(Finding("not-standard-service", f"service {s} is not a service type of {std.id}"))
        for st, cl in tc_cls.items():
            if cl == "nonstandard":
                findings.append(Finding("nonstandard-subtype", f"TC[{s},{st}] is below {std.mission_subtype_min} "
                                                               f"and not defined by {std.id}"))
        for st, cl in tm_cls.items():
            if cl == "nonstandard":
                findings.append(Finding("nonstandard-subtype", f"TM[{s},{st}] is below {std.mission_subtype_min} "
                                                               f"and not defined by {std.id} "
                                                               f"(named in {tm_src[(s, st)]})"))
    s8 = [c for c in tc if int(c["service"]) == 8]
    funcs = Counter(c.get("func_id") for c in s8)
    dup = sorted(f for f, n in funcs.items() if n > 1)
    if dup:
        findings.append(Finding("s8-duplicate-func", f"S8 function ids used twice: {dup}"))
    crit = Counter(str(c.get("criticality")) if c.get("criticality") else "unmarked" for c in tc)
    tc_services = sorted(s for s in by_service)
    totals = {"telecommands": len(tc), "tc_services": len(tc_services), "configured_services": len(configured),
              "configured_without_tc": sorted(s for s in configured if s not in by_service),
              "tc_services_not_configured": sorted(s for s in by_service if s not in configured),
              "s8_functions": len(s8), "s8_function_space": 256,
              "s2_on_off_devices": by_service.get(2, Counter()).get(1, 0),
              "criticality": dict(sorted(crit.items())),
              "tc_per_service": {s: sum(by_service[s].values()) for s in tc_services},
              "standard_tc_types_used": sum(r.std_tc_used for r in rows),
              "standard_tc_types_in_used_services": sum(r.std_tc for r in rows if r.n_tc),
              "mission_tc_types": sum(1 for r in rows for c in r.tc_classes.values() if c == "mission"),
              "nonstandard_types": sum(1 for f in findings if f.id == "nonstandard-subtype"),
              "standard_message_types": len(std.messages)}
    prov = {f: cfg.get(f"{f}:{k}").source.blob_sha for f, k in
            (("mcs/pus_services.yaml", "services"), ("commands/tc_catalog.yaml", "commands"))}
    prov["root"] = str(cfg.root)
    return Coverage(std, rows, subrows, totals, findings, prov)
