import itertools

import pytest

from c2o_fpga_flow import models


def test_secded_eosat1_word_and_layout():
    assert models.secded_encode(0x0801C000) == 0x0500710012
    assert len(models.DATA_POS) == 32 and models.CHECK_POS == (1, 2, 4, 8, 16, 32)
    for w in models.random_words(50, 1, 0):
        c = models.secded_encode(w)
        assert models.secded_decode(c) == ("ok", w)
        assert bin(c).count("1") % 2 == 0


def test_secded_exhaustive_counts():
    r = models.secded_exhaustive(models.random_words(201, 5, 0x0801C000), 20)
    assert r == {"single_corrected": 7839, "double_flagged": 14820, "failures": 0,
                 "words_single": 201, "words_double": 20}


def test_secded_triple_errors_are_not_all_caught():
    c = models.secded_encode(0x12345678)
    st = [models.secded_decode(c ^ (1 << i) ^ (1 << j) ^ (1 << k))[0]
          for i, j, k in itertools.combinations(range(39), 3)]
    assert "corrected" in st and "double" not in st   # odd weight: miscorrected or detected


def test_watchdog_model_closed_form():
    bites = models.watchdog_bites(30, 5, [12, 22, 32, 42, 106], 130)
    assert bites == [(74, False), (104, False), (108, True)]
    # silence after the last valid kick (sampled at edge 43): bite reported 30 + 1 edges later
    assert bites[0][0] - 1 - 43 == 30 and bites[1][0] - bites[0][0] == 30
    assert models.watchdog_bites(30, 5, [], 50) == [(33, False)]


@pytest.mark.parametrize("states,bits", [(360_000_000, 29), (65536, 16), (65537, 17)])
def test_watchdog_sizing(states, bits):
    s = models.watchdog_sizing(states / 12e6, 0.5, 12e6)
    assert s["counter_bits"] == bits and s["flip_flops"] == bits + 2
    assert 2 ** (bits - 1) < states <= 2 ** bits
