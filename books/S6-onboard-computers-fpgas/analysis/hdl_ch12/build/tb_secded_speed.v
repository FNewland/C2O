// Self-checking speed test used to compare Icarus Verilog and Verilator run times:
// N random words are encoded, one random bit flipped, decoded and compared.
`timescale 1ns/1ps
module tb_secded_speed;
    parameter integer N = 1000000;
    reg [31:0] d; reg [38:0] cin; wire [38:0] c; wire [31:0] dout; wire corr, unc; wire [5:0] syn;
    integer i, errs, seed, b;
    secded_enc u_e (.d(d), .c(c));
    secded_dec u_d (.c(cin), .d(dout), .corrected(corr), .uncorrectable(unc), .syndrome(syn));
    initial begin
        errs = 0; seed = 7;
        for (i = 0; i < N; i = i + 1) begin
            d = $random(seed);
            #1;
            b = ($random(seed) & 32'h7fffffff) % 39;
            cin = c ^ (39'd1 << b);
            #1;
            if (dout !== d || corr !== 1'b1) errs = errs + 1;
        end
        $display("RESULT N=%0d errors=%0d", N, errs);
        $finish;
    end
endmodule
