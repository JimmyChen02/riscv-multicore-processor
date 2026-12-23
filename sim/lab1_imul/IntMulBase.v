//========================================================================
// Integer Multiplier Fixed-Latency Implementation
//========================================================================

`ifndef LAB1_IMUL_INT_MUL_BASE_V
`define LAB1_IMUL_INT_MUL_BASE_V

`include "vc/trace.v"


// 6bit counter module to keep track of CALC state
module counter6b(
  input logic clk,
  input logic rst,
  input logic en,
  output logic [5:0] count
);
  always_ff @(posedge clk) begin
    if (rst)
      count <= 0;
    else if (en)
      count <= count + 1;
  end
endmodule

//32 bits hardcoded instead of being parameter by choice for code simplicity
//32 bit mux with 2 select options
module mux32b(
  input logic [31:0] in0,
  input logic [31:0] in1,
  input logic sel,
  output logic [31:0] out
);
  assign out = sel ? in1 : in0;
endmodule

//32 bit register with enable and reset
module reg32b(
  input logic clk,
  input logic rst,
  input logic en,
  input logic [31:0] d,
  output logic [31:0] q
);
  always_ff @(posedge clk) begin
    if (rst) q <= '0;
    else if (en) q <= d;
  end
endmodule

//32 bit adder
module adder32b(
  input logic [31:0] in0,
  input logic [31:0] in1,
  output logic [31:0] out
);
  assign out = in0 + in1;
endmodule

//32 bit right shifter
module rightshift32b(
  input logic [31:0] in,
  output logic [31:0] out
);
  assign out = in >> 1;
endmodule

//32 bit left shifter
module leftshift32b(
  input logic [31:0] in,
  output logic [31:0] out
);
  assign out = in << 1;
endmodule

//data path module - connects all the base modules above
module datapath(
  input  logic        clk,
  input  logic        reset,

  input  logic        istream_val,
  output logic        istream_rdy,
  input  logic [63:0] istream_msg,

  input logic a_mux_sel,
  input logic b_mux_sel,
  input logic result_mux_sel,
  input logic add_mux_sel,
  input logic result_en,
  output logic b_lsb,

  output logic        ostream_val,
  input  logic        ostream_rdy,
  output logic [31:0] ostream_msg
);

  //a mux, a register, and right shifter data path links (Middle Third of diagram)
  logic [31:0] a_mux_out;
  logic [31:0] a_reg_out;
  logic [31:0] a_shift_out;

  mux32b a_mux(
    .in0(istream_msg[63:32]),
    .in1(a_shift_out),
    .sel(a_mux_sel),
    .out(a_mux_out)
  );

  reg32b a_reg(
    .clk(clk),
    .rst(reset),
    .en(1'b1),
    .d(a_mux_out),
    .q(a_reg_out)
  );

  leftshift32b leftshifter(
    .in(a_reg_out),
    .out(a_shift_out)
  );

  //b mux, b register, and left shifter data path links (Top Third of diagram)
  logic [31:0] b_mux_out;
  logic [31:0] b_reg_out;
  logic [31:0] b_shift_out;

  mux32b b_mux(
    .in0(istream_msg[31:0]),
    .in1(b_shift_out),
    .sel(b_mux_sel),
    .out(b_mux_out)
  );

  reg32b b_reg(
    .clk(clk),
    .rst(reset),
    .en(1'b1),
    .d(b_mux_out),
    .q(b_reg_out)
  );

  rightshift32b rightshifter(
    .in(b_reg_out),
    .out(b_shift_out)
  );

  assign b_lsb = b_reg_out[0];

  //result mux, result register, adder, and adder mux data path links (bottom third of diagram)
  logic [31:0] result_mux_out;
  logic [31:0] result_reg_out;
  logic [31:0] adder_out;
  logic [31:0] adder_mux_out;

  mux32b result_mux(
    .in0('0),
    .in1(adder_mux_out),
    .sel(result_mux_sel),
    .out(result_mux_out)
  );

  reg32b result_reg(
    .clk(clk),
    .rst(reset),
    .en(result_en),
    .d(result_mux_out),
    .q(result_reg_out)
  );

  adder32b adder(
    .in0(a_reg_out),
    .in1(result_reg_out),
    .out(adder_out)
  );

  mux32b adder_mux(
    .in0(result_reg_out),
    .in1(adder_out),
    .sel(add_mux_sel),
    .out(adder_mux_out)
  );

  //send output out of module
  assign ostream_msg = result_reg_out;

endmodule


//control module
module cntrlpath(
  input logic clk,
  input logic reset,

  input istream_val,
  output istream_rdy,

  input ostream_rdy,
  output ostream_val,

  output logic [1:0] curr_state,


  //need for datapath signals
  input logic b_lsb,

  output logic a_mux_sel,
  output logic b_mux_sel,
  output logic result_mux_sel,
  output logic result_en,
  output logic add_mux_sel
);

  // verilator lint_off UNUSEDPARAM
  localparam STATE_IDLE = 2'b00;
  localparam STATE_CALC = 2'b01;
  localparam STATE_DONE = 2'b11;
  // verilator lint_on UNUSEDPARAM

  logic [1:0] next_state;
  logic [31:0] temp_state;
  logic [5:0] count;

  counter6b counter (
    .clk (clk),
    .rst (reset || curr_state == STATE_IDLE),
    .en (curr_state == STATE_CALC),
    .count (count)
  );
  
  // getting state
  reg32b state_register (
    .clk(clk),
    .rst(reset),
    .en(1'b1),
    .d({30'b0, next_state}),
    .q(temp_state)
  );

  assign curr_state = temp_state[1:0];
  assign istream_rdy = (curr_state == STATE_IDLE);
  assign ostream_val = (curr_state == STATE_DONE);

  // next state logic
  always_comb begin
    next_state = curr_state;
    case (curr_state)
      STATE_IDLE: 
        if (istream_val && istream_rdy)
          next_state = STATE_CALC;
      STATE_CALC:
        if (count == 31)
          next_state = STATE_DONE;
      STATE_DONE:
        if (ostream_rdy && ostream_val)
          next_state = STATE_IDLE;
      default:
        next_state = STATE_IDLE;
    endcase
  end

  //output logic 
  always_comb begin
    a_mux_sel = 0;
    b_mux_sel = 0; 
    result_mux_sel = 0;
    add_mux_sel = 0;
    result_en = 0;

    case (curr_state)
      STATE_IDLE: begin
        a_mux_sel = 0;
        b_mux_sel = 0;
        result_mux_sel = 0;
        result_en = 1;
      end

      STATE_CALC: begin
        a_mux_sel = 1;
        b_mux_sel = 1;
        result_mux_sel = 1;
        add_mux_sel = b_lsb;
        result_en = 1;
      end 

      STATE_DONE: begin
        a_mux_sel = 0;
        b_mux_sel = 0;
        result_mux_sel = 0;
        add_mux_sel = 0;
        result_en = 0;
      end
      
      default: begin
        a_mux_sel = 0;
        b_mux_sel = 0;
        result_mux_sel = 0;
        add_mux_sel = 0;
        result_en = 0;
      end
    endcase
  end
endmodule

module lab1_imul_IntMulBase
(
  input  logic        clk,
  input  logic        reset,

  input  logic        istream_val,
  output logic        istream_rdy,
  input  logic [63:0] istream_msg,

  output logic        ostream_val,
  input  logic        ostream_rdy,
  output logic [31:0] ostream_msg
);

  //linking datapath and cntrlpath modules 
  logic a_mux_sel;
  logic b_mux_sel;
  logic result_mux_sel;
  logic add_mux_sel;
  logic result_en;
  logic b_lsb;
  logic [1:0] curr_state;

  cntrlpath cpath (
    .clk (clk),
    .reset (reset),

    .istream_val (istream_val),
    .istream_rdy (istream_rdy),

    .ostream_rdy (ostream_rdy),
    .ostream_val (ostream_val),

    .b_lsb (b_lsb),

    .a_mux_sel (a_mux_sel),
    .b_mux_sel (b_mux_sel),
    .result_mux_sel (result_mux_sel),
    .add_mux_sel (add_mux_sel),
    .result_en (result_en),

    .curr_state (curr_state)
  );

  datapath dpath (
    .clk (clk),
    .reset (reset),

    .istream_val (istream_val),
    .istream_rdy (),

    .istream_msg (istream_msg),

    .a_mux_sel (a_mux_sel),
    .b_mux_sel (b_mux_sel),
    .result_mux_sel (result_mux_sel),
    .add_mux_sel (add_mux_sel),
    .result_en (result_en),
    .b_lsb (b_lsb),

    .ostream_val (),
    .ostream_rdy (ostream_rdy),
    .ostream_msg (ostream_msg)
  );



  //----------------------------------------------------------------------
  // Line Tracing
  //----------------------------------------------------------------------

  `ifndef SYNTHESIS

  logic [`VC_TRACE_NBITS-1:0] str;
  `VC_TRACE_BEGIN
  begin

    $sformat( str, "%x", istream_msg );
    vc_trace.append_val_rdy_str( trace_str, istream_val, istream_rdy, str );

    vc_trace.append_str( trace_str, "(" );

    if ( curr_state == 2'b00 )
      vc_trace.append_str( trace_str, "I" );
    else if ( curr_state == 2'b01 )
      vc_trace.append_str( trace_str, "C" );
    else if ( curr_state == 2'b11 )
      vc_trace.append_str( trace_str, "D" );
    else
      vc_trace.append_str( trace_str, "?" );

    vc_trace.append_str( trace_str, ")" );

    $sformat( str, "%x", ostream_msg );
    vc_trace.append_val_rdy_str( trace_str, ostream_val, ostream_rdy, str );

  end
  `VC_TRACE_END

  `endif /* SYNTHESIS */

endmodule

`endif /* LAB1_IMUL_INT_MUL_BASE_V */

