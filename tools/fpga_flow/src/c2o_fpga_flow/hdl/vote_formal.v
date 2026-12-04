// c2o_fpga_flow formal benchmark (MIT). A registered 8-bit majority voter.
// Property: whenever at least two inputs agree, the output (one cycle later) equals them.
// With -DMUTANT the voter drops the (b & c) term, so the property must FAIL.
`default_nettype none
module vote_formal (input wire clk, input wire [7:0] a, b, c, output reg [7:0] y);
`ifdef MUTANT
    always @(posedge clk) y <= (a & b) | (a & c);
`else
    always @(posedge clk) y <= (a & b) | (a & c) | (b & c);
`endif
`ifdef FORMAL
    reg past_valid = 1'b0;
    always @(posedge clk) past_valid <= 1'b1;
    always @(posedge clk) if (past_valid) begin
        if ($past(a) == $past(b) || $past(a) == $past(c)) assert (y == $past(a));
        else if ($past(b) == $past(c)) assert (y == $past(b));
    end
`endif
endmodule
`default_nettype wire
