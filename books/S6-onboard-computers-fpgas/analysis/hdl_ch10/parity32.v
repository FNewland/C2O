// Ch 10: even parity of a 32-bit word, the simplest EDAC building block.
module parity32 (input [31:0] d, output p);
  assign p = ^d;
endmodule
