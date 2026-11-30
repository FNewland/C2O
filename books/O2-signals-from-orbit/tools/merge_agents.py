"""merge_agents.py — fold agent outputs into the rev 4 working copy.
    python3 tools/merge_agents.py D1 D2 ... [--dry]
For each agent folder /home/claude/sfo/agents/<id>/:
  * patches.json: apply each {"file","old","new"} to work/<file> if `old` occurs exactly once; log otherwise
  * svg/*.svg -> work/svgsrc/, svg/*.pdf -> work/svg/
  * plots/*.png -> work/fig/ (original kept as fig/_rev3/<name>.png)
Writes a log to agents/merge_log.txt. PNG tinting is a separate step (tools/tint_png.py).
"""
import json, os, shutil, sys, glob

AG = "/home/claude/sfo/agents"
W = "/home/claude/sfo/work"
dry = "--dry" in sys.argv
log = []
for aid in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = f"{AG}/{aid}"
    pj = f"{d}/patches.json"
    if os.path.exists(pj):
        try:
            patches = json.load(open(pj))
        except Exception as e:
            log.append(f"{aid}: patches.json unreadable: {e}"); patches = []
        for i, p in enumerate(patches):
            fn = os.path.join(W, p["file"])
            if not os.path.exists(fn):
                log.append(f"{aid}#{i}: MISSING FILE {p['file']}"); continue
            s = open(fn).read()
            n = s.count(p["old"])
            if n == 1:
                if not dry:
                    open(fn, "w").write(s.replace(p["old"], p["new"]))
                log.append(f"{aid}#{i}: applied {p['file']} — {p.get('why','')[:90]}")
            elif n == 0 and p["new"] in s:
                log.append(f"{aid}#{i}: already applied {p['file']}")
            else:
                log.append(f"{aid}#{i}: NOT APPLIED ({n} matches) {p['file']} — {p['old'][:70]!r}")
    for f in glob.glob(f"{d}/svg/*.svg"):
        if not dry: shutil.copy(f, f"{W}/svgsrc/")
        log.append(f"{aid}: svg source {os.path.basename(f)}")
    for f in glob.glob(f"{d}/svg/*.pdf"):
        if not dry: shutil.copy(f, f"{W}/svg/")
        log.append(f"{aid}: diagram {os.path.basename(f)}")
    for f in glob.glob(f"{d}/plots/*.png"):
        b = os.path.basename(f)
        if not os.path.exists(f"{W}/fig_src/{b}"):
            log.append(f"{aid}: plot {b} has no counterpart in fig/ (check name)"); continue
        if not dry:
            os.makedirs(f"{W}/fig_src/_rev3", exist_ok=True)
            if not os.path.exists(f"{W}/fig_src/_rev3/{b}"):
                shutil.copy(f"{W}/fig_src/{b}", f"{W}/fig_src/_rev3/{b}")
            shutil.copy(f, f"{W}/fig_src/{b}")
        log.append(f"{aid}: plot {b}")
open(f"{AG}/merge_log.txt", "a").write("\n".join(log) + "\n")
print("\n".join(l for l in log if "NOT APPLIED" in l or "MISSING" in l or "no counterpart" in l or "unreadable" in l))
print(len(log), "log lines;", sum("applied" in l and "NOT" not in l for l in log), "patches applied")
