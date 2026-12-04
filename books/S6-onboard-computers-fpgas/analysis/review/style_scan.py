"""Reviewer: house-style scan of S6 chapters (brief section 6)."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
STOCK = r"\b(crucial|vital|pivotal|robust(?:ly|ness)?|seamless(?:ly)?|leverag\w*|landscape|realm|foster\w*|underscor\w*|holistic|nuanced|myriad|paramount|genuine(?:ly)?|truly|quietly|silently|delve\w*|tapestry|testament)\b"
PATS = {
 "reversal not..but": r"\bnot\b[^.;:]{1,80}?\bbut\b",
 "is not..it is": r"\b(is|are|was) not\b[^.]{0,80}[.;—–-]\s*(it|they|this) (is|are|was)\b",
 ", not ": r", not\b",
 "label-colon": r"(^|\. )(The (lesson|point|key|catch|answer|trick|upshot|takeaway|result|moral|bottom line)|Key (insight|point|idea)|In short|Put simply|Bottom line)\s*:",
 "think about it": r"Think about it",
 "announced count": r"\b(Three|Four|Five|Two|Six|Seven) (rules|things|lessons|points|reasons|ideas|steps|questions|principles|facts|ways|habits)\b",
 "summary closer": r"\b(That is why|This is why|That is what|This is what|That's why|Which is why)\b",
 "stock": STOCK,
 "US spelling": r"\b(\w+iz(e|es|ed|ing|ation|ations)|color\w*|behavior\w*|center(s|ed)?|modeling|modeled|analyze\w*|fiber|defense|favor\w*|labor\b|meter(s)?\b|honor\w*|catalog\b|program(me)? (?=x)|licens(e) (?=x))\b",
}
ALLOW_IZ = {"size","sizes","sized","sizing","resize","resized","capsize","prize","seize","seized","seizing","oversize","oversized","undersized","undersize","downsize","maize","citizen","citizens","synthesize","synthesized"}
def body_lines(t):
    for i, line in enumerate(t.splitlines(), 1):
        s = line.strip()
        if s.startswith("#") or s.startswith("![") or s.startswith("**Figure") or s.startswith("**Table") or s.startswith("|") or s.startswith("*[Source") or s.startswith("```"):
            yield i, line, False
        else:
            yield i, line, True
tot = {}
files = sorted((VOL/"chapters").glob("*.md")) if len(sys.argv) < 2 else [Path(a) for a in sys.argv[1:]]
incode=False
for p in files:
    t = p.read_text()
    words = 0; dashes = 0
    for i, line, prose in body_lines(t):
        if line.strip().startswith("```"): incode = not incode; continue
        if incode: continue
        if prose:
            plain = re.sub(r"`[^`]*`|\$[^$]*\$", "", line)
            words += len(plain.split()); dashes += plain.count("—")
        else:
            plain = re.sub(r"`[^`]*`|\$[^$]*\$", "", line)
        for k, pat in PATS.items():
            if k in ("reversal not..but", "is not..it is", ", not ", "summary closer", "label-colon", "announced count") and not prose: continue
            for m in re.finditer(pat, plain, re.I if k in ("stock","US spelling") else 0):
                w = m.group(0)
                if k == "US spelling":
                    wl = w.lower()
                    if wl in ALLOW_IZ or wl.startswith(("siz","resiz","prize","seiz","citiz")) or "yosys" in wl: continue
                    if re.match(r"(meters?)$", wl):  # instrument "meter" ok only if compound; flag
                        pass
                if k == "stock" and w.lower().startswith("robust") : pass
                tot[k] = tot.get(k, 0) + 1
                print(f"{p.name}:{i}: [{k}] …{plain[max(0,m.start()-60):m.end()+60].strip()}…")
    print(f"## {p.name}: {words} prose words, {dashes} em dashes in prose, {1000*dashes/max(words,1):.2f}/1000")
print("TOTALS", tot)
