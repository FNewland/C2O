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
  reg [15:0] PI_inj1;
  reg [0:0] PI_rst;
  reg [15:0] PI_inj0;
  wire [0:0] PI_clk = clock;
  tmr_counter UUT (
    .inj2(PI_inj2),
    .inj1(PI_inj1),
    .rst(PI_rst),
    .inj0(PI_inj0),
    .clk(PI_clk)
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
    UUT.g = 16'b1111111101111010;
    UUT.past_valid = 1'b0;
    UUT.r0 = 16'b0000000000000000;
    UUT.r1 = 16'b0000000000000000;
    UUT.r2 = 16'b0000000000001000;

    // state 0
    PI_inj2 = 16'b0000000000000000;
    PI_inj1 = 16'b0000011111111101;
    PI_rst = 1'b0;
    PI_inj0 = 16'b0000011111111101;
  end
  always @(posedge clock) begin
    // state 1
    if (cycle == 0) begin
      PI_inj2 <= 16'b0000000000000000;
      PI_inj1 <= 16'b1111110010101111;
      PI_rst <= 1'b0;
      PI_inj0 <= 16'b1111100011010101;
    end

    // state 2
    if (cycle == 1) begin
      PI_inj2 <= 16'b0000000000000000;
      PI_inj1 <= 16'b0100111111111100;
      PI_rst <= 1'b0;
      PI_inj0 <= 16'b1011000000000001;
    end

    // state 3
    if (cycle == 2) begin
      PI_inj2 <= 16'b0000000000000000;
      PI_inj1 <= 16'b1111111101110111;
      PI_rst <= 1'b1;
      PI_inj0 <= 16'b0111111101110111;
    end

    // state 4
    if (cycle == 3) begin
      PI_inj2 <= 16'b0000000000000000;
      PI_inj1 <= 16'b0000000000000001;
      PI_rst <= 1'b0;
      PI_inj0 <= 16'b0000000000010001;
    end

    genclock <= cycle < 4;
    cycle <= cycle + 1;
  end
endmodule
