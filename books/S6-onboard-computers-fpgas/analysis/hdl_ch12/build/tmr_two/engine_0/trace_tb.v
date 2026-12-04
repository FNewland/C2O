`ifndef VERILATOR
module testbench;
  reg [4095:0] vcdfile;
  reg clock;
`else
module testbench(input clock, output reg genclock);
  initial genclock = 1;
`endif
  reg genclock = 1;
  reg [31:0] cycle = 0;
  reg [15:0] PI_inj2;
  reg [0:0] PI_rst;
  wire [0:0] PI_clk = clock;
  reg [15:0] PI_inj1;
  reg [15:0] PI_inj0;
  tmr_counter UUT (
    .inj2(PI_inj2),
    .rst(PI_rst),
    .clk(PI_clk),
    .inj1(PI_inj1),
    .inj0(PI_inj0)
  );
`ifndef VERILATOR
  initial begin
    if ($value$plusargs("vcd=%s", vcdfile)) begin
      $dumpfile(vcdfile);
      $dumpvars(0, testbench);
    end
    #5 clock = 0;
    while (genclock) begin
      #5 clock = 0;
      #5 clock = 1;
    end
  end
`endif
  initial begin
`ifndef VERILATOR
    #1;
`endif
    UUT.g = 16'b0000000000000000;
    UUT.past_valid = 1'b0;
    UUT.r0 = 16'b0000000000000000;
    UUT.r1 = 16'b0000000000000000;
    UUT.r2 = 16'b0000000000000000;

    // state 0
    PI_inj2 = 16'b0000000000000000;
    PI_rst = 1'b1;
    PI_inj1 = 16'b0000000000000000;
    PI_inj0 = 16'b0000000000000000;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_inj2 <= 16'b0000000000000000;
      PI_rst <= 1'b0;
      PI_inj1 <= 16'b1000000000000000;
      PI_inj0 <= 16'b1000000000000000;
    end

    genclock <= cycle < 1;
    cycle <= cycle + 1;
  end
endmodule
