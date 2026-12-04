-- S6 Chapter 12: the same windowed watchdog as wdt.v, in VHDL, for GHDL.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity wdt is
  generic (TIMEOUT : natural := 360000000;   -- 30 s at 12 MHz
           WINDOW  : natural := 6000000);    -- 0.5 s at 12 MHz
  port (clk, rst, kick : in std_logic;
        bite, early    : out std_logic);
end entity;

architecture rtl of wdt is
  signal cnt : natural range 0 to TIMEOUT - 1 := 0;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      bite <= '0'; early <= '0';
      if rst = '1' then
        cnt <= 0;
      elsif kick = '1' then
        cnt <= 0;
        if cnt < WINDOW then bite <= '1'; early <= '1'; end if;
      elsif cnt = TIMEOUT - 1 then
        cnt <= 0; bite <= '1';
      else
        cnt <= cnt + 1;
      end if;
    end if;
  end process;
end architecture;
