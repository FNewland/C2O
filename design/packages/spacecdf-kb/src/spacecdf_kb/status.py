"""SpaceCDF KB — verification status, hidden records and export flags of a part record.

Owner ruling 7 of 15 December 2026:

* a record is ``verified`` only when it names a source (a non-empty ``sources`` list). A record
  with no source, or with an open ``review`` note (a value the research could not confirm), is
  shown as unverified;
* a record whose part name appears to be invented carries ``name_unconfirmed: true`` in its YAML
  file. It stays in the file and resolves by id (stored studies keep working) and is left out of
  part lists unless the caller asks for hidden records or the environment variable
  ``SPACECDF_KB_SHOW_UNCONFIRMED`` is set to 1.

Export flags (findings K-12 to K-14, E-01): star trackers of 20 arc seconds or better, propulsion
units and GNSS receivers get an ``export`` block naming the entry to check. The block names the
entry, its basis and its date only. It holds no technical data and is a prompt to check, never a
classification.

Nothing here changes a record in the files: every key is added to a copy when the record is read.
"""
from __future__ import annotations

import os
from typing import Any

SHOW_HIDDEN_ENV = "SPACECDF_KB_SHOW_UNCONFIRMED"

#: Accuracy at or below which a star tracker falls under the export entry (arc seconds).
STAR_TRACKER_EXPORT_ARCSEC = 20.0

_EXPORT_SOURCE = ("A Guide to Canada's Export Control List (January 2024 edition) and Group 5 item 5504, "
                  "as read on 2026-12-15; to be confirmed against the current text")

#: The three rule-derived export entries. ``entry`` names where to look; no technical data.
EXPORT_ENTRIES: dict[str, dict[str, Any]] = {
    "star_tracker": {
        "rule": "EC-STARTRACKER",
        "entry": "Canada ECL 1-7.A.4 (Wassenaar 7A004)",
        "basis": {
            "en": "Star tracker with a stated accuracy of 20 arc seconds or better.",
            "fr": "Viseur d’étoiles dont la précision annoncée est de 20 secondes d’arc ou mieux.",
        },
    },
    "propulsion": {
        "rule": "EC-PROPULSION-EXPORT",
        "entry": "Canada ECL Group 5, item 5504(a)(ii) (Guide 1-9.A.4 to 1-9.A.11)",
        "basis": {
            "en": "Spacecraft propulsion unit, electric or chemical. Whether this unit is caught needs "
                  "the text of the entry.",
            "fr": "Unité de propulsion d’engin spatial, électrique ou chimique. Il faut lire le texte de "
                  "la rubrique pour savoir si cette unité est visée.",
        },
    },
    "gnss": {
        "rule": "EC-GNSS",
        "entry": "Canada ECL Group 5, item 5504(a)(i), which points to 1-7.A.5 (Wassenaar 7A005)",
        "basis": {
            "en": "GNSS receiver. Ask the vendor which entry applies, above all when the speed and "
                  "altitude limits are removed for use in orbit.",
            "fr": "Récepteur GNSS. Demandez au fournisseur quelle rubrique s’applique, surtout lorsque "
                  "les limites de vitesse et d’altitude sont levées pour l’utilisation en orbite.",
        },
    },
}

_THRUSTER = ("thruster", "thrusters", "propulsion")
_GNSS = ("gps_receiver", "gps_receivers", "gnss", "gnss_receiver")
_TRACKER = ("star_tracker", "star_trackers")

_REASON = {
    "no_source": {"en": "Unverified: the record names no source.",
                  "fr": "Non vérifié : la fiche ne cite aucune source."},
    "review": {"en": "Unverified: a value in the record is to be confirmed against {document}.",
               "fr": "Non vérifié : une valeur de la fiche est à confirmer dans {document}."},
    "name": {"en": "Unverified: the part name could not be confirmed. Hidden from part lists by default.",
             "fr": "Non vérifié : le nom de la pièce n’a pas pu être confirmé. Masqué par défaut dans les "
                   "listes de pièces."},
    "verified": {"en": "The record names a source.", "fr": "La fiche cite une source."},
}


