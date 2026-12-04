// c2o_fpga_flow benchmark design (MIT). Modulo-MOD counter with synchronous reset.
// Expected after synthesis: ceil(log2(MOD)) flip-flops (one per state bit).
`default_nettype none
module modcounter #(parameter integer MOD = 65536, parameter integer W = $clog2(MOD)) (
    input  wire         clk,
    input  wire         rst,
    output reg  [W-1:0] q,
    output wire         wrap
);
    assign wrap = (q == MOD - 1);
    always @(posedge clk) begin
        if (rst || wrap) q <= 0;
        else             q <= q + 1'b1;
    end
endmodule

// Plain 16-bit counter: 16 flip-flops, 16 LUT4 and a carry chain on iCE40.
module counter16 (input wire clk, input wire rst, output wire [15:0] q);
    modcounter #(.MOD(65536)) u (.clk(clk), .rst(rst), .q(q), .wrap());
endmodule

// 360 000 000-state counter (30 s at 12 MHz): ceil(log2(3.6e8)) = 29 flip-flops.
module counter_30s_12mhz (input wire clk, input wire rst, output wire wrap);
    wire [28:0] q;
    modcounter #(.MOD(360_000_000)) u (.clk(clk), .rst(rst), .q(q), .wrap(wrap));
endmodule
`default_nettype wire
