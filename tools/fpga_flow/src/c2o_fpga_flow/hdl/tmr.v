// c2o_fpga_flow benchmark design (MIT). A 16-bit counter three ways:
//   simplex16     one register                                  -> 16 flip-flops
//   tmr_naive16   three registers with identical inputs, voted  -> 16 flip-flops: synthesis
//                 merges the copies (Yosys opt_merge) and the redundancy is lost
//   tmr_keep16    each copy in its own (* keep_hierarchy *) module -> 48 flip-flops
`default_nettype none
(* keep_hierarchy *)
module vote3 (input wire [15:0] a, b, c, output wire [15:0] y);
    assign y = (a & b) | (a & c) | (b & c);
endmodule

(* keep_hierarchy *)
module kreg16 (input wire clk, input wire rst, input wire [15:0] d, output reg [15:0] q);
    always @(posedge clk) if (rst) q <= 16'd0; else q <= d;
endmodule

module simplex16 (input wire clk, input wire rst, output reg [15:0] q);
    always @(posedge clk) if (rst) q <= 16'd0; else q <= q + 1'b1;
endmodule

module tmr_naive16 (input wire clk, input wire rst, output wire [15:0] q);
    reg [15:0] r0, r1, r2;
    vote3 u_v (.a(r0), .b(r1), .c(r2), .y(q));
    always @(posedge clk) begin
        if (rst) begin r0 <= 16'd0; r1 <= 16'd0; r2 <= 16'd0; end
        else begin r0 <= q + 1'b1; r1 <= q + 1'b1; r2 <= q + 1'b1; end
    end
endmodule

module tmr_keep16 (input wire clk, input wire rst, output wire [15:0] q);
    wire [15:0] r0, r1, r2;
    vote3  u_v  (.a(r0), .b(r1), .c(r2), .y(q));
    kreg16 u_r0 (.clk(clk), .rst(rst), .d(q + 1'b1), .q(r0));
    kreg16 u_r1 (.clk(clk), .rst(rst), .d(q + 1'b1), .q(r1));
    kreg16 u_r2 (.clk(clk), .rst(rst), .d(q + 1'b1), .q(r2));
endmodule
`default_nettype wire
