#!/usr/bin/env python3
"""House-style scan (DRAFTING_BRIEF section 6) of all S8 chapter files."""
import re, sys
from pathlib import Path
CH = Path(__file__).resolve().parents[1] / "chapters"
STOCK = r"\b(crucial|vital|pivotal|robust|robustly|seamless(ly)?|leverag\w*|landscape|realm|foster\w*|underscore\w*|holistic|nuanced|myriad|paramount|genuine(ly)?|truly|quietly|silently)\b"
PAT = {
 "reversal_not_but": r"\bnot\b[^.;:]{1,60}?\bbut\b",
 "reversal_is_not_it_is": r"\bis not\b[^.]{1,80}?[;—–-]\s*it is\b",
 "comma_not": r", not (a |an |the )?\w+",
 "label_colon": r"(^|\. )(The (lesson|point|key|catch|answer|result|trick|upshot)|Key (insight|point)|In short|Bottom line|The short version)\s*:",
 "announced_count": r"\b(Two|Three|Four|Five|Six|Seven) (things|rules|reasons|lessons|questions|points|ideas|facts|steps|problems|consequences)\b",
 "summary_closer": r"\b(That|This) is (why|what|how)\b",
 "think_about_it": r"Think about it",
 "stock": STOCK,
 "us_spelling": r"\b(\w+iz(e|es|ed|ing|ation|ations)|color\w*|behavior\w*|modeling|modeled|center(s|ed)?|analyz\w+|favor\w*|labor\b|meter(s)?\b|fiber|defense|license[sd]?\b|licensing)\b",
}
SKIP_US = {"size","sizes","sized","sizing","seize","prize","citizen","citizens","maximize"}  # handled below
def prose(lines):
    for i, l in enumerate(lines, 1):
        t = l.strip()
        if not t or t.startswith(("#", "![", "|", "**Figure", "**Table", "*[Source", "$$", "```")): continue
        yield i, l
def main():
    tot = {}
    files = sorted(CH.glob("*.md")) if len(sys.argv) < 2 else [Path(a) for a in sys.argv[1:]]
    for f in files:
        lines = f.read_text(encoding="utf-8").splitlines()
        words, dashes = 0, 0
        for i, l in prose(lines):
            l2 = re.sub(r"\$[^$]*\$|`[^`]*`", " ", l)
            words += len(l2.split()); dashes += l2.count("—")
            for k, p in PAT.items():
                for m in re.finditer(p, l2, flags=re.I if k not in ("label_colon",) else 0):
                    w = m.group(0)
                    if k == "us_spelling":
                        wl = w.lower()
                        if wl in SKIP_US or wl.startswith(("siz","seiz","priz","citiz")): continue
                        if wl in ("license","licensed","licenses","licensing") : continue  # noun/verb: checked by hand
                        if wl.startswith("meter") or wl in ("center","centers","centered"): pass
                    tot[k] = tot.get(k, 0) + 1
                    print(f"{f.name}:{i}: [{k}] …{l2[max(0,m.start()-50):m.end()+50].strip()}…")
        print(f"## {f.name}: {words} prose words, {dashes} em dashes, {1000*dashes/max(words,1):.2f} per 1000")
    print("TOTALS", tot)
main()
