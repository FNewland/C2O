// S6 Chapter 12, lab block 12.7.2: SEC-DED (39,32) encoder and decoder.
// Same code as Chapter 5 (analysis/ch05_secded.py): an extended Hamming code with
// check bits at Hamming positions 1,2,4,8,16,32 of a 38-position word, the 32 data
// bits in the remaining positions (LSB first), and an overall even-parity bit p0
// stored at codeword bit 0. Codeword bit p holds Hamming position p.
`default_nettype none
module secded_enc (input wire [31:0] d, output reg [38:0] c);
    integer p, i, k;
    reg [5:0] s;
    always @* begin
        c = 39'd0; i = 0;
        for (p = 1; p <= 38; p = p + 1)
            if ((p & (p - 1)) != 0) begin c[p] = d[i]; i = i + 1; end
        s = 6'd0;
        for (p = 1; p <= 38; p = p + 1)
            if (c[p]) s = s ^ p[5:0];
        for (k = 0; k < 6; k = k + 1)
            c[1 << k] = s[k];
        c[0] = ^c[38:1];
    end
endmodule

module secded_dec (
    input  wire [38:0] c,
    output reg  [31:0] d,
    output reg         corrected,   // a single error was corrected (data or check bit)
    output reg         uncorrectable,
    output reg  [5:0]  syndrome
);
    integer p, i;
    reg [38:0] f;
    reg par;
    always @* begin
        syndrome = 6'd0;
        for (p = 1; p <= 38; p = p + 1)
            if (c[p]) syndrome = syndrome ^ p[5:0];
        par = ^c;                       // 1 = overall parity fails
        f = c; corrected = 1'b0; uncorrectable = 1'b0;
        if (par) begin                  // odd number of errors: treat as single
            if (syndrome == 6'd0)       begin f[0] = ~c[0]; corrected = 1'b1; end
            else if (syndrome <= 6'd38) begin f[syndrome] = ~c[syndrome]; corrected = 1'b1; end
            else                        uncorrectable = 1'b1;
        end else if (syndrome != 6'd0)  uncorrectable = 1'b1;   // double error
        d = 32'd0; i = 0;
        for (p = 1; p <= 38; p = p + 1)
            if ((p & (p - 1)) != 0) begin d[i] = f[p]; i = i + 1; end
    end
endmodule

// Registered wrapper used for synthesis and timing (inputs and outputs in flip-flops).
module secded_top (input wire clk, input wire [31:0] din, input wire [38:0] cin,
                   output reg [38:0] cout, output reg [31:0] dout,
                   output reg corr, output reg unc);
    reg [31:0] din_r; reg [38:0] cin_r;
    wire [38:0] c_w; wire [31:0] d_w; wire corr_w, unc_w; wire [5:0] syn_w;
    secded_enc u_enc (.d(din_r), .c(c_w));
    secded_dec u_dec (.c(cin_r), .d(d_w), .corrected(corr_w), .uncorrectable(unc_w), .syndrome(syn_w));
    always @(posedge clk) begin
        din_r <= din; cin_r <= cin;
        cout <= c_w; dout <= d_w; corr <= corr_w; unc <= unc_w;
    end
endmodule
`default_nettype wire
