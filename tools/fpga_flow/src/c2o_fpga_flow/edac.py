"""EDAC on memories with periodic scrubbing (S6 Ch 5, 8 and 12).

Word model (S6 section 8.2.1): a memory of W words receives upsets at a total rate
lambda, uniformly over its bits; a word scrubbed every T seconds holds a Poisson
number of upsets with mean x = lambda T / W. A SEC-DED word is lost when it holds
two or more: P2 = 1 - e^-x (1 + x); uncorrectable words per second = W P2 / T,
approximately lambda^2 T / (2 W) for x << 1.

Symbol codes (Reed-Solomon over b-bit symbols, n symbols, t correctable): a symbol
is hit with probability p = 1 - exp(-b lambda_bit T); a word fails when more than t
symbols are hit: sum_{j>t} C(n, j) p^j (1-p)^(n-j).

Multiple-bit error rate of a memory read every t_acc (Sturesson et al. 2011, Eq. 1):
the paper's bound SEU^2 t_acc / N is the pair term without the factor 1/2.
"""
from __future__ import annotations

import math

import numpy as np

METHOD_STATUS = {"word_model": "validated (Sturesson et al. 2011 MBE estimate)",
                 "symbol_code": "engineering estimate"}


def p_ge(k: int, x: float) -> float:
    """P(N >= k) for N ~ Poisson(x), computed as a tail sum (no cancellation for small x)."""
    if k <= 0:
        return 1.0
    if x == 0:
        return 0.0
    if x > 30:
        return 1.0 - sum(math.exp(-x + j * math.log(x) - math.lgamma(j + 1)) for j in range(k))
    term = math.exp(-x + k * math.log(x) - math.lgamma(k + 1))
    total, j = 0.0, k
    while True:
        total += term
        j += 1
        term *= x / j
        if term < total * 1e-17:
            return total


def p_ge2(x: float) -> float:
    """P(at least two upsets in a word) = 1 - e^-x - x e^-x."""
    return p_ge(2, x)


def ue_rate(lam: float, words: float, period: float) -> float:
    """Uncorrectable SEC-DED words per second with a full scrub every ``period``."""
    return words * p_ge2(lam / words * period) / period


def ue_rate_approx(lam: float, words: float, period: float) -> float:
    return lam * lam * period / (2.0 * words)


def expected_ue(lam: float, words: float, period: float, duration: float) -> float:
    """Expected uncorrectable words over ``duration`` (period = duration: never scrubbed)."""
    return ue_rate(lam, words, period) * duration


def max_scrub_period(lam: float, words: float, target_rate: float) -> float:
    """Longest scrub period for ue_rate <= target_rate (exact Poisson form, bisection)."""
    lo, hi = 0.0, 2.0 * words * target_rate / (lam * lam) * 4.0 + 1.0
    while ue_rate(lam, words, hi) < target_rate:
        hi *= 2.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid == 0 or ue_rate(lam, words, mid) <= target_rate:
            lo = mid
        else:
            hi = mid
    return lo


def max_scrub_period_approx(lam: float, words: float, target_rate: float) -> float:
    return 2.0 * words * target_rate / (lam * lam)


def symbol_code_p_fail(p_symbol: float, symbols: int, correctable: int) -> float:
    return sum(math.comb(symbols, j) * p_symbol ** j * (1.0 - p_symbol) ** (symbols - j)
               for j in range(correctable + 1, symbols + 1))


def symbol_code_ue_rate(lam_bit: float, words: float, symbols: int, symbol_bits: int,
                        correctable: int, period: float) -> float:
    """Uncorrectable words per second for a symbol code scrubbed every ``period``."""
    p = -math.expm1(-symbol_bits * lam_bit * period)
    return words * symbol_code_p_fail(p, symbols, correctable) / period


def mbe_rate(seu_rate: float, words: float, t_access: float, convention: str = "poisson") -> float:
    """Multiple-bit errors per second of a memory read (and corrected) every t_access.

    ``poisson``: words * P(>=2 in t_access) / t_access (this tool's word model);
    ``pair_bound``: seu_rate^2 t_access / words (Sturesson et al. 2011, Eq. 1, conservative).
    """
    if convention == "poisson":
        return ue_rate(seu_rate, words, t_access)
    if convention == "pair_bound":
        return seu_rate * seu_rate * t_access / words
    raise ValueError("convention must be 'poisson' or 'pair_bound'")


