// S6 Chapter 12, lab block 12.7.1: windowed hardware watchdog for the EOSAT-1 OBC.
// A kick is valid only once the counter has reached WINDOW (the window is open);
// a kick before that is treated as a runaway task and bites at once. With no
// valid kick the watchdog bites when the counter reaches TIMEOUT-1, i.e. exactly
// TIMEOUT clock cycles after the cycle that held the last valid kick.
// Defaults: 30 s timeout (obdh.yaml watchdog_period_ticks 30 at 1 Hz) and a 0.5 s
// window opening, at the 12 MHz clock of the iCE40 lab board (E9).
`default_nettype none
module wdt #(
    parameter integer TIMEOUT = 360_000_000,   // 30 s x 12 MHz
    parameter integer WINDOW  = 6_000_000,     // 0.5 s x 12 MHz
    parameter integer W       = $clog2(TIMEOUT)
) (
    input  wire         clk,
    input  wire         rst,     // synchronous, active high
    input  wire         kick,    // one-cycle pulse from the processor
    output reg          bite,    // one-cycle reset request to the OBC
    output reg          early    // diagnostic: the bite was caused by an early kick
);
    reg [W-1:0] cnt;
    always @(posedge clk) begin
        if (rst) begin
            cnt <= 0; bite <= 1'b0; early <= 1'b0;
        end else begin
            bite <= 1'b0; early <= 1'b0;
            if (kick) begin
                cnt <= 0;
                if (cnt < WINDOW) begin bite <= 1'b1; early <= 1'b1; end
            end else if (cnt == TIMEOUT - 1) begin
                cnt <= 0; bite <= 1'b1;
            end else begin
                cnt <= cnt + 1'b1;
            end
        end
    end

`ifdef FORMAL
    // Specification model: 'since' counts cycles of silence since the last kick,
    // reset or timeout; by the specification a timeout occurs after TIMEOUT cycles.
    reg [W:0] since = 0;
    reg       past_valid = 1'b0;
    initial assume (rst);
    always @(posedge clk) begin
        past_valid <= 1'b1;
        if (rst || kick || since == TIMEOUT - 1) since <= 0; else since <= since + 1'b1;
    end
    always @(*) begin
        if (past_valid && !rst) begin
            // P1: the counter never passes the timeout, so a bite cannot be late
            assert (cnt <= TIMEOUT - 1);
            // P2: the counter tracks the time since the last kick or bite
            assert (since == cnt);
        end
    end
    always @(posedge clk) if (past_valid && !$past(rst)) begin
        // P3: every bite has one of exactly two causes
        if (bite) assert (($past(kick) && $past(since) < WINDOW) || (!$past(kick) && $past(since) == TIMEOUT - 1));
        // P3b: silence for TIMEOUT cycles always bites (the bite is never missed)
        if (!$past(kick) && $past(since) == TIMEOUT - 1) assert (bite);
        // P4: a kick inside the window never bites
        if ($past(kick) && $past(since) >= WINDOW) assert (!bite);
    end
    always @(posedge clk) cover (bite && !early);
`endif
endmodule
`default_nettype wire
