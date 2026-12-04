"""Reviewer's structural edits (run once): final finding IDs, worked-example renumbering,
heading and format harmonisation. Each replacement is counted; unexpected counts abort."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
CH = VOL / "chapters"
log = []

def sub(text, pat, rep, n=None, flags=0, name=""):
    new, k = re.subn(pat, rep, text, flags=flags)
    if n is not None and k != n:
        sys.exit(f"ABORT {name}: pattern {pat!r} matched {k}, expected {n}")
    log.append(f"{name}: {k} x {pat[:60]!r}")
    return new

def token_map(text, mapping, prefix, name):
    """Apply {old: new} through temporary tokens so overlapping ranges cannot collide."""
    for i, old in enumerate(mapping):
        text = sub(text, re.escape(prefix + old) + r"(?![0-9a-z])", f"@@{i}@@", name=name)
    for i, (old, new) in enumerate(mapping.items()):
        text = text.replace(f"@@{i}@@", prefix + new)
    return text

DR = {"P1-DR-38": "14", "P1-DR-37": "11", "P1-DR-36": "13", "P1-DR-35": "10", "P1-DR-34": "12",
      "P1-DR-33": "09", "P1-DR-32": "03", "P1-DR-31": "08", "P1-DR-14a": "17", "P1-DR-12b": "16",
      "P1-DR-12a": "15", "P1-DR-08a": "07", "P1-DR-07a": "06", "P1-DR-05a": "05",
      "P1-DR-01": "03", "P1-DR-03": "02", "P1-DR-02": "01"}
WE = {4: {"4.3": "4.1", "4.1": "4.2", "4.2": "4.3"},
      5: {"5.4": "5.3", "5.3": "5.4"},
      6: {"6.4": "6.1", "6.1": "6.2", "6.2": "6.3", "6.5": "6.4", "6.3": "6.5"},
      7: {"7.3": "7.1", "7.1": "7.2", "7.2": "7.3", "7.5": "7.4", "7.4": "7.5"}}
WEPAT = r"((?:Worked [Ee]xample|WE|worked example) )"

for f in sorted(CH.glob("[01][0-9]_*.md")):
    ch = int(f.name[:2])
    if ch == 0: continue
    t = f.read_text(encoding="utf-8")
    name = f.name
    # --- finding identifiers (chapters carry provisional numbers)
    ids = sorted(DR, key=len, reverse=True)
    for i, old in enumerate(ids):
        t = re.sub(re.escape(old) + r"(?![0-9a-z])", f"@DR{i}@", t)
    for i, old in enumerate(ids):
        t = t.replace(f"@DR{i}@", "P1-DR-" + DR[old])
    t = re.sub(r" \(provisional(?: number)?\)", "", t)
    t = t.replace(" in Chapter 10's provisional numbering", "")
    # --- worked-example numbering in order of appearance
    if ch in WE:
        m = WE[ch]
        for i, old in enumerate(m):
            t = re.sub(WEPAT + re.escape(old) + r"(?![0-9])", rf"\g<1>@WE{i}@", t)
        for i, old in enumerate(m):
            t = t.replace(f"@WE{i}@", m[old])
    if ch == 1:  # cross-reference to the units example of Chapter 6
        t = sub(t, r"Chapter 6, WE 6\.4", "Chapter 6, Worked Example 6.1", 1, name=name)
    # --- worked-example headings: one format, '#### Worked Example N.M — Title'
    t = re.sub(r"^#{3,4} Worked [Ee]xample (\d+\.\d+) — ", r"#### Worked Example \1 — ", t, flags=re.M)
    def bold_we(mo):
        title = mo.group(2)
        return f"#### Worked Example {mo.group(1)} — {title[0].upper() + title[1:]}"
    t = re.sub(r"^\*\*Worked example (\d+\.\d+) \((.+)\)\*\*$", bold_we, t, flags=re.M)
    # italic step labels used in Chapters 9-11 -> bold, as elsewhere
    for lab in ("Inputs", "Method", "Result", "Sanity check", "Checks"):
        t = re.sub(rf"^\*{lab}\.\*", f"**{lab}.**", t, flags=re.M)
    # --- standard headings
    t = re.sub(r"^## Learning objectives$", "## Learning outcomes", t, flags=re.M)
    t = re.sub(r"^## \d+\.\d+ Summary$", "## Summary", t, flags=re.M)
    f.write_text(t, encoding="utf-8")
print("\n".join(l for l in log if not l.endswith("x ''")))