# ---------------------------------------------------------------- scrub engine sizing
def scrub_engine(words: float, cycles_per_visit: int, clock_hz: float, period: float) -> dict:
    """Hardware scrubber visiting one word every cycles_per_visit + gap cycles."""
    t_pass = words * cycles_per_visit / clock_hz
    gap = period * clock_hz / words - cycles_per_visit
    return {"min_full_pass_s": t_pass, "gap_cycles": gap, "duty": t_pass / period}


def scrub_bandwidth(nbytes: float, period: float) -> float:
    """Bytes per second read by a scrub of ``nbytes`` every ``period``."""
    return nbytes / period


# ---------------------------------------------------------------- fault-injection campaign
def weight_distribution(k: int, bits: int) -> list[float]:
    """Distribution of the Hamming weight after k flips of uniformly random bits (repeats
    allowed, so a bit flipped twice is restored): a Markov chain on the weight."""
    p = [0.0] * (bits + 1)
    p[0] = 1.0
    for _ in range(k):
        q = [0.0] * (bits + 1)
        for w, pw in enumerate(p):
            if pw:
                if w < bits:
                    q[w + 1] += pw * (bits - w) / bits
                if w > 0:
                    q[w - 1] += pw * w / bits
        p = q
    return p


def p_flagged_exact(m: float, bits: int = 39, kmax: int = 60) -> tuple[float, float]:
    """P(word holds an even weight >= 2) and P(odd weight >= 3) after Poisson(m) random flips."""
    even = odd = 0.0
    pk = math.exp(-m)
    for k in range(0, kmax + 1):
        if k >= 2:
            wd = weight_distribution(k, bits)
            even += pk * sum(wd[w] for w in range(2, bits + 1, 2))
            odd += pk * sum(wd[w] for w in range(3, bits + 1, 2))
        pk *= m / (k + 1)
        if pk < 1e-300:
            break
    return even, odd


def scrub_campaign_expectation(depth: int, gap: int, p_ppm: float, visits: int,
                               cycles_per_visit: int = 4, word_bits: int = 39,
                               mc_samples: int = 400_000, seed: int = 3) -> dict:
    """Expected uncorrectable words of the S6 Ch 12 scrub-engine campaign.

    Upsets arrive with probability p_ppm per 10^6 cycles in the whole memory; the
    engine visits one word every cycles_per_visit + gap cycles. Three routes:
    closed form, Poisson P(>=2) per word per scrub period (an upper bound: two flips of
    the same bit cancel); exact, P(even Hamming weight >= 2) from the weight Markov
    chain (what a SEC-DED decoder flags); Monte Carlo of the same process (seeded).
    """
    period = depth * (cycles_per_visit + gap)
    m = p_ppm * 1e-6 * period / depth
    p2 = p_ge2(m)
    rng = np.random.default_rng(seed)
    k = rng.poisson(m, size=mc_samples)
    even2 = odd3 = 0
    for n in k[k >= 2]:
        bits = 0
        for b in rng.integers(0, word_bits, size=int(n)):
            bits ^= 1 << int(b)
        w = bin(bits).count("1")
        if w >= 2 and w % 2 == 0:
            even2 += 1
        elif w >= 3:
            odd3 += 1
    p_even = even2 / mc_samples
    p_ex, p_odd = p_flagged_exact(m, word_bits)
    return {"scrub_period_cycles": period, "m_per_word_per_period": m, "p_ge2_closed_form": p2,
            "expected_unc_closed_form": p2 * visits, "p_detected_exact": p_ex,
            "expected_unc_exact": p_ex * visits, "p_odd3_exact": p_odd,
            "p_detected_mc": p_even, "expected_unc_mc": p_even * visits,
            "mc_std_err": math.sqrt(even2) / mc_samples * visits, "p_odd3_mc": odd3 / mc_samples,
            "mc_samples": mc_samples, "seed": seed,
            "sigma": math.sqrt(max(p_ex * visits, 1e-300))}