def show_hidden_default() -> bool:
    """True when the environment asks for hidden records in part lists."""
    return str(os.environ.get(SHOW_HIDDEN_ENV, "")).strip().lower() in ("1", "true", "yes", "on")


def has_source(record: dict) -> bool:
    src = record.get("sources")
    if isinstance(src, (list, tuple)):
        return any(bool(s) for s in src)
    return bool(src)


def is_hidden(record: dict) -> bool:
    """A record whose part name appears invented (``name_unconfirmed: true``)."""
    return bool(record.get("name_unconfirmed"))


def open_review(record: dict) -> dict | None:
    """The record's open ``review`` note (a value to be confirmed), or ``None``."""
    r = record.get("review")
    if isinstance(r, dict) and str(r.get("status") or "to_confirm").lower() not in ("closed", "confirmed"):
        return r
    return None


def verification(record: dict) -> dict[str, Any]:
    """``{verified, status, reason: {en, fr}}`` of one record."""
    review = open_review(record)
    if is_hidden(record):
        key, fmt = "name", {}
    elif not has_source(record):
        key, fmt = "no_source", {}
    elif review is not None:
        key, fmt = "review", {"document": str(review.get("document") or "the vendor datasheet")}
    else:
        key, fmt = "verified", {}
    ok = key == "verified"
    return {"verified": ok, "status": "verified" if ok else "unverified",
            "reason": {lang: text.format(**fmt) if fmt else text for lang, text in _REASON[key].items()}}


def _accuracy_arcsec(record: dict) -> float | None:
    perf = record.get("performance") if isinstance(record.get("performance"), dict) else {}
    for key in ("accuracy_arcsec", "cross_boresight_accuracy_arcsec"):
        v = perf.get(key, record.get(key))
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
    return None


def export_flag(record: dict, category: str | None = None) -> dict[str, Any] | None:
    """The export block of a record, or ``None`` when no entry applies.

    The record's own ``export`` block wins (supplier-declared or entered by the team). Otherwise the
    block is derived from the category: every propulsion unit and every GNSS receiver, and a star
    tracker whose stated accuracy is 20 arc seconds or better. ``status`` is ``permit_check``: check
    the entry before any export, transfer or publication of design detail.
    """
    own = record.get("export")
    if isinstance(own, dict) and own:
        return {"derived": "record", **own}
    cat = str(record.get("category") or category or "").strip().lower()
    kind = None
    detail: dict[str, Any] = {}
    if cat in _THRUSTER:
        kind = "propulsion"
        detail["propulsion_type"] = str(record.get("type") or "")
    elif cat in _GNSS:
        kind = "gnss"
    elif cat in _TRACKER:
        acc = _accuracy_arcsec(record)
        if acc is not None and acc <= STAR_TRACKER_EXPORT_ARCSEC:
            kind = "star_tracker"
            detail["accuracy_arcsec"] = acc
    if kind is None:
        return None
    e = EXPORT_ENTRIES[kind]
    return {"status": "permit_check", "kind": kind, "rule": e["rule"], "entry": e["entry"],
            "basis": dict(e["basis"]), "source": _EXPORT_SOURCE, "date": "2026-12-15",
            "derived": "rule", "to_verify": True, **detail}


def annotate(record: dict, category: str | None = None) -> dict:
    """A copy of ``record`` with ``verified``, ``verification``, ``hidden`` and, where an entry
    applies, ``export``. The YAML record itself is not changed."""
    out = dict(record)
    v = verification(record)
    out["verified"] = v["verified"]
    out["verification"] = v
    out["hidden"] = is_hidden(record)
    flag = export_flag(record, category)
    if flag is not None:
        out["export"] = flag
    return out


def visible(records: list[dict], include_hidden: bool | None = None) -> list[dict]:
    """``records`` without the hidden ones, unless ``include_hidden`` (or the environment) asks."""
    if include_hidden is None:
        include_hidden = show_hidden_default()
    return list(records) if include_hidden else [r for r in records if not is_hidden(r)]
