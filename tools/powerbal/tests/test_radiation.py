"""Equivalent-fluence tables and remaining factors."""
import math

import pytest

from c2o_powerbal import radiation as R
from c2o_powerbal.datafiles import ChecksumError, verify_all


def test_manifest_checksums():
    assert all(verify_all().values())


def test_checksum_refuses_a_changed_table(tmp_path, monkeypatch):
    import c2o_powerbal.datafiles as dfm
    (tmp_path / "anspaugh1996_gaas.yaml").write_text("x: 1\n", encoding="utf-8")
    (tmp_path / "MANIFEST.yaml").write_text((dfm.DATA / "MANIFEST.yaml").read_text(encoding="utf-8"),
                                            encoding="utf-8")
    monkeypatch.setattr(dfm, "DATA", tmp_path)
    dfm.manifest.cache_clear()
    try:
        with pytest.raises(ChecksumError):
            dfm.verify("anspaugh1996_gaas.yaml")
    finally:
        dfm.manifest.cache_clear()


def test_table_nodes_are_returned_exactly():
    doc = R.tables()
    t = doc["thickness_cm"]
    for kind in ("e_max", "p_pmax"):
        for j in range(1, 8):
            got = R.annual_fluence(kind, t[j], 463e3, math.radians(90.0))
            assert got == pytest.approx(doc["tables"][90][kind][463][j], rel=1e-12)
    # retrograde orbit = prograde 180 - i
    assert R.annual_fluence("e_max", t[2], 500e3, math.radians(97.39)) == pytest.approx(
        R.annual_fluence("e_max", t[2], 500e3, math.radians(82.61)), rel=1e-12)


def test_loglog_between_nodes_is_bounded():
    doc = R.tables()
    t = doc["thickness_cm"]
    mid = math.sqrt(t[3] * t[4])
    v = R.annual_fluence("p_pmax", mid, 463e3, math.radians(80))
    lo, hi = sorted(doc["tables"][80]["p_pmax"][463][3:5])
    assert lo <= v <= hi
    assert v == pytest.approx(math.sqrt(lo * hi), rel=1e-12)   # geometric mean at the log midpoint


def test_remaining_factor_fits_and_inverse():
    assert R.remaining_factor("Pmax", 1e15) == pytest.approx(0.78302, abs=1e-5)     # S3 ch. 4 P_RF_Pmax_ASEC_1e15
    assert R.remaining_factor("Pmax", 1e12) == R.remaining_factor("Pmax", 1e13)      # floor
    phi = R.fluence_for_rf("Pmax", 0.95)
    assert phi == pytest.approx(6.0244e13, rel=1e-3)                                # S3 P_phi_for_RF095_ASEC
    assert R.remaining_factor("Pmax", phi) == pytest.approx(0.95, abs=1e-9)
    with pytest.raises(ValueError):
        R.remaining_factor("Pmax", 1e17)


def test_anspaugh_worked_interpolation():
    assert R.interp_linear(13.9, 12, 1.56e16, 20, 6.26e15) == pytest.approx(1.34e16, rel=0.002)
