`timescale 1ns/1ps
module tb_secded (input [31:0] d, input [38:0] cin, output [38:0] c, output [31:0] dout,
                  output corr, output unc, output [5:0] syn);
    secded_enc u_e (.d(d), .c(c));
    secded_dec u_d (.c(cin), .d(dout), .corrected(corr), .uncorrectable(unc), .syndrome(syn));
endmodule
