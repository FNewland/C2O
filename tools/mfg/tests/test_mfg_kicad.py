"""KiCad import: the XML route (kicad-cli, run as an external GPL program) and the CSV route agree.
Skips cleanly when kicad-cli is not installed (tested with KiCad 7.0.11 on 2026-12-04)."""
import shutil
import subprocess
import uuid

import pytest

from c2o_mfg.importers import _group_rows, read_kicad_csv, read_kicad_xml

SYMBOL = """  (symbol (lib_id "Device:R") (at {x} 50 0) (unit 1) (in_bom yes) (on_board yes) (dnp {dnp})
    (uuid {uid})
    (property "Reference" "{ref}" (at {x} 48 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{value}" (at {x} 52 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at {x} 50 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "~" (at {x} 50 0) (effects (font (size 1.27 1.27)) hide))
    (property "MPN" "{mpn}" (at {x} 50 0) (effects (font (size 1.27 1.27)) hide))
    (instances (project "t" (path "/{root}" (reference "{ref}") (unit 1)))))
"""
HEAD = """(kicad_sch (version 20230121) (generator eeschema)
  (uuid {root})
  (paper "A4")
  (lib_symbols
    (symbol "Device:R" (pin_numbers hide) (pin_names (offset 0)) (in_bom yes) (on_board yes)
      (property "Reference" "R" (at 2.032 0 90) (effects (font (size 1.27 1.27))))
      (property "Value" "R" (at 0 0 90) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at -1.778 0 90) (effects (font (size 1.27 1.27)) hide))
      (property "Datasheet" "~" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
      (symbol "R_0_1" (rectangle (start -1.016 -2.54) (end 1.016 2.54) (stroke (width 0.254) (type default)) (fill (type none))))
      (symbol "R_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "1" (effects (font (size 1.27 1.27)))))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.27 1.27)))) (number "2" (effects (font (size 1.27 1.27))))))))
"""
PARTS = [("R1", "10k", "Resistor_SMD:R_0603_1608Metric", "RCP0603W10K0GEA"),
         ("R2", "10k", "Resistor_SMD:R_0603_1608Metric", "RCP0603W10K0GEA"),
         ("R3", "10k", "Resistor_SMD:R_0603_1608Metric", "RCP0603W10K0GEA"),
         ("R4", "1k", "Resistor_SMD:R_0603_1608Metric", "RCP0603W1K00GEA"),
         ("R5", "1k", "Resistor_SMD:R_0805_2012Metric", "")]


def test_xml_and_csv_routes_agree(tmp_path):
    exe = shutil.which("kicad-cli")
    if exe is None:
        pytest.skip("kicad-cli not installed")
    root = str(uuid.UUID(int=1))
    body = HEAD.format(root=root) + "".join(
        SYMBOL.format(x=20 + 10 * i, dnp="no", uid=uuid.UUID(int=100 + i), ref=r, value=v, fp=f, mpn=m, root=root)
        for i, (r, v, f, m) in enumerate(PARTS)) + ")\n"
    sch = tmp_path / "t.kicad_sch"
    sch.write_text(body, encoding="utf-8")
    xml = tmp_path / "t.xml"
    ver = subprocess.run([exe, "version"], capture_output=True, text=True, timeout=60).stdout.strip()
    sub = ["sch", "export", "python-bom"] if ver.startswith("7.") else ["sch", "export", "netlist", "--format", "kicadxml"]
    r = subprocess.run([exe, *sub, "-o", str(xml), str(sch)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not xml.exists():
        pytest.skip(f"kicad-cli {ver} could not export: {r.stderr[:200]}")
    # the CSV route: the same design written as kicad-cli 'sch export bom' (KiCad 8/9 default columns + MPN)
    csv = tmp_path / "t.csv"
    csv.write_text('"Refs","Value","Footprint","Qty","DNP","MPN"\n'
                   '"R1-R3","10k","Resistor_SMD:R_0603_1608Metric","3","","RCP0603W10K0GEA"\n'
                   '"R4","1k","Resistor_SMD:R_0603_1608Metric","1","","RCP0603W1K00GEA"\n'
                   '"R5","1k","Resistor_SMD:R_0805_2012Metric","1","",""\n', encoding="utf-8")
    imp = {"parent": "BRD", "prefix": "BRD"}
    px, lx = _group_rows(read_kicad_xml(xml), imp, "xml")
    pc, lc = _group_rows(read_kicad_csv(csv), imp, "csv")
    assert {(ln.pn, ln.qty, tuple(ln.refdes)) for ln in lx} == {(ln.pn, ln.qty, tuple(ln.refdes)) for ln in lc}
    assert {ln.pn: ln.qty for ln in lx} == {"BRD-RCP0603W10K0GEA": 3, "BRD-RCP0603W1K00GEA": 1,
                                             "BRD-1K-R-0805-2012METRIC": 1}
