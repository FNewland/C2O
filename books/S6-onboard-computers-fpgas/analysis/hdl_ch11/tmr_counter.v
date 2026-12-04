// Ch 11 worked example WE11.2: a 16-bit counter built three ways for the
// iCE40 open flow (Yosys synth_ice40): simplex, local TMR and global TMR.
// Each redundant copy is its own module marked (* keep_hierarchy *); without
// that, synthesis sees three logically identical copies and merges them
// back into one, silently removing the redundancy.

(* keep_hierarchy *)
module maj3 (input [15:0] a, b, c, output [15:0] y);
  assign y = (a & b) | (a & c) | (b & c);
endmodule

(* keep_hierarchy *)
module reg16 (input clk, input [15:0] d, output reg [15:0] q);
  always @(posedge clk) q <= d;
endmodule

(* keep_hierarchy *)
module inc16 (input rst, input [15:0] a, output [15:0] y);
  assign y = rst ? 16'd0 : a + 16'd1;
endmodule

module cnt_simplex (input clk, input rst, output [15:0] q);
  wire [15:0] n;
  inc16 u_inc (.rst(rst), .a(q), .y(n));
  reg16 u_r (.clk(clk), .d(n), .q(q));
endmodule

// Local TMR: flip-flops triplicated, one voter, one shared incrementer.
module cnt_ltmr (input clk, input rst, output [15:0] q);
  wire [15:0] r0, r1, r2, n;
  reg16 u_r0 (.clk(clk), .d(n), .q(r0));
  reg16 u_r1 (.clk(clk), .d(n), .q(r1));
  reg16 u_r2 (.clk(clk), .d(n), .q(r2));
  maj3 u_v (.a(r0), .b(r1), .c(r2), .y(q));
  inc16 u_inc (.rst(rst), .a(q), .y(n));
endmodule

// Global TMR with feedback voting: three domains, each with its own voter
// and incrementer in the feedback path, plus a final output voter.
module cnt_gtmr (input clk, input rst, output [15:0] q);
  wire [15:0] r0, r1, r2, v0, v1, v2, n0, n1, n2;
  reg16 u_r0 (.clk(clk), .d(n0), .q(r0));
  reg16 u_r1 (.clk(clk), .d(n1), .q(r1));
  reg16 u_r2 (.clk(clk), .d(n2), .q(r2));
  maj3 u_v0 (.a(r0), .b(r1), .c(r2), .y(v0));
  maj3 u_v1 (.a(r0), .b(r1), .c(r2), .y(v1));
  maj3 u_v2 (.a(r0), .b(r1), .c(r2), .y(v2));
  inc16 u_i0 (.rst(rst), .a(v0), .y(n0));
  inc16 u_i1 (.rst(rst), .a(v1), .y(n1));
  inc16 u_i2 (.rst(rst), .a(v2), .y(n2));
  maj3 u_vo (.a(r0), .b(r1), .c(r2), .y(q));
endmodule
