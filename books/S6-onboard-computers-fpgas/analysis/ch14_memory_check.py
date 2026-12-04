#!/usr/bin/env python3
"""S6 Ch 14 WE14.3 -- a PUS service 6 memory check run against the simulator and recomputed on
the ground, and what a CRC-16 check over a long block can and cannot see.

Route 1: the SimulationEngine (application booted) receives MEM_LOAD of a 16-byte patch into
  application image B (0x00180000, rw) and MEM_CHECK (6,9) over 0x00180000 + 65535 bytes; the
  TM(6,10) report carries address(4), length(2), CRC(2).
Route 2: the ground rebuilds the same 65535 bytes from memory/memory_map.yaml (fill_kind
  address_high: byte = (addr >> 8) & 0xFF) plus the patch, and computes CRC-16/CCITT-FALSE
  (poly 0x1021, preset 0xFFFF) with binascii.crc_hqx (an implementation independent of the
  simulator's ecss_packet.crc16_ccitt).
Then: request count to check a 512 KiB image with the uint16 length field of the catalogue;
the multiplicative order of x modulo the primitive factor of the CRC-16 generator, and a
demonstration that two bit errors that far apart in a 65535-byte block leave the CRC unchanged.
"""
import binascii, json, logging, math, os, struct, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
SIM = HERE.parents[2] / "sim"
for pkg in ("smo-common", "smo-simulator"):
    sys.path.insert(0, str(SIM / "packages" / pkg / "src"))
_SCR = Path(__file__).resolve().parent / "_scratch"; _SCR.mkdir(exist_ok=True)  # keep dumps inside the volume
os.environ.setdefault("SMO_DUMP_DIR", tempfile.mkdtemp(prefix="s6ch14m_", dir=_SCR))
logging.disable(logging.WARNING)
import yaml  # noqa
from smo_simulator.engine import SimulationEngine  # noqa
R = {}
mm = yaml.safe_load((SIM / "configs/eosat1/memory/memory_map.yaml").read_text())
R["limits"] = mm["limits"]
eng = SimulationEngine(SIM / "configs/eosat1", speed=1.0)
def tc(svc, sub, data):
    r = eng._dispatcher.dispatch(svc, sub, data, None)
    assert r.error is None, r.error
    return r
tc(8, 1, bytes([55]))
for _ in range(20):
    eng._tick_once(1.0)
ADDR, LEN = 0x00180000, 0xFFFF
patch = bytes(range(0xA0, 0xB0))
tc(6, 2, bytes([1]) + struct.pack(">I", ADDR + 0x100) + patch)
resp = tc(6, 9, bytes([1]) + struct.pack(">IH", ADDR, LEN))
pkt = bytes(resp[0])
key = struct.pack(">IH", ADDR, LEN)
i = pkt.find(key)
crc_sc = struct.unpack(">H", pkt[i + 6:i + 8])[0]
img = bytearray(((ADDR + k) >> 8) & 0xFF for k in range(LEN))
img[0x100:0x110] = patch
crc_ground = binascii.crc_hqx(bytes(img), 0xFFFF)
R["crc_spacecraft"] = f"0x{crc_sc:04X}"
R["crc_ground"] = f"0x{crc_ground:04X}"
R["match"] = crc_sc == crc_ground
img2 = bytearray(img); img2[0x105] ^= 0x01
R["crc_ground_one_bit_flipped"] = f"0x{binascii.crc_hqx(bytes(img2), 0xFFFF):04X}"
# requests needed for a 512 KiB image
img_size = 0x80000
R["max_length_uint16"] = 0xFFFF
R["requests_512KiB_uint16"] = math.ceil(img_size / 0xFFFF)
R["requests_512KiB_if_1MiB_allowed"] = math.ceil(img_size / mm["limits"]["max_check_bytes"])
R["max_check_bytes_reachable"] = mm["limits"]["max_check_bytes"] <= 0xFFFF
# CRC-16 generator 0x11021 = (x+1) * p(x); order of x modulo p(x)
G = 0x11021
def pmod(a, m):
    dm = m.bit_length() - 1
    while a and a.bit_length() - 1 >= dm:
        a ^= m << (a.bit_length() - 1 - dm)
    return a
def pdiv(a, m):
    q = 0; dm = m.bit_length() - 1
    while a and a.bit_length() - 1 >= dm:
        s = a.bit_length() - 1 - dm; q |= 1 << s; a ^= m << s
    return q, a
q, rem = pdiv(G, 0b11)
assert rem == 0
R["primitive_factor"] = hex(q)
order = None
x = 1
for n in range(1, 70000):
    x = pmod(x << 1, q)
    if x == 1:
        order = n; break
R["order_of_x_mod_p"] = order
R["max_bits_HD4"] = order - 16 if order else None
R["max_bytes_HD4"] = (order - 16) // 8 if order else None
# demonstration: flip two bits 'order' apart in the 65535-byte block; CRC unchanged?
bits = LEN * 8
b1 = 1000
b2 = b1 + order
img3 = bytearray(img)
for b in (b1, b2):
    img3[b // 8] ^= 0x80 >> (b % 8)
R["two_bit_errors_apart_bits"] = order
R["crc_two_bit_errors"] = f"0x{binascii.crc_hqx(bytes(img3), 0xFFFF):04X}"
R["two_bit_error_undetected"] = binascii.crc_hqx(bytes(img3), 0xFFFF) == crc_ground
R["block_bits"] = bits
R["pairs_undetected_in_block"] = sum(bits - k * order for k in range(1, bits // order + 1) if k * order < bits)  # pairs k*order apart
R["pairs_total_in_block"] = bits * (bits - 1) // 2
R["fraction_double_undetected"] = R["pairs_undetected_in_block"] / R["pairs_total_in_block"]
# CRC-32 (zlib) on the same corrupted block for comparison
R["loads_512KiB_at_max_load"] = math.ceil(img_size / mm["limits"]["max_load_bytes"])
R["crc32_detects_same_pair"] = binascii.crc32(bytes(img3)) != binascii.crc32(bytes(img))
(HERE / "results_ch14_memcheck.json").write_text(json.dumps(R, indent=1))
print(json.dumps(R, indent=1))
