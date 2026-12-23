`timescale 1ns/1ps

module cycle_cntr_tb;

  logic clk = 0;
  logic reset, en;
  logic [5:0] increment;
  logic [5:0] cycle;

  cycle_cntr dut (
    .clk       (clk),
    .reset     (reset),
    .en        (en),
    .increment (increment),
    .cycle     (cycle)
  );

  always #5 clk = ~clk;

  integer errors = 0;

  task check( string label, logic [5:0] exp );
    if ( cycle !== exp ) begin
      $display("FAIL %s: expected cycle=%0d, got cycle=%0d", label, exp, cycle);
      errors++;
    end else begin
      $display("PASS %s: cycle=%0d", label, cycle);
    end
  endtask

  initial begin
    reset=1; en=0; increment=0;
    @(posedge clk); #1; check("row1", 0);

    reset=0; en=1; increment=1;
    @(posedge clk); #1; check("row2", 1);

    en=1; increment=2;
    @(posedge clk); #1; check("row3", 3);

    en=0; increment=4;
    @(posedge clk); #1; check("row4", 3);

    en=1; increment=5;
    @(posedge clk); #1; check("row5", 8);

    if (errors == 0) $display("ALL TESTS PASSED");
    else              $display("%0d TEST(S) FAILED", errors);
    $finish;
  end

endmodule