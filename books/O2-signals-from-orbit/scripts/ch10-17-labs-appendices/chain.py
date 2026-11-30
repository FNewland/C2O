"""The ch15 transmit/receive chain: LSB-first bytes, HDLC bit stuffing, NRZI (0 = change), G3RUH scrambler."""
import numpy as np
def bytes_to_bits(bs):
    return np.array([(b >> i) & 1 for b in bs for i in range(8)], dtype=np.uint8)
def stuff(bits):
    out = []; run = 0
    for b in bits:
        out.append(int(b)); run = run + 1 if b else 0
        if run == 5: out.append(0); run = 0
    return np.array(out, np.uint8)
def nrzi_enc(d, level=0):
    out = np.empty(len(d), np.uint8)
    for i, b in enumerate(d):
        if b == 0: level ^= 1
        out[i] = level
    return out
def nrzi_dec(r, prev=0):
    r = np.asarray(r, np.uint8); p = np.concatenate([[prev], r[:-1]]).astype(np.uint8)
    return (1 - (r ^ p)).astype(np.uint8)
def scramble(d):
    s = np.zeros(len(d), np.uint8); reg = [0] * 17      # reg[k-1] = s[n-k]
    for i, b in enumerate(d):
        o = int(b) ^ reg[11] ^ reg[16]; s[i] = o; reg = [o] + reg[:-1]
    return s
def descramble(r):
    r = np.asarray(r, np.uint8); out = np.zeros(len(r), np.uint8); reg = [0] * 17
    for i, b in enumerate(r):
        out[i] = int(b) ^ reg[11] ^ reg[16]; reg = [int(b)] + reg[:-1]
    return out
# the real 82-byte T-MicroSat-2 frame of Worked example 16.6 (FCS included)
FRAME = bytes.fromhex(
    "a8a49e9c8ea6e0a8a49e9c4064e103f0"
    "ca1101330a050151000121dbf93d2222"
    "0000000000000000000000000000" "1111"
    "11000002010" "1aa6b7c620d0a64" "00032c"
    "00000000000000000000000000000000"
    "b64d")
assert len(FRAME) == 82, len(FRAME)
