-- Testbench: scaled watchdog (TIMEOUT 30, WINDOW 5 cycles, i.e. 1 cycle = 1 s at the
-- simulator's 1 Hz tick). Kicks every 10 cycles, then a late phase with no kicks
-- (bite after 30), then one early kick (immediate bite).
library ieee;
use ieee.std_logic_1164.all;
entity tb_wdt is end entity;
architecture sim of tb_wdt is
  signal clk, rst, kick, bite, early : std_logic := '0';
  signal n : natural := 0;
begin
  dut : entity work.wdt generic map (TIMEOUT => 30, WINDOW => 5)
        port map (clk => clk, rst => rst, kick => kick, bite => bite, early => early);
  clk <= not clk after 5 ns when n < 130 else '0';
  process (clk) begin
    if rising_edge(clk) then
      n <= n + 1;
      rst <= '1' when n < 2 else '0';
      -- valid kicks at cycles 12, 22, 32, 42; then silence; early kick at 106
      if (n = 12 or n = 22 or n = 32 or n = 42 or n = 106) then kick <= '1'; else kick <= '0'; end if;
      if bite = '1' then
        report "bite at cycle " & integer'image(n) & " early=" & std_logic'image(early);
      end if;
    end if;
  end process;
end architecture;
