"""House-style scan (drafting brief section 6). Prints every hit with file and line, and em-dash
density per 1000 words of running text (headings, captions, tables, source lines and finding
titles excluded)."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
files = sorted((VOL / "chapters").glob("*.md"))
STOCK = r"\b(crucial|vital|pivotal|robust|seamless(?:ly)?|leverag\w*|landscape|realm|foster\w*|underscore\w*|holistic|nuanced|myriad|paramount|genuine(?:ly)?|truly|quietly|silently|delve\w*|tapestry|testament)\b"
CHECKS = {
 "reversal 'not ... but'": r"\bnot\b[^.;:]{1,60}\bbut\b",
 "reversal 'is not ... it is'": r"\b(?:is|are|was) not\b[^.]{0,80}[;,—] (?:it|they) (?:is|are)\b",
 "reversal ', not '": r", not (?:a |an |the |just |only )?\w+",
 "label-colon reveal": r"(?:^|\. )(?:The (?:lesson|point|key|answer|catch|result|upshot|takeaway|moral)|Key (?:insight|point|idea)|Bottom line|In short|Put simply|Note)[^.]{0,20}:",
 "think-about-it": r"Think about it|Consider this\.",
 "announced count": r"\b(?:Two|Three|Four|Five|Six|Seven)\s+(?:\w+\s+){0,3}(?:follow|emerge|matter|things|reasons|lessons|rules|points|features|ways|questions|effects|problems|steps|cases|options|consequences|items|families|facts|limitations|routes|kinds)\b",
 "summary closer": r"(?:^|\. )(?:That|This) (?:is|was) (?:why|what|how|the point|the reason)\b",
 "stock word": STOCK,
 "US spelling": r"\b\w+(?:iz(?:e|es|ed|ing|ation|ations|er|ers))\b|\b(?:color\w*|behavior\w*|center\w*|fiber\w*|meter\b|meters\b|modeling|labeled|traveled|analyze\w*|catalog\b|defense|gray|program\b(?! ?code))",
 "slogan/aphorism cue": r"(?:^|\. )(?:Simple\.|Period\.|Full stop\.|And that matters\.)",
}
ALLOW_US = {"size", "sizes", "sized", "sizing", "prize", "seize", "capsize", "oversize", "oversized", "resize", "resized", "undersized", "upsized", "citizen", "citizens", "maize", "baize"}
total = 0
dash_rows = []
for f in files:
    lines = f.read_text(encoding="utf-8").split("\n")
    words = dashes = 0
    in_code = False
    for n, ln in enumerate(lines, 1):
        if ln.startswith("```"): in_code = not in_code; continue
        if in_code: continue
        s = re.sub(r"`[^`]*`", " ", ln)
        s = re.sub(r"\$[^$]*\$", " ", s)
        s = re.sub(r"\[[A-Z][^\]]*\]", " ", s)
        running = not (s.startswith("#") or s.startswith("**Figure") or s.startswith("**Table") or s.startswith("|")
                       or s.startswith("*[Source") or s.startswith("![") or s.startswith("> **Design-review")
                       or s.startswith("---") or s.startswith("title:") or s.startswith("**Worked"))
        if running:
            words += len(s.split()); dashes += s.count("—")
            if s.count("—") >= 4:
                print(f"{f.name}:{n}: two dash pairs in one line")
        for name, pat in CHECKS.items():
            for m in re.finditer(pat, s, flags=0 if name in ("label-colon reveal","summary closer","slogan/aphorism cue") else re.I):
                w = m.group(0)
                if name == "US spelling" and w.lower() in ALLOW_US: continue
                if name == "stock word" and w.lower() == "robust" and re.search(r"robust (?:to|against|estimat|statistic)", s, re.I): continue
                total += 1
                a = max(0, m.start() - 60)
                print(f"{f.name}:{n}: [{name}] …{s[a:m.end()+40].strip()}…")
    if words:
        dash_rows.append((f.name, words, dashes, 1000 * dashes / words))
print(f"\nTOTAL HITS {total}")
print("\nEm-dash density in running text (per 1000 words):")
W = D = 0
for r in dash_rows:
    W += r[1]; D += r[2]
    print(f"  {r[0]:<45} {r[1]:>6} words {r[2]:>3} dashes {r[3]:5.2f}")
print(f"  {'ALL':<45} {W:>6} words {D:>3} dashes {1000*D/W:5.2f}")
