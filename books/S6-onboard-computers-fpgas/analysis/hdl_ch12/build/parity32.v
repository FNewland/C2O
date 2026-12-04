module parity32 (input [31:0] d, output p);
  assign p = ^d;
endmodule
