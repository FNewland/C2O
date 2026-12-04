-- Ch. 13 WE13.1: bit-serial BCH(63,56) codeblock encoder, CCSDS 231.0-B-4 section 3.
-- g(x) = x^7 + x^6 + x^2 + 1; parity bits complemented; filler bit = '0'.
-- One information bit per clock while din_valid = '1', first bit first.
-- After the 56th bit the parity octet is presented on parity with parity_valid = '1'
-- for one clock, and the register clears itself for the next codeblock.
-- VHDL-2008, synchronous active-high reset. Written for this volume (CC BY 4.0).
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity bch_enc is
  port (
    clk          : in  std_logic;
    rst          : in  std_logic;
    din_valid    : in  std_logic;
    din          : in  std_logic;
    parity       : out std_logic_vector(7 downto 0);
    parity_valid : out std_logic
  );
end entity;

architecture rtl of bch_enc is
  signal sr    : std_logic_vector(6 downto 0) := (others => '0');
  signal count : unsigned(5 downto 0)         := (others => '0');
begin
  process (clk)
    variable fb   : std_logic;
    variable nxt  : std_logic_vector(6 downto 0);
  begin
    if rising_edge(clk) then
      parity_valid <= '0';
      if rst = '1' then
        sr    <= (others => '0');
        count <= (others => '0');
      elsif din_valid = '1' then
        fb  := din xor sr(6);
        nxt := sr(5 downto 0) & '0';
        if fb = '1' then
          nxt := nxt xor "1000101";          -- taps x^6, x^2, x^0
        end if;
        if count = 55 then                   -- 56th information bit
          parity       <= (not nxt) & '0';   -- complement, then filler bit 0
          parity_valid <= '1';
          sr           <= (others => '0');
          count        <= (others => '0');
        else
          sr    <= nxt;
          count <= count + 1;
        end if;
      end if;
    end if;
  end process;
end architecture;
