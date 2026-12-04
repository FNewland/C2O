#!/usr/bin/env python3
"""L2 Chapter 2 -- extract the in-orbit objects from a GCAT currentcat.tsv snapshot.

GCAT (General Catalog of Artificial Space Objects, J. C. McDowell, CC BY 4.0,
https://planet4589.org/space/gcat/) is the open catalogue used for the shell densities of
Chapter 2. The derived file currentcat.tsv (https://planet4589.org/space/gcat/tsv/derived/
currentcat.tsv, ~14 MB) carries the CURRENT perigee, apogee and inclination of every object
(column ODate gives the orbit epoch); satcat.tsv carries the orbit at registration, which
for recent launches is the injection orbit and must not be used for shell densities. This
script keeps the objects whose ExpandedStatus is 'In Earth orbit' and the columns the chapter
uses, and writes analysis/data/gcat_inorbit_20261201.csv (CC BY 4.0, attribution in the
header line).

Usage: python3 ch02_gcat_extract.py PATH/TO/currentcat.tsv
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def num(s):
    s = s.strip().rstrip("?").strip()
    try:
        return float(s)
    except ValueError:
        return ""


def main(path):
    out = HERE / "data" / "gcat_inorbit_20261201.csv"
    n = 0
    with open(path, encoding="utf-8", errors="replace") as fh, \
            open(out, "w", newline="", encoding="utf-8") as fo:
        fo.write("# Extract of GCAT currentcat.tsv (J. C. McDowell, CC BY 4.0, planet4589.org/space/gcat),"
                 " file header 'Updated 2026 Dec  1 0052:48'; ExpandedStatus 'In Earth orbit' only\n")
        w = csv.writer(fo)
        w.writerow(["jcat", "type", "perigee_km", "apogee_km", "inc_deg", "odate"])
        for row in csv.reader(fh, delimiter="\t"):
            if not row or row[0].startswith("#") or len(row) < 21:
                continue
            if row[12].strip() != "In Earth orbit":
                continue
            w.writerow([row[0].strip(), row[5].strip(), num(row[16]), num(row[18]), num(row[20]),
                        row[14].strip()])
            n += 1
    print(f"wrote {n} in-orbit objects to {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/dl_gcat/currentcat.tsv")
