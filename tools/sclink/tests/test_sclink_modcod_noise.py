"""Bit error rate, coded symbol rate and occupied bandwidth; receiver noise and antenna temperature."""
import math

import numpy as np
import pytest
from scipy.integrate import quad

from c2o_sclink import antenna as A
from c2o_sclink import modcod as M
from c2o_sclink import noise as N


def test_ber_closed_form_against_gaussian_tail():
    for ebn0_db in (0.0, 4.0, 9.6, 12.0):
        x = math.sqrt(2 * 10 ** (ebn0_db / 10))
        tail = quad(lambda u: math.exp(-u * u / 2) / math.sqrt(2 * math.pi), x, np.inf)[0]   # Q(x), route 2
        assert M.ber_bpsk(ebn0_db) == pytest.approx(tail, rel=1e-8)
    assert M.ber_bpsk(9.6) == pytest.approx(9.736e-6, rel=1e-3)        # S8 N2 check (3)
    assert M.required_ebn0_db(1e-5) == pytest.approx(9.59, abs=0.005)  # S8 ch. 5: 9.59 dB
    assert M.ber_bpsk(M.required_ebn0_db(1e-6)) == pytest.approx(1e-6, rel=1e-9)


def test_symbol_rates_and_bandwidth_match_s8():
    # S8 NUMBERS S1 (no ASM) and ch. 5 (with the 4-byte ASM per 1275-byte codeblock)
    for rate, mod, code, rs_book, bw_book, rs_asm in ((1000, "BPSK", "CONV_RS", 2303.5, 3.11, 2310.7),
                                                      (16000, "BPSK", "CONV_RS", 36856.4, 49.76, 36972.0),
                                                      (128000, "QPSK", "RS", 73712.7, 99.51, 73944.0)):
        sch = M.coding_scheme(code)
        rs_ = M.channel_symbol_rate(rate, mod, sch["rs"], (1115, 1107), sch["conv_rate"])
        assert rs_ == pytest.approx(rs_book, abs=0.1)
        assert M.occupied_bandwidth_hz(rs_, 0.35) / 1e3 == pytest.approx(bw_book, abs=0.005)
        with_asm = M.channel_symbol_rate(rate, mod, sch["rs"], (1115, 1107), sch["conv_rate"], asm_bytes=4,
                                         codeblock_bytes=1275)
        assert with_asm == pytest.approx(rs_asm, abs=0.1)
    # by hand: 1000 x 255/223 x 1115/1107 x 2
    assert M.channel_symbol_rate(1000, "BPSK") == pytest.approx(1000 * 255 / 223 * 1115 / 1107 * 2)


def test_coding_table_from_ccsds_and_checksum():
    assert M.coding_gain_db("CONV")[0] == 5.5
    assert M.coding_gain_db("CONV_RS")[0] == 7.5
    with pytest.raises(KeyError):
        M.coding_gain_db("TURBO")
    from c2o_sclink.datafiles import verify_all
    assert all(verify_all().values())


def test_noise_two_reference_planes():
    t_in = N.tsys(290.0, 0.5, 3.5, "input")
    t_port = N.tsys(290.0, 0.5, 3.5, "port")
    lin = 10 ** 0.05
    assert t_port == pytest.approx(lin * t_in, rel=1e-12)             # same G/T at either plane
    assert N.gt_dbk(3.0 - 0.5, t_in) == pytest.approx(N.gt_dbk(3.0, t_port), abs=1e-12)
    assert t_in == pytest.approx(649.2, abs=0.05) and t_port == pytest.approx(728.4, abs=0.1)   # S8 WE 3.2
    assert N.gt_dbk(3.0, t_port) == pytest.approx(-25.62, abs=0.005)
    assert N.nf_to_temp(3.5) == pytest.approx(359.2, abs=0.05)
    assert N.temp_to_nf(N.nf_to_temp(2.7)) == pytest.approx(2.7)
    assert N.tsys(290.0, 0.0, 3.5) == pytest.approx(290.0 + N.nf_to_temp(3.5))   # zero-loss limit
    assert N.sensitivity_dbm(t_in, 4000, 9.6) == pytest.approx(-124.86, abs=0.01)   # S8 uses k = -228.6
    assert N.noise_density_dbm_hz(290.0) == pytest.approx(-173.98, abs=0.01)


def test_friis_cascade():
    t = N.friis([(18.0, N.nf_to_temp(1.2)), (0.0, N.nf_to_temp(10.0))])
    assert t == pytest.approx(133.7, abs=0.05)                         # S8 WE 3.2 Friis check
    assert N.temp_to_nf(t) == pytest.approx(1.65, abs=0.005)
    # a passive loss at T0 ahead of a stage adds its loss in dB to the noise figure
    l_db = 1.8
    t2 = N.friis([(-l_db, N.loss_noise_temp(l_db)), (18.0, N.nf_to_temp(1.2)), (0.0, N.nf_to_temp(10.0))])
    assert N.temp_to_nf(t2) == pytest.approx(l_db + N.temp_to_nf(t), abs=1e-9)


def test_antenna_temperature_limits_and_s8():
    q = A.cosq_q(6.5)
    pat = lambda th: A.cosq(th, q, -10.0)
    nad = N.antenna_temperature(pat, 513e3, 6371e3, "nadir")
    zen = N.antenna_temperature(pat, 513e3, 6371e3, "zenith")
    assert nad["t_ant_k"] == pytest.approx(245.8, abs=0.05) and zen["t_ant_k"] == pytest.approx(18.3, abs=0.05)
    assert nad["earth_fraction"] == pytest.approx(0.842, abs=0.0005)
    same = N.antenna_temperature(pat, 513e3, 6371e3, "nadir", 290.0, 290.0)
    assert same["t_ant_k"] == pytest.approx(290.0, rel=1e-12)          # uniform brightness limit
    # an isotropic antenna sees the Earth in proportion to its solid angle
    iso = N.antenna_temperature(lambda th: np.ones_like(th), 513e3, 6371e3, "nadir", 1.0, 0.0, n=200001)
    rho = math.asin(6371 / 6884)
    assert iso["t_ant_k"] == pytest.approx((1 - math.cos(rho)) / 2, rel=1e-6)
