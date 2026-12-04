-- Ch. 13 WE13.1: self-checking testbench for bch_enc.
-- Reads lines "DDDDDDDDDDDDDD PP" (7 data octets, expected parity octet, hex),
-- feeds the 56 bits MSB first, compares the parity octet, counts passes and failures,
-- and prints "RESULT pass=<n> fail=<m>". Generic VECTORS names the vector file
-- (written by ch13_bch_golden.py). VHDL-2008. Written for this volume (CC BY 4.0).
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use ieee.std_logic_textio.all;

entity tb_bch is
  generic (VECTORS : string := "ch13_bch_vectors.txt");
end entity;

architecture sim of tb_bch is
  signal clk          : std_logic := '0';
  signal rst          : std_logic := '1';
  signal din_valid    : std_logic := '0';
  signal din          : std_logic := '0';
  signal parity       : std_logic_vector(7 downto 0);
  signal parity_valid : std_logic;
  signal done         : boolean := false;
begin
  dut : entity work.bch_enc
    port map (clk => clk, rst => rst, din_valid => din_valid, din => din,
              parity => parity, parity_valid => parity_valid);

  clk <= not clk after 25 ns when not done else '0';   -- 20 MHz (E-1)

  stim : process
    file     f        : text open read_mode is VECTORS;
    variable l        : line;
    variable data     : std_logic_vector(55 downto 0);
    variable expected : std_logic_vector(7 downto 0);
    variable npass    : natural := 0;
    variable nfail    : natural := 0;
    variable o        : line;
  begin
    wait until rising_edge(clk);
    rst <= '0';
    while not endfile(f) loop
      readline(f, l);
      hread(l, data);
      hread(l, expected);
      for k in 55 downto 0 loop
        din       <= data(k);
        din_valid <= '1';
        wait until rising_edge(clk);
      end loop;
      din_valid <= '0';
      wait for 1 ns;                         -- parity registered on the 56th edge
      if parity_valid = '1' and parity = expected then
        npass := npass + 1;
      else
        nfail := nfail + 1;
      end if;
    end loop;
    write(o, string'("RESULT pass=") & integer'image(npass) &
             string'(" fail=") & integer'image(nfail));
    writeline(output, o);
    done <= true;
    wait;
  end process;
end architecture;
