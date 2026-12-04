-- c2o_fpga_flow smoke testbench (MIT) for GHDL: a 16-bit counter counted N cycles.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
entity tb_counter_vhd is
  generic (N : natural := 1000);
end entity;
architecture sim of tb_counter_vhd is
  signal clk : std_logic := '0';
  signal q : unsigned(15 downto 0) := (others => '0');
  signal n_cyc : natural := 0;
begin
  clk <= not clk after 5 ns when n_cyc <= N else '0';
  process (clk) begin
    if rising_edge(clk) then
      if n_cyc < N then q <= q + 1; end if;
      n_cyc <= n_cyc + 1;
      if n_cyc = N then
        report "RESULT N=" & integer'image(N) & " q=" & integer'image(to_integer(q));
      end if;
    end if;
  end process;
end architecture;
