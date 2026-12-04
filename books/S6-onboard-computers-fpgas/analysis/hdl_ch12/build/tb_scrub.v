// Fault-injection campaign for the scrub engine (Icarus Verilog).
// Upsets arrive as a Bernoulli process per clock cycle with probability P_PPM per
// million cycles, each hitting a random bit of a random word. When the scrubber
// reports an uncorrectable word the testbench reloads it (as a ground memory load
// would), so every visit is an independent renewal.
`timescale 1ns/1ps
module tb_scrub;
    parameter integer AW = 8;
    parameter integer GAP = 0;
    parameter integer P_PPM = 1000;        // upsets per 10^6 cycles in the whole memory
    parameter integer CYCLES = 1000000;
    parameter integer SEED = 1;
    reg clk = 0, rst = 1;
    wire [31:0] nc, nu, nv; wire up; wire [AW-1:0] ua;
    scrub #(.AW(AW), .GAP(GAP)) dut (.clk(clk), .rst(rst), .n_corrected(nc),
        .n_uncorrectable(nu), .n_visits(nv), .unc_pulse(up), .unc_addr(ua));
    integer i, cyc, seed, w, b, n_inj, n_silent;
    reg [38:0] golden [0:(1<<AW)-1];
    always #5 clk = ~clk;
    initial begin
        seed = SEED; n_inj = 0; n_silent = 0;
        for (i = 0; i < (1<<AW); i = i + 1) begin
            dut.mem[i] = 39'd0;            // codeword of data 0 is all zeros
            golden[i] = 39'd0;
        end
        repeat (3) @(posedge clk);
        rst = 0;
        for (cyc = 0; cyc < CYCLES; cyc = cyc + 1) begin
            @(negedge clk);
            if (($random(seed) & 32'h7fffffff) % 1000000 < P_PPM) begin
                w = ($random(seed) & 32'h7fffffff) % (1<<AW);
                b = ($random(seed) & 32'h7fffffff) % 39;
                dut.mem[w] = dut.mem[w] ^ (39'd1 << b);
                n_inj = n_inj + 1;
            end
            if (up) dut.mem[ua] = 39'd0;   // ground reload of the lost word
        end
        $display("RESULT AW=%0d GAP=%0d P_PPM=%0d CYCLES=%0d injected=%0d visits=%0d corrected=%0d uncorrectable=%0d",
                 AW, GAP, P_PPM, CYCLES, n_inj, nv, nc, nu);
        $finish;
    end
endmodule
