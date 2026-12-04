// S6 Chapter 12, lab block 12.7.4: background memory scrub engine.
// Walks a DEPTH x 39-bit SEC-DED memory one word per visit (read, decode, write back
// if a single error was corrected). One visit takes four clock cycles; a pause of
// GAP cycles between visits sets the scrub period:
//     T_scrub = DEPTH * (4 + GAP) clock cycles.
// The processor port of a real OBC memory controller is omitted; the scrubber here
// owns the memory, which is enough to study its effect.
`default_nettype none
module scrub #(parameter integer AW = 8, parameter integer GAP = 0) (
    input  wire          clk,
    input  wire          rst,
    output reg  [31:0]   n_corrected,     // single errors corrected and written back
    output reg  [31:0]   n_uncorrectable, // words found with a detected double error
    output reg  [31:0]   n_visits,
    output reg           unc_pulse,       // one cycle per uncorrectable word (to the OBC)
    output reg  [AW-1:0] unc_addr
);
    localparam integer DEPTH = 1 << AW;
    reg  [38:0] mem [0:DEPTH-1];
    reg  [AW-1:0] addr;
    reg  [38:0] rdata;
    reg  [1:0]  st;
    reg  [15:0] gap_cnt;
    wire [31:0] d; wire corr, unc; wire [5:0] syn;
    wire [38:0] wcode;
    secded_dec u_dec (.c(rdata), .d(d), .corrected(corr), .uncorrectable(unc), .syndrome(syn));
    secded_enc u_enc (.d(d), .c(wcode));
    localparam S_READ = 2'd0, S_CHECK = 2'd1, S_WRITE = 2'd2, S_GAP = 2'd3;
    always @(posedge clk) begin
        unc_pulse <= 1'b0;
        if (rst) begin
            addr <= 0; st <= S_READ; gap_cnt <= 0;
            n_corrected <= 0; n_uncorrectable <= 0; n_visits <= 0;
        end else case (st)
            S_READ:  begin rdata <= mem[addr]; st <= S_CHECK; end
            S_CHECK: st <= S_WRITE;
            S_WRITE: begin
                if (corr) begin mem[addr] <= wcode; n_corrected <= n_corrected + 1; end
                if (unc)  begin n_uncorrectable <= n_uncorrectable + 1; unc_pulse <= 1'b1; unc_addr <= addr; end
                n_visits <= n_visits + 1;
                st <= S_GAP; gap_cnt <= 0;
            end
            S_GAP: if (gap_cnt >= GAP) begin addr <= addr + 1'b1; st <= S_READ; end
                   else gap_cnt <= gap_cnt + 1'b1;
        endcase
    end
endmodule
`default_nettype wire
