// Synthesis/timing wrappers for the iCE40 UP5K (sg48 package, 39 user I/O):
// each lab block is wrapped so that it fits the pins, with internal stimulus where
// the block has wide ports. These wrappers are what Yosys and nextpnr report on.
`default_nettype none
module wdt_top (input wire clk, input wire rst, input wire kick, output wire bite, output wire early);
    wdt #(.TIMEOUT(360_000_000), .WINDOW(6_000_000)) u (.clk(clk), .rst(rst), .kick(kick), .bite(bite), .early(early));
endmodule

// Built-in self-test: a 32-bit LFSR makes a data word, the encoder protects it, a
// second LFSR flips one codeword bit, the decoder must return the word. Registered
// between stages, so the critical path is one encoder or one decoder.
module secded_bist (input wire clk, input wire rst, output reg err, output reg corr_seen);
    reg [31:0] lfsr; reg [5:0] pos;
    reg [31:0] d1, d2, d3; reg [38:0] c2, c3;
    wire [38:0] cw; wire [31:0] dd; wire corr, unc; wire [5:0] syn;
    secded_enc u_e (.d(d1), .c(cw));
    secded_dec u_d (.c(c3), .d(dd), .corrected(corr), .uncorrectable(unc), .syndrome(syn));
    always @(posedge clk) begin
        if (rst) begin lfsr <= 32'hACE1_2468; pos <= 0; err <= 0; corr_seen <= 0; end
        else begin
            lfsr <= {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};
            pos  <= (pos == 6'd38) ? 6'd0 : pos + 1'b1;
            d1 <= lfsr;
            c2 <= cw; d2 <= d1;
            c3 <= c2 ^ (39'd1 << pos); d3 <= d2;
            err <= err | (dd != d3) | unc;
            corr_seen <= corr_seen | corr;
        end
    end
endmodule

module tmr_top (input wire clk, input wire rst, output wire [15:0] q);
    tmr_counter #(.N(16)) u (.clk(clk), .rst(rst), .inj0(16'd0), .inj1(16'd0), .inj2(16'd0), .q(q));
endmodule

module tmr_keep_top (input wire clk, input wire rst, output wire [15:0] q);
    tmr_counter_k #(.N(16)) u (.clk(clk), .rst(rst), .inj0(16'd0), .inj1(16'd0), .inj2(16'd0), .q(q));
endmodule

module simplex_top (input wire clk, input wire rst, output wire [15:0] q);
    simplex_counter #(.N(16)) u (.clk(clk), .rst(rst), .inj0(16'd0), .q(q));
endmodule

module scrub_top (input wire clk, input wire rst, output wire unc_pulse, output wire activity);
    wire [31:0] nc, nu, nv; wire [7:0] ua;
    scrub #(.AW(8), .GAP(0)) u (.clk(clk), .rst(rst), .n_corrected(nc), .n_uncorrectable(nu),
        .n_visits(nv), .unc_pulse(unc_pulse), .unc_addr(ua));
    assign activity = ^{nc, nu, nv, ua};
endmodule
`default_nettype wire
