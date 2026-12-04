// c2o_fpga_flow example testbench (MIT) for the S6 Ch 12 SEC-DED (39,32) encoder and decoder
// (books/S6-onboard-computers-fpgas/analysis/hdl_ch12/secded.v, read in place).
// Every single error on N_SINGLE words and every double error on N_DOUBLE words; the first
// word is 0x0801C000 (TM primary header, APID 1), the others come from $random(SEED).
// Prints the counts the tool compares with its Python model (c2o_fpga_flow.models).
`timescale 1ns/1ps
module tb_secded_check;
    parameter integer N_SINGLE = 201;
    parameter integer N_DOUBLE = 20;
    parameter integer SEED = 5;
    reg  [31:0] w;
    wire [38:0] cw;
    reg  [38:0] bad;
    wire [31:0] d;
    wire corr, unc;
    wire [5:0] syn;
    reg  [38:0] cw0;
    integer n, i, j, seed, single, double, fail;
    secded_enc u_e (.d(w), .c(cw));
    secded_dec u_d (.c(bad), .d(d), .corrected(corr), .uncorrectable(unc), .syndrome(syn));
    initial begin
        seed = SEED; single = 0; double = 0; fail = 0;
        for (n = 0; n < N_SINGLE; n = n + 1) begin
            w = (n == 0) ? 32'h0801C000 : $random(seed);
            #1;
            if (n == 0) cw0 = cw;
            for (i = 0; i < 39; i = i + 1) begin
                bad = cw ^ (39'd1 << i); #1;
                if (d == w && corr && !unc) single = single + 1; else fail = fail + 1;
            end
            if (n < N_DOUBLE)
                for (i = 0; i < 39; i = i + 1)
                    for (j = i + 1; j < 39; j = j + 1) begin
                        bad = cw ^ (39'd1 << i) ^ (39'd1 << j); #1;
                        if (unc && !corr) double = double + 1; else fail = fail + 1;
                    end
        end
        $display("RESULT single=%0d double=%0d failures=%0d codeword0=0x%010X", single, double, fail, cw0);
        $finish;
    end
endmodule
