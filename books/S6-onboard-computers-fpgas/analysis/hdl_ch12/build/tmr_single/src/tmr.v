// S6 Chapter 12, lab block 12.7.3: majority voter and a TMR-protected counter with
// voting in the feedback path. The inject ports exist only to let a testbench or a
// formal tool flip bits in the stored copies; in a flight design they are absent.
`default_nettype none
(* keep_hierarchy *)
module maj3 #(parameter integer N = 16) (input wire [N-1:0] a, b, c, output wire [N-1:0] y);
    assign y = (a & b) | (a & c) | (b & c);
endmodule

module tmr_counter #(parameter integer N = 16) (
    input  wire         clk,
    input  wire         rst,
    input  wire [N-1:0] inj0, inj1, inj2,   // XOR masks applied to the stored copies
    output wire [N-1:0] q
);
    reg  [N-1:0] r0, r1, r2;
    wire [N-1:0] v;
    maj3 #(.N(N)) u_v (.a(r0 ^ inj0), .b(r1 ^ inj1), .c(r2 ^ inj2), .y(v));
    assign q = v;
    always @(posedge clk) begin
        if (rst) begin r0 <= 0; r1 <= 0; r2 <= 0; end
        else begin r0 <= v + 1'b1; r1 <= v + 1'b1; r2 <= v + 1'b1; end
    end

`ifdef FORMAL
    // Golden (unprotected, unfaulted) counter and the fault hypothesis.
    reg [N-1:0] g = 0;
    reg past_valid = 1'b0;
    initial assume (rst);
    always @(posedge clk) begin
        past_valid <= 1'b1;
        if (rst) g <= 0; else g <= g + 1'b1;
    end
`ifdef TWO_COPIES
    // Hypothesis violated on purpose: two copies may be hit in the same cycle.
    always @(*) assume (inj2 == 0);
`else
    // Single-event hypothesis: in any cycle at most one copy carries a fault.
    always @(*) assume ((inj0 == 0 && inj1 == 0) || (inj0 == 0 && inj2 == 0) || (inj1 == 0 && inj2 == 0));
`endif
    always @(*) if (past_valid && !rst) begin
        assert (q == g);
        assert (r0 == r1 && r1 == r2);
    end
`endif
endmodule

// The same counter with each stored copy in its own preserved module. Without this,
// synthesis sees three registers with identical inputs and merges them into one
// (Yosys opt_merge), leaving a voter with nothing to vote on.
(* keep_hierarchy *)
module reg_k #(parameter integer N = 16) (input wire clk, input wire rst, input wire [N-1:0] d,
                                          output reg [N-1:0] q);
    always @(posedge clk) if (rst) q <= 0; else q <= d;
endmodule

module tmr_counter_k #(parameter integer N = 16) (
    input wire clk, input wire rst, input wire [N-1:0] inj0, inj1, inj2, output wire [N-1:0] q);
    wire [N-1:0] r0, r1, r2, v;
    maj3  #(.N(N)) u_v  (.a(r0 ^ inj0), .b(r1 ^ inj1), .c(r2 ^ inj2), .y(v));
    reg_k #(.N(N)) u_r0 (.clk(clk), .rst(rst), .d(v + 1'b1), .q(r0));
    reg_k #(.N(N)) u_r1 (.clk(clk), .rst(rst), .d(v + 1'b1), .q(r1));
    reg_k #(.N(N)) u_r2 (.clk(clk), .rst(rst), .d(v + 1'b1), .q(r2));
    assign q = v;
endmodule

// Unprotected reference: one register, same interface (inj0 only is used).
module simplex_counter #(parameter integer N = 16) (
    input wire clk, input wire rst, input wire [N-1:0] inj0, output wire [N-1:0] q);
    reg [N-1:0] r;
    assign q = r ^ inj0;
    always @(posedge clk) if (rst) r <= 0; else r <= q + 1'b1;
endmodule
`default_nettype wire
