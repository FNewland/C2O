"""Sign-in addresses stay out of the project file (owner ruling 2026-12-14: "Leave out the
addresses for the export").

Behind the sign-in proxy a person's id is their address (``iap:<address>`` in the seats, the
bare address in the logbook), so the address used to travel in the roster, in every seat holding,
in the seat events, in the decision log and in the logbook entries of an exported study. A project
file is handed to other people and to other servers; it now carries names and roles only.

**Export** (:func:`scrub_export`). Every ``iap:<address>`` id becomes a placeholder id
``name:<slug of the person's name>`` (the placeholder form the roster already uses for a person
typed by name, ``seats/roles.manual_person``), the same one everywhere in the file, so seats,
events and decisions still name the same person. ``email`` and ``account`` fields are emptied and
the entry is no longer marked verified. A bare sign-in address (under ``by``, ``approved_by`` and
the like, or anywhere in a text once it is known as a person's sign-in address) becomes that
person's name, or ``[address removed]`` when no name is known. Names are kept. The document
records what was done under ``privacy``.

What is left alone: an address a team typed as study content, such as the contact address of
a licence application in the licensing record. It is mission data, the round trip keeps it, and
the owner is told that such fields exist (docs/plan_2027-01/SPACECDF_RULINGS_APPLIED_2026-12-14.md).

**Import** (:func:`prepare_import`). A file never tells this server an address it did not hold:

* a placeholder ``name:<slug>`` is bound to a person only when exactly one person this server
  already knows (in a roster of one of its studies, or the person importing the file) has that
  name; the id and address then come from this server's own records. Otherwise the placeholder
  stays: the person is on the roster by name, joins a role again, and in laptop mode the roster
  binds it to the browser that types the same name;
* an older file that still holds addresses is read. An address this server already holds for
  that person (the same ``iap:<address>`` id in one of its rosters, or the importer's own) is
  kept; every other address is removed exactly as an export would remove it.

Pure functions over JSON-like data; the only I/O is :func:`known_people` (the rosters stored
on this server).
"""
from __future__ import annotations

import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

_ADDR = r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+"
ADDRESS = re.compile(_ADDR)
IAP_ID = re.compile(r"iap:(" + _ADDR + r")")
REMOVED = "[address removed]"
#: dict keys whose value is a sign-in address by definition
ADDRESS_KEYS = frozenset({"email", "account", "e_mail", "mail"})


def _slug(name: str) -> str:
    from ..seats.roles import slug
    return slug(name)


def _walk(node: Any, fn) -> Any:
    """A copy of ``node`` with ``fn`` applied to every string, dict keys included."""
    if isinstance(node, str):
        return fn(node)
    if isinstance(node, list):
        return [_walk(x, fn) for x in node]
    if isinstance(node, dict):
        return {(fn(k) if isinstance(k, str) else k): _walk(v, fn) for k, v in node.items()}
    return node


def _strings(node: Any):
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for x in node:
            yield from _strings(x)
    elif isinstance(node, dict):
        for k, v in node.items():
            if isinstance(k, str):
                yield k
            yield from _strings(v)


def _names(node: Any, out: dict[str, str]) -> None:
    """address → display name, from every dict that pairs a person id with a name."""
    if isinstance(node, list):
        for x in node:
            _names(x, out)
    elif isinstance(node, dict):
        for key in ("person_id", "id", "by", "person"):
            pid = node.get(key)
            name = node.get("name") or node.get("by_name") or node.get("person_name")
            if isinstance(pid, str) and isinstance(name, str) and name.strip():
                m = IAP_ID.fullmatch(pid.strip()) or (ADDRESS.fullmatch(pid.strip()) and re.match("(.*)", pid.strip()))
                if m and not ADDRESS.search(name):
                    out.setdefault(m.group(1).lower(), name.strip())
        for v in node.values():
            _names(v, out)


def addresses_in(node: Any) -> set[str]:
    """Every address in the strings of ``node`` (lower case), whatever it is."""
    found: set[str] = set()
    for s in _strings(node):
        if "@" in s:
            found.update(a.lower() for a in ADDRESS.findall(s))
    return found


#: keys whose value names the person who did something (a bare address there is a sign-in address)
IDENTITY_KEYS = frozenset({"by", "person", "person_id", "approved_by", "accepted_by", "rejected_by", "assigned_by",
                           "signed_by", "actor", "author", "user", "user_id", "owner_id", "created_by", "updated_by",
                           "decided_by", "held_by", "held_by_id", "released_by", "from_person", "to_person"})
_PERSON_PREFIXES = ("iap:", "local:", "name:")


