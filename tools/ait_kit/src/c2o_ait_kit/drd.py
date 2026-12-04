"""ECSS document requirements definitions (DRDs) the generated documents must answer.

Shipped in ``data/`` (schema ``c2o.ait_kit.drd/1``), each with its clause, URL,
status and the date it was read:

* ``tpro`` ECSS-E-ST-10-03C Rev.1 Annex C, test procedure (14 headings)
* ``trpt`` ECSS-E-ST-10-02C Rev.1 Annex C, test report (6 headings)
* ``ncr``  ECSS-Q-ST-10-09C Rev.1 Annex A, nonconformance report (38 fields)

The renderers write each heading as ``## <n>. <title>`` (or a table row per NCR
field), so :func:`covered` can check a generated document against its DRD.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

DATA = Path(__file__).resolve().parent / "data"
FILES = {"tpro": "ecss_e_st_10_03c_rev1_tpro.yaml", "trpt": "ecss_e_st_10_02c_rev1_trpt.yaml",
         "ncr": "ecss_q_st_10_09c_rev1_ncr.yaml"}


class ChecksumError(RuntimeError):
    pass


@dataclass
class Drd:
    id: str
    drd: str
    document: str
    annex: str
    url: str
    status: str
    date_checked: str
    headings: list[dict]
    extra: dict

    def cite(self) -> str:
        return f"{self.document}, Annex {self.annex}"

    def keys(self) -> list[str]:
        return [h["key"] for h in self.headings]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest() -> dict:
    doc = yaml.safe_load((DATA / "MANIFEST.yaml").read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml must start with schema: c2o.data_manifest/1")
    return doc["tables"]


def load(drd_id: str, verify: bool = True) -> Drd:
    if drd_id not in FILES:
        raise KeyError(f"unknown DRD {drd_id!r}; one of {sorted(FILES)}")
    path = DATA / FILES[drd_id]
    if verify:
        want = manifest()[drd_id]["sha256"]
        if _sha(path) != want:
            raise ChecksumError(f"{path.name}: SHA-256 does not match data/MANIFEST.yaml")
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    if d.get("schema") != "c2o.ait_kit.drd/1":
        raise ValueError(f"{path.name}: schema must be c2o.ait_kit.drd/1")
    known = {"schema", "id", "drd", "document", "annex", "url", "page", "status", "date_checked",
             "note", "headings", "dispositions", "classifications"}
    extra = {k: v for k, v in d.items() if k in known - {"schema", "id", "drd", "document", "annex",
                                                         "url", "status", "date_checked", "headings"}}
    if set(d) - known:
        raise ValueError(f"{path.name}: unknown keys {sorted(set(d) - known)}")
    return Drd(d["id"], d["drd"], d["document"], d["annex"], d["url"], d["status"],
               str(d["date_checked"]), d["headings"], extra)


def heading_line(n: int, title: str) -> str:
    return f"## {n}. {title}"


def covered(md: str, drd: Drd, titles: dict[str, str] | None = None) -> list[str]:
    """Keys of the DRD headings present in a generated Markdown document.

    TPRO/TRPT: a line ``## <n>. <title>``; NCR: a table row ``| <n> | <title> |``.
    ``titles`` maps keys to the (translated) titles the renderer used."""
    found = []
    for h in drd.headings:
        title = (titles or {}).get(h["key"], h["title"])
        if drd.id == "ncr":
            pat = rf"^\|\s*{h['n']}\s*\|\s*{re.escape(title)}\s*\|"
        else:
            pat = rf"^{re.escape(heading_line(h['n'], title))}\s*$"
        if re.search(pat, md, re.M):
            found.append(h["key"])
    return found
