// c2o_fpga_flow benchmark design (MIT). Even parity of a 32-bit word.
// A 32-input XOR needs at least ceil((32 - 1) / (4 - 1)) = 11 four-input LUTs.
`default_nettype none
module parity32 (input wire [31:0] d, output wire p);
    assign p = ^d;
endmodule
`default_nettype wire
