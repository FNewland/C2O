"""Cycle-level reference models: the second implementation that HDL simulations are
compared with (TOOL_MAP principle 7).

* ``watchdog_bites``: windowed watchdog with the stimulus timing of the S6 Ch 12
  testbench (stimulus assigned at edge n is sampled by the DUT at edge n+1; a bite
  registered at an edge is reported at the next edge).
* ``secded_encode`` / ``secded_decode``: extended Hamming SEC-DED (39,32), check bits
  at Hamming positions 1, 2, 4, 8, 16, 32 of a 38-position word, data LSB first in the
  other positions, overall even parity in codeword bit 0 (Hamming 1950; S6 Ch 5).
* ``watchdog_sizing``: counter width and register count of a watchdog in cycles.
"""
from __future__ import annotations

import itertools
import math
import random

# ---------------------------------------------------------------- watchdog


def watchdog_bites(timeout: int, window: int, kicks, n_end: int,
                   reset_cycles: int = 2) -> list[tuple[int, bool]]:
    """Report cycles of (bite, early) for a windowed watchdog driven like tb_wdt.vhd."""
    kicks = set(int(k) for k in kicks)
    cnt, kick, rst = 0, 0, 1
    bite_reg = early_reg = 0
    out: list[tuple[int, bool]] = []
    for n in range(n_end):
        if bite_reg:
            out.append((n, bool(early_reg)))
        nb = ne = 0
        if rst:
            cnt = 0
        elif kick:
            if cnt < window:
                nb = ne = 1
            cnt = 0
        elif cnt == timeout - 1:
            cnt, nb = 0, 1
        else:
            cnt += 1
        bite_reg, early_reg = nb, ne
        rst = 1 if n < reset_cycles else 0
        kick = 1 if n in kicks else 0
    return out


def watchdog_sizing(timeout_s: float, window_s: float, clock_hz: float,
                    extra_registers: int = 2) -> dict:
    """Timeout and window in cycles, counter width ceil(log2(timeout)), registers."""
    t = round(timeout_s * clock_hz)
    w = round(window_s * clock_hz)
    bits = math.ceil(math.log2(t))
    return {"timeout_cycles": t, "window_cycles": w, "counter_bits": bits,
            "flip_flops": bits + extra_registers}


# ---------------------------------------------------------------- SEC-DED (39,32)
NPOS = 38
CHECK_POS = (1, 2, 4, 8, 16, 32)
DATA_POS = tuple(p for p in range(1, NPOS + 1) if p & (p - 1))


def _syndrome(c: int) -> int:
    s = 0
    for p in range(1, NPOS + 1):
        if (c >> p) & 1:
            s ^= p
    return s


def secded_encode(word: int) -> int:
    c = 0
    for i, p in enumerate(DATA_POS):
        if (word >> i) & 1:
            c |= 1 << p
    s = _syndrome(c)
    for k in CHECK_POS:
        if s & k:
            c |= 1 << k
    if bin(c).count("1") & 1:
        c |= 1
    return c


def secded_data(c: int) -> int:
    return sum(((c >> p) & 1) << i for i, p in enumerate(DATA_POS))


def secded_decode(c: int) -> tuple[str, int]:
    """Return (status, corrected data). Status: ok, corrected, double, detected."""
    s = _syndrome(c)
    odd = bin(c).count("1") & 1
    if s == 0 and not odd:
        return "ok", secded_data(c)
    if odd:
        if s == 0:
            return "corrected", secded_data(c ^ 1)
        if s <= NPOS:
            return "corrected", secded_data(c ^ (1 << s))
        return "detected", secded_data(c)
    return "double", secded_data(c)


def secded_exhaustive(words, double_words: int | None = None) -> dict:
    """Every single error on ``words`` and every double error on the first
    ``double_words`` of them; counts of corrected, flagged and failures."""
    words = list(words)
    nd = len(words) if double_words is None else double_words
    single = double = fail = 0
    for w in words:
        cw = secded_encode(w)
        for i in range(39):
            st, d = secded_decode(cw ^ (1 << i))
            if st == "corrected" and d == w:
                single += 1
            else:
                fail += 1
    for w in words[:nd]:
        cw = secded_encode(w)
        for i, j in itertools.combinations(range(39), 2):
            st, _ = secded_decode(cw ^ (1 << i) ^ (1 << j))
            if st == "double":
                double += 1
            else:
                fail += 1
    return {"single_corrected": single, "double_flagged": double, "failures": fail,
            "words_single": len(words), "words_double": nd}


def random_words(n: int, seed: int, first: int | None = None) -> list[int]:
    rng = random.Random(seed)
    out = [first] if first is not None else []
    while len(out) < n:
        out.append(rng.getrandbits(32))
    return out
