// c2o_fpga_flow smoke testbench (MIT): counts N cycles and prints the counter.
`timescale 1ns/1ps
module tb_counter;
    parameter integer N = 1000;
    reg clk = 0, rst = 1;
    wire [15:0] q;
    integer i;
    counter16 dut (.clk(clk), .rst(rst), .q(q));
    always #5 clk = ~clk;
    initial begin
        @(posedge clk); @(negedge clk); rst = 0;
        for (i = 0; i < N; i = i + 1) @(posedge clk);
        #1 $display("RESULT N=%0d q=%0d", N, q);
        $finish;
    end
endmodule