def sign_in_addresses(node: Any, extra: tuple[str | None, ...] = ()) -> set[str]:
    """The sign-in addresses in a document: every ``iap:<address>`` id, the address fields of a
    roster entry (a dict whose ``id`` or ``person_id`` is a person id), and a bare address under a
    key that names who did something (``by``, ``approved_by`` …). ``extra``: ids known to be
    sign-in identities (the exporting person's logbook id).

    An address a team typed as content (the contact of a licence application, a station
    operator's address in a note) is not a sign-in address and is not touched."""
    found: set[str] = {a.strip().lower() for a in extra if isinstance(a, str) and ADDRESS.fullmatch(a.strip())}

    def walk(n: Any) -> None:
        if isinstance(n, str):
            if "iap:" in n:
                found.update(m.group(1).lower() for m in IAP_ID.finditer(n))
        elif isinstance(n, list):
            for x in n:
                walk(x)
        elif isinstance(n, dict):
            ids = [n.get("id"), n.get("person_id")]
            is_person = any(isinstance(i, str) and i.startswith(_PERSON_PREFIXES) for i in ids)
            for k, v in n.items():
                if isinstance(k, str) and "iap:" in k:
                    found.update(m.group(1).lower() for m in IAP_ID.finditer(k))
                if isinstance(v, str) and ((k in ADDRESS_KEYS and is_person) or k in IDENTITY_KEYS):
                    if ADDRESS.fullmatch(v.strip()):
                        found.add(v.strip().lower())
                walk(v)
    walk(node)
    return found


def _placeholders(addresses: set[str], names: dict[str, str], taken: set[str]) -> dict[str, str]:
    """address → placeholder id ``name:<slug>``, unique in the file."""
    out: dict[str, str] = {}
    n = 0
    for addr in sorted(addresses):
        name = names.get(addr, "")
        base = f"name:{_slug(name)}" if name and _slug(name) else ""
        if not base:
            n += 1
            base = f"name:person-{n}"
        pid, k = base, 1
        while pid in taken:
            k += 1
            pid = f"{base}-{k}"
        taken.add(pid)
        out[addr] = pid
    return out


def _blank_address_fields(node: Any, removed_ids: set[str]) -> None:
    """In place: empty ``email``-like fields that held a removed address and drop the
    ``verified`` mark of an entry whose id is now a placeholder."""
    if isinstance(node, list):
        for x in node:
            _blank_address_fields(x, removed_ids)
    elif isinstance(node, dict):
        mine = any(isinstance(node.get(k), str) and node.get(k) in removed_ids for k in ("id", "person_id"))
        for k in list(node):
            v = node[k]
            if k in ADDRESS_KEYS and isinstance(v, str) and (mine or v == REMOVED or not v or v in removed_ids
                                                              or v.startswith("name:")):
                node[k] = ""
            elif k in ADDRESS_KEYS and isinstance(v, str) and mine:
                node[k] = ""
        if mine:
            if "verified" in node:
                node["verified"] = False
            for k in ADDRESS_KEYS:
                if k in node:
                    node[k] = ""
        for v in node.values():
            _blank_address_fields(v, removed_ids)


def _remove(doc: dict, drop: set[str], names: dict[str, str]) -> tuple[dict, dict[str, str]]:
    """``doc`` with every address of ``drop`` removed. Returns (document, address → placeholder)."""
    taken = {s for s in _strings(doc) if s.startswith("name:")}
    ids = _placeholders(drop, names, taken)

    def fix(s: str) -> str:
        if "@" not in s:
            return s
        s = IAP_ID.sub(lambda m: ids[m.group(1).lower()] if m.group(1).lower() in ids else m.group(0), s)

        def bare(m: re.Match) -> str:
            a = m.group(0).lower()
            if a not in ids:
                return m.group(0)
            return names.get(a) or REMOVED
        return ADDRESS.sub(bare, s)

    # fields that are an address by definition are emptied before the text pass, so a roster
    # entry's ``email`` ends empty and not as the person's name
    def empty_fields(node: Any) -> Any:
        if isinstance(node, list):
            return [empty_fields(x) for x in node]
        if isinstance(node, dict):
            return {k: ("" if k in ADDRESS_KEYS and isinstance(v, str) and v.lower() in ids else empty_fields(v))
                    for k, v in node.items()}
        return node

    out = _walk(empty_fields(doc), fix)
    _blank_address_fields(out, set(ids.values()))
    return out, ids


def scrub_export(doc: dict, exporter: str | None = None) -> dict:
    """The project document with no sign-in address in it (module text). ``doc`` is not changed.
    ``exporter``: the logbook id of the person exporting (their address behind the proxy)."""
    names: dict[str, str] = {}
    _names(doc, names)
    found = sign_in_addresses(doc, (exporter,))
    out, ids = _remove(doc, found, names)
    out["privacy"] = {"addresses": "removed", "people": len(ids),
                      "note": "Sign-in addresses are left out of project files; people appear by name and role."}
    return out


