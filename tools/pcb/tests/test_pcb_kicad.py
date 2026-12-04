"""KiCad files: project, rules, coupon board; kicad-cli fabrication outputs read back."""
import json

import pytest

from pcb_testutil import EXAMPLES, MM, needs_kicad_cli
from c2o_pcb import gerber as G
from c2o_pcb import kicad as K
from c2o_pcb import sexpr
from c2o_pcb.cases import run_case


@pytest.fixture(scope="module")
def traces():
    return run_case(EXAMPLES / "pdm_traces.yaml")


def test_rules_project_and_coupon_parse(traces):
    files = traces.files
    pro = json.loads(files["pdm_traces.kicad_pro"])
    names = [c["name"] for c in pro["net_settings"]["classes"]]
    assert "PWR_IN" in names and pro["net_settings"]["netclass_patterns"][0]["pattern"] == "VBUS_IN"
    dru = files["pdm_traces.kicad_dru"]
    w_in = next(c for c in traces._classes if c.name == "PWR_IN").width_m
    assert dru.startswith("(version 1)") and f"(constraint track_width (min {w_in*1e3:.4g}mm))" in dru
    pcb = sexpr.parse(files["pdm_traces_coupon.kicad_pcb"])
    assert pcb[0] == "kicad_pcb" and sexpr.find(pcb, "setup") is not None
    tracks = K.board_tracks(files["pdm_traces_coupon.kicad_pcb"])
    want = {c.nets[0]: c.width_m for c in traces._classes}
    assert {t["net"]: t["width_m"] for t in tracks} == pytest.approx(want, abs=1e-9)
    # every coupon track meets its own class: no finding
    assert K.check_tracks(files["pdm_traces_coupon.kicad_pcb"], traces._classes) == []


def test_check_tracks_finds_narrow_track(traces):
    w_in = next(c for c in traces._classes if c.name == "PWR_IN").width_m
    text = traces.files["pdm_traces_coupon.kicad_pcb"].replace(f"(width {round(w_in*1e3, 4)})", "(width 1.0)")
    found = K.check_tracks(text, traces._classes)
    assert {f["net"] for f in found} == {"VBUS_IN", "VBUS_PDM"}


@needs_kicad_cli()
def test_coupon_fab_round_trip(traces, tmp_path):
    pcb = tmp_path / "coupon.kicad_pcb"
    pcb.write_text(traces.files["pdm_traces_coupon.kicad_pcb"], encoding="utf-8")
    man = K.export_fab(pcb, tmp_path / "fab")
    assert man["version"] and len(man["files"]) >= 8
    fab = tmp_path / "fab"
    widths = {}
    for f in fab.glob("*.g*"):
        if f.suffix in (".gtl", ".gbl") or f.suffix.startswith(".g") and f.suffix[2:].isdigit():
            for net, d in G.read_gerber(f.read_text(encoding="utf-8")).draws.items():
                widths.setdefault(net, set()).update(d)
    for c in traces._classes:
        got = widths[c.nets[0]]
        assert len(got) == 1 and next(iter(got)) == pytest.approx(c.width_m, abs=1e-6), c.name
    drill = G.read_excellon((fab / "coupon.drl").read_text(encoding="utf-8"))
    assert len(drill) == 1
    (d, hits), = drill.items()
    assert d == pytest.approx(0.4 * MM, abs=1e-6) and hits == len(traces._classes)
    job = json.loads((fab / "coupon-job.gbrjob").read_text(encoding="utf-8"))
    assert job["GeneralSpecs"]["LayerNumber"] == 6
    assert job["GeneralSpecs"]["BoardThickness"] == pytest.approx(1.61, abs=1e-3)
    assert any(m.get("Material") == "polyimide" for m in job["MaterialStackup"])


@needs_kicad_cli()
def test_drc_needs_kicad_8(tmp_path, traces):
    pcb = tmp_path / "c.kicad_pcb"
    pcb.write_text(traces.files["pdm_traces_coupon.kicad_pcb"], encoding="utf-8")
    v = K.cli_version()
    if v[0] < 8:
        with pytest.raises(K.KicadUnavailable, match="KiCad 8"):
            K.run_drc(pcb, tmp_path)
    else:   # pragma: no cover - depends on the installed KiCad
        rep = K.run_drc(pcb, tmp_path)
        assert "report" in rep


def test_gerber_reader_on_handwritten_file():
    text = ("%FSLAX46Y46*%\n%MOMM*%\n%ADD10C,0.250000*%\n%ADD11C,1.500000*%\nD10*\n%TO.N,A*%\n"
            "X0Y0D02*\nX10000000Y0D01*\n%TD*%\nD11*\n%TO.N,B*%\nX0Y5000000D02*\nX0Y15000000D01*\n%TD*%\nM02*\n")
    g = G.read_gerber(text)
    (wa, la), = g.draws["A"].items()
    (wb, lb), = g.draws["B"].items()
    assert (wa, la, wb, lb) == pytest.approx((0.25e-3, 10e-3, 1.5e-3, 10e-3))
