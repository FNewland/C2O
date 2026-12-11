"""Account names for a class list: ``given.family@<domain>``.

Rules (CLASS_REGISTRY.md §5):

* accents and other marks are removed (Amélie -> amelie, Côté -> cote); a few letters
  that do not decompose are spelled out (ß -> ss, æ -> ae, œ -> oe, ø -> o, ł -> l, đ -> d,
  þ -> th, ı -> i);
* apostrophes vanish (O'Neill -> oneill); spaces and other separators inside a name become
  one hyphen (Jean François -> jean-francois, García López -> garcia-lopez);
* only a-z, 0-9, hyphen and the one dot between the two names remain; the local part is at
  most 64 characters (Google's limit);
* a name already taken (in the registry, in the directory, or reserved) gets 2, 3, ... at the
  end: sam.lee, sam.lee2;
* a name with no Latin letters at all (for example written only in another script) cannot be
  made automatically: :func:`make` returns "" and the admin page asks for one by hand.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Iterable

#: Never given to a student (administration, the instructors' usual names, Google's own).
RESERVED = frozenset({
    "admin", "administrator", "root", "postmaster", "abuse", "hostmaster", "webmaster",
    "noreply", "no-reply", "security", "support", "help", "info", "instructor", "instructors",
    "student", "students", "c2o", "c2o-students", "c2o-instructors", "c2o-alumni", "test",
    "test.student", "franz", "franz.newland",
})

_SPELL = {"ß": "ss", "ẞ": "ss", "æ": "ae", "Æ": "ae", "œ": "oe", "Œ": "oe", "ø": "o", "Ø": "o",
          "ł": "l", "Ł": "l", "đ": "d", "Đ": "d", "þ": "th", "Þ": "th", "ı": "i", "ð": "d", "Ð": "d"}
_APOS = "'’ʼ`´"
MAX_LOCAL = 64


def fold(text: str) -> str:
    """Lower-case ASCII form of one name part: marks dropped, separators as hyphens."""
    s = "".join(_SPELL.get(c, c) for c in str(text or ""))
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    for a in _APOS:
        s = s.replace(a, "")
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def base(given: str, family: str) -> str:
    """``given.family`` before any collision suffix ("" if either part folds to nothing)."""
    g, f = fold(given), fold(family)
    if not g or not f:
        return ""
    local = f"{g}.{f}"
    if len(local) > MAX_LOCAL - 3:            # room for a 2-digit suffix
        local = local[:MAX_LOCAL - 3].rstrip("-.")
    return local


def valid_local(local: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]{0,62}[a-z0-9])?", local or "")) and ".." not in local


def make(given: str, family: str, taken: Iterable[str] = (), *, domain: str = "c2o.live") -> str:
    """A free account ``local@domain`` for this person, or "" if one cannot be made.

    ``taken`` holds full addresses or bare local parts, any case."""
    b = base(given, family)
    if not b:
        return ""
    used = {str(t).lower().split("@", 1)[0] for t in taken} | set(RESERVED)
    if b not in used:
        return f"{b}@{domain}"
    n = 2
    while f"{b}{n}" in used:
        n += 1
    return f"{b}{n}@{domain}"


def person_id(account_or_local: str) -> str:
    """The registry id (slug) that goes with an account: dots become hyphens."""
    local = str(account_or_local or "").lower().split("@", 1)[0]
    return re.sub(r"[^a-z0-9]+", "-", local).strip("-")