def display_safe(node: Any, names: dict[str, str] | None = None) -> Any:
    """A copy of ``node`` for a document people read (review packs, gate records): a sign-in
    address or an ``iap:<address>`` id becomes the person's name, or ``[address removed]`` when
    no name is known. ``names``: address → name, from the study's roster. Typed contact addresses
    (licensing record) are left as they are, as in the project file."""
    names = {k.lower(): v for k, v in (names or {}).items()}
    _names(node, names)
    found = sign_in_addresses(node) | set(names)
    if not found:
        return node

    def fix(s: str) -> str:
        if "@" not in s:
            return s
        s = IAP_ID.sub(lambda m: names.get(m.group(1).lower()) or REMOVED, s)
        return ADDRESS.sub(lambda m: (names.get(m.group(0).lower()) or REMOVED) if m.group(0).lower() in found
                           else m.group(0), s)
    return _walk(node, fix)


def roster_names(state: dict | None) -> dict[str, str]:
    """address → name from a team document (roster, holders, owner)."""
    out: dict[str, str] = {}
    _names(state or {}, out)
    return out


async def known_people() -> dict[str, dict[str, Any]]:
    """Person id → roster entry, over every team document stored on this server."""
    people: dict[str, dict[str, Any]] = {}
    try:
        from sqlalchemy import select

        from ..db.engine import get_session_factory
        from ..db.models import StudyTeamRow
        async with get_session_factory()() as s:
            rows = (await s.execute(select(StudyTeamRow.state_json))).scalars().all()
    except Exception:  # noqa: BLE001 — no team table: nobody is known
        logger.debug("rosters not readable", exc_info=True)
        rows = []
    for state in rows:
        if not isinstance(state, dict):
            continue
        for pid, entry in (state.get("roster") or {}).items():
            if isinstance(entry, dict):
                people.setdefault(str(pid), dict(entry))
        _people_in(state, people)      # holders, the session owner, anyone named with an id
    return people


def _people_in(node: Any, people: dict[str, dict[str, Any]]) -> None:
    """Every ``{person_id | id, name}`` pair of a team document whose id is a person's."""
    if isinstance(node, list):
        for x in node:
            _people_in(x, people)
    elif isinstance(node, dict):
        pid = node.get("person_id") or node.get("id")
        if isinstance(pid, str) and pid.split(":", 1)[0] in ("iap", "local") and isinstance(node.get("name"), str):
            people.setdefault(pid, {"id": pid, "name": node["name"]})
        for v in node.values():
            _people_in(v, people)


def prepare_import(doc: dict, known: dict[str, dict[str, Any]], importer: dict[str, Any] | None = None
                   ) -> tuple[dict, dict[str, Any]]:
    """The document as this server may store it (module text). Returns (document, report) where
    the report counts ``addresses_kept`` (already held here), ``addresses_removed`` and
    ``people_bound`` (placeholders bound to a person this server knows)."""
    people = dict(known)
    if importer and importer.get("id"):
        people[str(importer["id"])] = {**people.get(str(importer["id"]), {}), **importer}
    held = {m.group(1).lower() for pid in people for m in [IAP_ID.fullmatch(pid)] if m}
    held |= {str(e.get("email") or "").lower() for e in people.values() if e.get("email")}
    held.discard("")

    names: dict[str, str] = {}
    _names(doc, names)
    found = sign_in_addresses(doc)
    drop = found - held
    out, _ids = _remove(doc, drop, names) if drop else (doc, {})

    # placeholders → the one person of this server with that name
    by_name: dict[str, set[str]] = {}
    for pid, e in people.items():
        name = str(e.get("name") or "").strip()
        if pid.startswith("name:") or pid == "anon" or not name:
            continue
        by_name.setdefault(_slug(name), set()).add(pid)
    bind: dict[str, str] = {}
    for s in set(_strings(out)):
        if s.startswith("name:") and s not in bind:
            hits = by_name.get(s[5:]) or set()
            if len(hits) == 1:
                bind[s] = next(iter(hits))
    if bind:
        out = _walk(out, lambda s: bind.get(s, s))
        _restore_entries(out, {pid: people[pid] for pid in bind.values()})
    return out, {"addresses_kept": len(found & held), "addresses_removed": len(drop), "people_bound": len(bind)}


def _restore_entries(node: Any, people: dict[str, dict[str, Any]]) -> None:
    """In place: a roster or holding entry bound to a known person takes that person's own
    record on this server (verified mark and address as this server holds them)."""
    if isinstance(node, list):
        for x in node:
            _restore_entries(x, people)
    elif isinstance(node, dict):
        pid = node.get("id") if node.get("id") in people else node.get("person_id")
        if pid in people:
            mine = people[pid]
            if "verified" in node:
                node["verified"] = bool(mine.get("verified", str(pid).startswith("iap:")))
            if "email" in node:
                node["email"] = str(mine.get("email") or (pid[4:] if str(pid).startswith("iap:") else ""))
        for v in node.values():
            _restore_entries(v, people)


__all__ = ["ADDRESS", "IAP_ID", "REMOVED", "addresses_in", "display_safe", "known_people", "prepare_import",
           "roster_names", "scrub_export",
           "sign_in_addresses"]
