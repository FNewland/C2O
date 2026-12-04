#!/usr/bin/env python3
"""S7 Ch. 12 -- golden reference models for the EOSAT-1 FPGA functions (E-1), checked
against the CCSDS definitions and against the simulator's Python models, plus a GHDL
run of the two VHDL listings printed in the chapter (WE12.2, §12.6).

Reference definitions (CCSDS, verified 2026-12-01, SOURCES.md):
  CRC-16 of the packet error control / FECF: CRC-16/CCITT, polynomial 0x1021, preset
    0xFFFF (the simulator's ecss_packet.crc16_ccitt); standard check value of the
    nine ASCII octets "123456789" is 0x29B1.
  Pseudo-randomiser, short (255-bit) sequence: h(x) = x^8+x^7+x^5+x^3+1, all-ones
    start, first 40 bits 1111 1111 0100 1000 0000 1110 1100 0000 1001 1010
    (CCSDS 131.0-B-5 §10.4.3, Note 2).
  ASM 0x1ACFFC1D (CCSDS 131.0-B-5 §9.3).
  BCH(63,56) for CLTU codeblocks: g(x) = x^7+x^6+x^2+1, parity bits COMPLEMENTED,
    filler bit 0 (CCSDS 231.0-B-4 §3.2-3.3); start EB90, tail C5C5C5C5C5C5C579.
  RS(255,223): F(x) = x^8+x^7+x^2+x+1, g(x) = prod_{j=112}^{143}(x - alpha^(11j)),
    dual-basis representation, interleave I in {1,2,3,4,5,8} (CCSDS 131.0-B-5 §4.3).

Each reference is implemented here from the definition, checked against the printed
standard value, then compared with the simulator module (sim/packages/smo-rfsim and
smo-common), which is imported read-only.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-rfsim" / "src"))

out = {}


def rec(k, v, note=""):
    out[k] = {"value": v, "note": note}


# ------------------------------------------------------------------ CRC-16
def crc16_bitwise(data: bytes, crc=0xFFFF):
    for byte in data:
        for i in range(7, -1, -1):
            fb = ((crc >> 15) & 1) ^ ((byte >> i) & 1)
            crc = (crc << 1) & 0xFFFF
            if fb:
                crc ^= 0x1021
    return crc


TABLE = []
for b in range(256):
    c = b << 8
    for _ in range(8):
        c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    TABLE.append(c)


def crc16_table(data: bytes, crc=0xFFFF):
    for byte in data:
        crc = ((crc << 8) & 0xFFFF) ^ TABLE[((crc >> 8) ^ byte) & 0xFF]
    return crc


from smo_common.protocol.ecss_packet import crc16_ccitt as sim_crc  # noqa: E402

msg = b"123456789"
rec("crc_check_bitwise", f"0x{crc16_bitwise(msg):04X}", "LFSR, one bit per step")
rec("crc_check_table", f"0x{crc16_table(msg):04X}", "byte table, second route")
rec("crc_check_sim", f"0x{sim_crc(msg):04X}", "smo_common.protocol.ecss_packet.crc16_ccitt")
rec("crc_check_expected", "0x29B1", "CRC-16/CCITT-FALSE check value")
import random  # noqa: E402
random.seed(3)
agree = all(crc16_bitwise(d) == crc16_table(d) == sim_crc(d)
            for d in (bytes(random.randrange(256) for _ in range(random.randrange(1, 300)))
                      for _ in range(500)))
rec("crc_random_agree", agree, "500 random messages, three implementations")
# residue property: CRC over message || CRC = 0
m2 = msg + crc16_bitwise(msg).to_bytes(2, "big")
rec("crc_residue", f"0x{crc16_bitwise(m2):04X}", "CRC over message+CRC is zero")


# ------------------------------------------------------------------ randomiser
def randomiser_bits(n):
    a = [1] * 8
    while len(a) < n:
        k = len(a) - 8
        a.append(a[k + 7] ^ a[k + 5] ^ a[k + 3] ^ a[k])
    return a[:n]


def to_bytes(bits):
    return bytes(int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits) // 8 * 8, 8))


ref_seq = to_bytes(randomiser_bits(255 * 8))
printed = "1111111101001000000011101100000010011010"
rec("rand_first5", ref_seq[:5].hex().upper(), "reference implementation")
rec("rand_matches_standard", "".join(map(str, randomiser_bits(40))) == printed,
    "CCSDS 131.0-B-5 §10.4.3 Note 2")
bits = randomiser_bits(255 * 3)
rec("rand_period_255", bits[:255] == bits[255:510] and bits[:100] != bits[1:101], "period")
from smo_rfsim.ccsds import scrambler  # noqa: E402
sim_seq = scrambler.CCSDS_SEQUENCE[:255]
rec("rand_sim_first5", sim_seq[:5].hex().upper(), "smo_rfsim.ccsds.scrambler")
rec("rand_sim_agree", sim_seq == ref_seq, "")
rec("rand_sim_first_diff_octet", next((i for i in range(255) if sim_seq[i] != ref_seq[i]), None), "")


# long randomiser (Problem 12.1 answer check): h(x) = x^17 + x^14 + 1, initial state and
# first 40 bits as printed in CCSDS 131.0-B-5 §10.4 (fetched 2026-12-01)
init17 = [int(c) for c in "11000111000111000"]
printed17 = "0001110001110001101110010001101110101001"
a17 = init17[:]
while len(a17) < 80:
    k = len(a17) - 17
    a17.append(a17[k + 14] ^ a17[k])
seq17 = "".join(map(str, a17))
rec("rand17_printed_offset", seq17.find(printed17),
    "printed bits = a_(k+offset) of the recurrence a_(k+17) = a_(k+14) xor a_k from the initial state")

# ------------------------------------------------------------------ BCH
def bch_parity_ref(info7: bytes) -> int:
    sr = 0
    for byte in info7:
        for i in range(7, -1, -1):
            fb = ((byte >> i) & 1) ^ ((sr >> 6) & 1)
            sr = (sr << 1) & 0x7F
            if fb:
                sr ^= 0x45          # x^6 + x^2 + 1 taps of g(x) = x^7+x^6+x^2+1
    return ((~sr & 0x7F) << 1) | 0  # complemented parity, filler 0


from smo_rfsim.ccsds import bch as sim_bch  # noqa: E402

zero = bytes(7)
rec("bch_ref_zero", f"0x{bch_parity_ref(zero):02X}", "all-zero information: parity 0x7F complemented, filler 0")
rec("bch_sim_zero", f"0x{sim_bch._bch_parity(zero):02X}", "simulator")
random.seed(5)
blocks = [bytes(random.randrange(256) for _ in range(7)) for _ in range(1000)]
n_agree = sum(1 for b in blocks if bch_parity_ref(b) == sim_bch._bch_parity(b))
rec("bch_agree_of_1000", n_agree, "random codeblocks")
# relation: sim parity = ref with the 7 parity bits complemented and filler = ~p0
rel = all(((sim_bch._bch_parity(b) >> 1) ^ (bch_parity_ref(b) >> 1)) == 0x7F for b in blocks)
rec("bch_sim_is_uncomplemented", rel, "the simulator omits the complement; its filler bit is not held at 0")
# code property check of the reference remainder: info*x^7 + remainder divisible by g
def poly_mod(val, nbits, g=0b11000101, gdeg=7):
    for i in range(nbits - 1, gdeg - 1, -1):
        if (val >> i) & 1:
            val ^= g << (i - gdeg)
    return val
ok = True
for b in blocks[:200]:
    info = int.from_bytes(b, "big")
    rem = (~(bch_parity_ref(b) >> 1)) & 0x7F
    ok &= poly_mod((info << 7) | rem, 63) == 0
rec("bch_divisible_check", ok, "c(x) = i(x)x^7 + r(x) is a multiple of g(x)")


# ------------------------------------------------------------------ RS(255,223)
PRIM = 0x187
EXP = [0] * 512
LOG = [0] * 256
x = 1
for i in range(255):
    EXP[i] = x
    LOG[x] = i
    x <<= 1
    if x & 0x100:
        x ^= PRIM
for i in range(255, 512):
    EXP[i] = EXP[i - 255]


def gmul(a, b):
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def poly_mul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] ^= gmul(a, b)
    return r


g = [1]
for j in range(112, 144):
    g = poly_mul(g, [1, EXP[(11 * j) % 255]])     # (x + alpha^(11j)), highest power first
rec("rs_g_degree", len(g) - 1, "")
rec("rs_g_palindromic", g == g[::-1], "g_i = g_(32-i)")
coeffs = g[1:]                                     # g_31 .. g_0 feedback taps (monic)
distinct = sorted(set(c for c in coeffs if c != 1))
rec("rs_distinct_nonunit_taps", len(distinct), "constant multipliers needed with sharing")


def rs_encode(msg):
    reg = [0] * 32
    for m in msg:
        fb = m ^ reg[0]
        reg = [reg[i + 1] ^ gmul(fb, g[i + 1]) for i in range(31)] + [gmul(fb, g[32])]
    return list(msg) + reg


def poly_eval(cw, a):
    y = 0
    for c in cw:
        y = gmul(y, a) ^ c
    return y


random.seed(9)
msg223 = [random.randrange(256) for _ in range(223)]
cw = rs_encode(msg223)
rec("rs_roots_zero", all(poly_eval(cw, EXP[(11 * j) % 255]) == 0 for j in range(112, 144)),
    "codeword vanishes at all 32 roots (second method)")


def mul_matrix(c):
    cols = [gmul(c, 1 << k) for k in range(8)]
    return [[(cols[k] >> r) & 1 for k in range(8)] for r in range(8)]


def xor_count(c):
    return sum(max(0, sum(row) - 1) for row in mul_matrix(c))


xors_shared = sum(xor_count(c) for c in distinct)
xors_unshared = sum(xor_count(c) for c in coeffs if c != 1)
rec("rs_xor_mult_shared", xors_shared, f"2-input XORs, {len(distinct)} shared constant multipliers")
rec("rs_xor_mult_unshared", xors_unshared, "2-input XORs, one multiplier per tap")
rec("rs_xor_adders", 31 * 8, "register-to-register additions")
rec("rs_ff", 32 * 8, "parity register flip-flops")
rec("rs_xor_feedback", 8, "message + register-0 addition")
from smo_rfsim.ccsds import reed_solomon as sim_rs  # noqa: E402
sim_cw = list(sim_rs.encode(bytes(msg223)))
rec("rs_sim_agree", sim_cw == cw, "simulator codec (reedsolo default field 0x11D, no dual basis)")
rec("rs_sim_roots", all(poly_eval(sim_cw, EXP[(11 * j) % 255]) == 0 for j in range(112, 144)),
    "does the simulator codeword satisfy the CCSDS code?")

# ------------------------------------------------------------------ VHDL + GHDL
VHDL_CRC = r'''library ieee;
use ieee.std_logic_1164.all;

entity crc16_ccitt is
  port (clk, rst, en : in  std_logic;              -- en: one data octet this clock
        din          : in  std_logic_vector(7 downto 0);
        crc          : out std_logic_vector(15 downto 0));
end entity;

architecture rtl of crc16_ccitt is
  signal r : std_logic_vector(15 downto 0) := x"FFFF";
begin
  process (clk)
    variable v : std_logic_vector(15 downto 0);
    variable fb : std_logic;
  begin
    if rising_edge(clk) then
      if rst = '1' then
        r <= x"FFFF";                              -- preset per the PEC definition
      elsif en = '1' then
        v := r;
        for i in 7 downto 0 loop                   -- unrolled into XOR logic
          fb := v(15) xor din(i);
          v  := v(14 downto 0) & '0';
          if fb = '1' then
            v := v xor x"1021";                    -- x^16 + x^12 + x^5 + 1
          end if;
        end loop;
        r <= v;
      end if;
    end if;
  end process;
  crc <= r;
end architecture;
'''

VHDL_RAND = r'''library ieee;
use ieee.std_logic_1164.all;

entity ccsds_rand8 is
  port (clk, start, en : in  std_logic;            -- start at each frame (after ASM)
        rbit           : out std_logic);           -- XOR this with the data bit
end entity;

architecture rtl of ccsds_rand8 is
  signal s : std_logic_vector(7 downto 0) := (others => '1');
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if start = '1' then
        s <= (others => '1');                      -- all-ones state
      elsif en = '1' then
        s <= (s(7) xor s(5) xor s(3) xor s(0)) & s(7 downto 1);  -- h(x)
      end if;
    end if;
  end process;
  rbit <= s(0);
end architecture;
'''

VHDL_TB = r'''library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity tb is end entity;

architecture sim of tb is
  signal clk, rst, en, st, ren, rb : std_logic := '0';
  signal din : std_logic_vector(7 downto 0);
  signal crc : std_logic_vector(15 downto 0);
  type bytes_t is array (natural range <>) of std_logic_vector(7 downto 0);
  constant msg : bytes_t := (x"31", x"32", x"33", x"34", x"35", x"36", x"37", x"38", x"39");
  constant rnd : bytes_t := (x"FF", x"48", x"0E", x"C0", x"9A");
begin
  u1 : entity work.crc16_ccitt port map (clk, rst, en, din, crc);
  u2 : entity work.ccsds_rand8 port map (clk, st, ren, rb);
  clk <= not clk after 25 ns;                      -- 20 MHz
  process
    variable b : std_logic_vector(7 downto 0);
  begin
    rst <= '1'; st <= '1'; wait until rising_edge(clk); rst <= '0'; st <= '0';
    for i in msg'range loop
      din <= msg(i); en <= '1'; wait until rising_edge(clk);
    end loop;
    en <= '0'; wait until rising_edge(clk);
    assert crc = x"29B1" report "CRC check value wrong" severity failure;
    report "CRC16 = " & to_hstring(crc);
    ren <= '1';
    for i in rnd'range loop
      for k in 7 downto 0 loop
        wait for 1 ns; b(k) := rb; wait until rising_edge(clk);
      end loop;
      assert b = rnd(i) report "randomiser octet wrong" severity failure;
      report "RAND octet = " & to_hstring(b);
    end loop;
    report "ALL CHECKS PASSED";
    std.env.finish;
  end process;
end architecture;
'''

ghdl = shutil.which("ghdl")
_WORK = Path(__file__).resolve().parent / "_ghdl_work"  # keep scratch files inside the volume
_WORK.mkdir(exist_ok=True)
if ghdl:
    with tempfile.TemporaryDirectory(dir=_WORK) as d:
        dp = Path(d)
        for name, txt in (("crc16.vhd", VHDL_CRC), ("rand8.vhd", VHDL_RAND), ("tb.vhd", VHDL_TB)):
            (dp / name).write_text(txt)
        cmds = [[ghdl, "-a", "--std=08", f] for f in ("crc16.vhd", "rand8.vhd", "tb.vhd")]
        cmds += [[ghdl, "-e", "--std=08", "tb"], [ghdl, "-r", "--std=08", "tb"]]
        log = ""
        okv = True
        for c in cmds:
            p = subprocess.run(c, cwd=d, capture_output=True, text=True)
            log += p.stdout + p.stderr
            okv &= p.returncode == 0
        ver = subprocess.run([ghdl, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    rec("ghdl_version", ver, "")
    rec("ghdl_pass", okv and "ALL CHECKS PASSED" in log, "")
    rec("ghdl_log", [l.split("(report note): ")[-1] for l in log.splitlines() if "report note" in l], "")
else:
    rec("ghdl_pass", "ghdl not installed", "")

VHDL_WD = r'''library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity fpga_watchdog is
  generic (CLK_PER_MS : positive := 20_000;        -- 20 MHz [E-1]
           TIMEOUT_MS : positive := 60_000;        -- 60 s [E-5]
           N_SWITCH   : positive := 3);            -- resets before unit switch
  port (clk, por    : in  std_logic;               -- por: power-on reset
        wr          : in  std_logic;               -- processor write strobe
        wdata       : in  std_logic_vector(15 downto 0);
        obc_reset   : out std_logic;               -- to the processor reset
        switch_unit : out std_logic);              -- to the OBC-A/B selector
end entity;

architecture rtl of fpga_watchdog is
  type state_t is (ARMED, RESET_PULSE, SWITCH, HOLD);
  signal st     : state_t := ARMED;
  signal pre    : natural range 0 to CLK_PER_MS - 1 := 0;
  signal ms     : natural range 0 to TIMEOUT_MS := 0;
  signal expect : std_logic_vector(15 downto 0) := x"A55A";
  signal nres   : natural range 0 to N_SWITCH := 0;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if por = '1' then
        st <= ARMED; pre <= 0; ms <= 0; nres <= 0; expect <= x"A55A";
      else
        case st is
          when ARMED =>
            if wr = '1' and wdata = expect then      -- valid kick
              ms <= 0; pre <= 0; expect <= not expect;
            elsif wr = '1' then                      -- wrong key: fail at once
              ms <= TIMEOUT_MS;
            elsif pre = CLK_PER_MS - 1 then
              pre <= 0;
              if ms < TIMEOUT_MS then ms <= ms + 1; end if;
            else
              pre <= pre + 1;
            end if;
            if ms = TIMEOUT_MS then
              if nres + 1 = N_SWITCH then st <= SWITCH;
              else st <= RESET_PULSE; end if;
              nres <= nres + 1;
            end if;
          when RESET_PULSE =>                        -- one clock here; stretch outside
            st <= ARMED; ms <= 0; pre <= 0; expect <= x"A55A";
          when SWITCH =>
            st <= HOLD;
          when HOLD =>                               -- wait for power-on reset
            null;
        end case;
      end if;
    end if;
  end process;
  obc_reset   <= '1' when st = RESET_PULSE or st = SWITCH else '0';
  switch_unit <= '1' when st = SWITCH or st = HOLD else '0';
end architecture;
'''

VHDL_WD_TB = r'''library ieee;
use ieee.std_logic_1164.all;

entity tb_wd is end entity;

architecture sim of tb_wd is
  signal clk, por, wr, rst_o, sw_o : std_logic := '0';
  signal wdata : std_logic_vector(15 downto 0) := (others => '0');
  signal nrst : natural := 0;
begin
  dut : entity work.fpga_watchdog
    generic map (CLK_PER_MS => 4, TIMEOUT_MS => 10, N_SWITCH => 3)
    port map (clk, por, wr, wdata, rst_o, sw_o);
  clk <= not clk after 25 ns;
  count : process (clk) begin
    if rising_edge(clk) and rst_o = '1' then nrst <= nrst + 1; end if;
  end process;
  stim : process
    variable key : std_logic_vector(15 downto 0) := x"A55A";
  begin
    por <= '1'; wait until rising_edge(clk); wait for 1 ns; por <= '0';
    for k in 1 to 20 loop                            -- kick every 8 ms: must survive
      for c in 1 to 32 loop wait until rising_edge(clk); end loop;
      wait for 1 ns; wr <= '1'; wdata <= key; wait until rising_edge(clk);
      wait for 1 ns; wr <= '0'; key := not key;
    end loop;
    assert nrst = 0 report "reset despite valid kicks" severity failure;
    report "valid kicks: no reset";
    wait for 1 ns; wr <= '1'; wdata <= x"1234"; wait until rising_edge(clk);
    wait for 1 ns; wr <= '0';
    for c in 1 to 5 loop wait until rising_edge(clk); end loop;
    assert nrst = 1 report "wrong key did not reset" severity failure;
    report "wrong key: reset";
    for c in 1 to 200 loop wait until rising_edge(clk); end loop;   -- no kicks at all
    assert sw_o = '1' report "no unit switch after 3 resets" severity failure;
    report "three resets: unit switch, resets = " & integer'image(nrst);
    report "WATCHDOG CHECKS PASSED";
    std.env.finish;
  end process;
end architecture;
'''

if ghdl:
    with tempfile.TemporaryDirectory(dir=_WORK) as d:
        (Path(d) / "wd.vhd").write_text(VHDL_WD)
        (Path(d) / "tbwd.vhd").write_text(VHDL_WD_TB)
        logw, okw = "", True
        for c in ([ghdl, "-a", "--std=08", "wd.vhd"], [ghdl, "-a", "--std=08", "tbwd.vhd"],
                  [ghdl, "-e", "--std=08", "tb_wd"], [ghdl, "-r", "--std=08", "tb_wd"]):
            pr = subprocess.run(c, cwd=d, capture_output=True, text=True)
            logw += pr.stdout + pr.stderr
            okw &= pr.returncode == 0
    rec("ghdl_wd_pass", okw and "WATCHDOG CHECKS PASSED" in logw, "")
    rec("ghdl_wd_log", [l.split("(report note): ")[-1] for l in logw.splitlines() if "report note" in l]
        or logw.splitlines()[-5:], "")

VERILOG_CRC = r'''module crc16_ccitt (input wire clk, rst, en,
                    input wire [7:0] din,
                    output reg [15:0] crc);
  integer i;
  reg [15:0] v;
  always @(posedge clk) begin
    if (rst) crc <= 16'hFFFF;
    else if (en) begin
      v = crc;
      for (i = 7; i >= 0; i = i - 1)
        v = {v[14:0], 1'b0} ^ ((v[15] ^ din[i]) ? 16'h1021 : 16'h0000);
      crc <= v;
    end
  end
endmodule
'''

VERILOG_TB = r'''module tb;
  reg clk = 0, rst = 1, en = 0; reg [7:0] din; wire [15:0] crc;
  reg [7:0] msg [0:8]; integer k;
  crc16_ccitt u (.clk(clk), .rst(rst), .en(en), .din(din), .crc(crc));
  always #25 clk = ~clk;
  initial begin
    msg[0]="1"; msg[1]="2"; msg[2]="3"; msg[3]="4"; msg[4]="5";
    msg[5]="6"; msg[6]="7"; msg[7]="8"; msg[8]="9";
    @(posedge clk); #1 rst = 0;
    for (k = 0; k < 9; k = k + 1) begin din = msg[k]; en = 1; @(posedge clk); #1; end
    en = 0; @(posedge clk); #1;
    if (crc == 16'h29B1) $display("VERILOG CRC16 = %h PASS", crc); else $display("FAIL %h", crc);
    $finish;
  end
endmodule
'''
iv = shutil.which("iverilog")
if iv:
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "crc.v").write_text(VERILOG_CRC)
        (Path(d) / "tb.v").write_text(VERILOG_TB)
        p1 = subprocess.run([iv, "-o", "sim.out", "crc.v", "tb.v"], cwd=d, capture_output=True, text=True)
        p2 = subprocess.run(["vvp", "sim.out"], cwd=d, capture_output=True, text=True)
        rec("iverilog_log", (p1.stderr + p2.stdout).strip().splitlines()[-2:], "")
        rec("iverilog_pass", "PASS" in p2.stdout, "Icarus Verilog run of the Verilog twin")

(HERE / "ch12_reference_check.json").write_text(json.dumps(out, indent=1))
(HERE / "ch12_vhdl_listings.json").write_text(json.dumps({"crc16": VHDL_CRC, "rand8": VHDL_RAND,
                                                          "tb": VHDL_TB, "crc16_v": VERILOG_CRC,
                                                          "wd": VHDL_WD, "tb_wd": VHDL_WD_TB}, indent=1))
for k, v in out.items():
    print(f"{k:28s} {v['value']!s:>12}  {v['note']}")
