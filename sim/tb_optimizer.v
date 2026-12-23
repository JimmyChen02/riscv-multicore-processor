`timescale 1ns/1ps

module optimizer_tb;

  logic [31:0] b;
  logic [5:0]  jump;
  logic        done;

  optimizer dut (
    .b    (b),
    .jump (jump),
    .done (done)
  );

  integer errors = 0;

  task check( string label, logic [5:0] exp_jump, logic exp_done );
    #1;
    if ( jump !== exp_jump || done !== exp_done ) begin
      $display("FAIL %s: b=%0h expected jump=%0d done=%0d, got jump=%0d done=%0d",
                label, b, exp_jump, exp_done, jump, done);
      errors++;
    end else begin
      $display("PASS %s: b=%0h jump=%0d done=%0d", label, b, jump, done);
    end
  endtask

  initial begin
    b = 32'h00000000; check("row1", 0, 1);
    b = 32'h00000001; check("row2", 1, 0);
    b = 32'h00000004; check("row3", 2, 0);
    b = 32'h00000010; check("row4", 4, 0);
    b = 32'h00000100; check("row5", 8, 0);

    if (errors == 0) $display("ALL TESTS PASSED");
    else              $display("%0d TEST(S) FAILED", errors);
    $finish;
  end

endmodule