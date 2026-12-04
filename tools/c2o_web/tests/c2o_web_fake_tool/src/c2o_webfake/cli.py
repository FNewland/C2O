"""c2o-webfake run --input case.yaml [--out DIR] [--plot] [--format md] [--lang en|fr]"""
import argparse
import base64
import sys
from pathlib import Path

from .cases import run_case

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def main(argv=None):
    p = argparse.ArgumentParser(prog="c2o-webfake")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--input", required=True)
    r.add_argument("--out")
    r.add_argument("--plot", action="store_true")
    r.add_argument("--format", default="md")
    r.add_argument("--lang", default="en")
    a = p.parse_args(argv)
    res = run_case(a.input, None, a.lang)
    lines = [f"# {res.title}", "", "## Checks", ""]
    lines += [f"- **{'pass' if c.passed else 'FAIL'}** {c.name}: {c.detail}" for c in res.checks]
    md = "\n".join(lines) + "\n"
    print(md)
    if a.out:
        out = Path(a.out)
        (out / f"{res.kind}_result.md").write_text(md, encoding="utf-8")
        (out / "NUMBERS.md").write_text(
            "| Label | Value | Unit |\n|---|---|---|\n" + "".join(
                f"| {k} | {v} | - |\n" for k, v in res.scalars.items()), encoding="utf-8")
        if a.plot:
            (out / f"webfake_{res.kind}.png").write_bytes(PNG)
    return 0 if res.passed else 1


if __name__ == "__main__":
    sys.exit(main())
