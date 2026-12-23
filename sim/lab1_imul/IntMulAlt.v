//=========================================================================
// Integer Multiplier Variable-Latency Implementation
//=========================================================================

`ifndef LAB1_IMUL_INT_MUL_ALT_V
`define LAB1_IMUL_INT_MUL_ALT_V

`include "vc/trace.v"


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
  input logic [5:0] shift,
  output logic [31:0] out
);
  assign out = in >> shift;
endmodule

//32 bit left shifter
module leftshift32b(
  input logic [31:0] in,
  input logic [5:0] shift,
  output logic [31:0] out
);
  assign out = in << shift;
endmodule

module optimizer(
  input  logic [31:0] b,
  output logic [5:0]  jump,
  output logic        done
);

  assign done = (b == 32'b0);

  always_comb begin
    casez (b)
      32'b????_????_????_????_????_????_????_???1: jump = 6'd1;
      32'b????_????_????_????_????_????_????_??10: jump = 6'd1;
      32'b????_????_????_????_????_????_????_?100: jump = 6'd2;
      32'b????_????_????_????_????_????_????_1000: jump = 6'd3;
      32'b????_????_????_????_????_????_???1_0000: jump = 6'd4;
      32'b????_????_????_????_????_????_??10_0000: jump = 6'd5;
      32'b????_????_????_????_????_????_?100_0000: jump = 6'd6;
      32'b????_????_????_????_????_????_1000_0000: jump = 6'd7;
      32'b????_????_????_????_????_???1_0000_0000: jump = 6'd8;
      32'b????_????_????_????_????_??10_0000_0000: jump = 6'd9;
      32'b????_????_????_????_????_?100_0000_0000: jump = 6'd10;
      32'b????_????_????_????_????_1000_0000_0000: jump = 6'd11;
      32'b????_????_????_????_???1_0000_0000_0000: jump = 6'd12;
      32'b????_????_????_????_??10_0000_0000_0000: jump = 6'd13;
      32'b????_????_????_????_?100_0000_0000_0000: jump = 6'd14;
      32'b????_????_????_????_1000_0000_0000_0000: jump = 6'd15;
      32'b????_????_????_???1_0000_0000_0000_0000: jump = 6'd16;
      32'b????_????_????_??10_0000_0000_0000_0000: jump = 6'd17;
      32'b????_????_????_?100_0000_0000_0000_0000: jump = 6'd18;
      32'b????_????_????_1000_0000_0000_0000_0000: jump = 6'd19;
      32'b????_????_???1_0000_0000_0000_0000_0000: jump = 6'd20;
      32'b????_????_??10_0000_0000_0000_0000_0000: jump = 6'd21;
      32'b????_????_?100_0000_0000_0000_0000_0000: jump = 6'd22;
      32'b????_????_1000_0000_0000_0000_0000_0000: jump = 6'd23;
      32'b????_???1_0000_0000_0000_0000_0000_0000: jump = 6'd24;
      32'b????_??10_0000_0000_0000_0000_0000_0000: jump = 6'd25;
      32'b????_?100_0000_0000_0000_0000_0000_0000: jump = 6'd26;
      32'b????_1000_0000_0000_0000_0000_0000_0000: jump = 6'd27;
      32'b???1_0000_0000_0000_0000_0000_0000_0000: jump = 6'd28;
      32'b??10_0000_0000_0000_0000_0000_0000_0000: jump = 6'd29;
      32'b?100_0000_0000_0000_0000_0000_0000_0000: jump = 6'd30;
      32'b1000_0000_0000_0000_0000_0000_0000_0000: jump = 6'd31;
      default: jump = 6'd0;
    endcase
  end

endmodule

module cycle_cntr(
  input logic clk,
  input logic reset,
  input logic en,
  input logic [5:0] increment,
  output logic [5:0] cycle
);
  always_ff @(posedge clk)
    if(reset)
      cycle <= '0;
    else if(en)
      cycle <= cycle + increment;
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

  input logic cntr_rst,
  input logic cntr_en,
  output logic [5:0] cycle,
  output logic opp_done,

  output logic        ostream_val,
  input  logic        ostream_rdy,
  output logic [31:0] ostream_msg
);

  //a mux, a register, and right shifter data path links (Middle Third of diagram)
  logic [31:0] a_mux_out;
  logic [31:0] a_reg_out;
  logic [31:0] a_shift_out;

  logic [31:0] b_mux_out;
  logic [31:0] b_reg_out;
  logic [31:0] b_shift_out;

  logic [31:0] result_mux_out;
  logic [31:0] result_reg_out;
  logic [31:0] adder_out;
  logic [31:0] adder_mux_out;

  logic [5:0] opp_out;

  assign b_lsb = b_reg_out[0];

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
    .shift(opp_out),
    .out(a_shift_out)
  );

  //optimizer and new cycle counter for ALT design
  
  optimizer opp(
    .b(b_reg_out),
    .jump(opp_out),
    .done(opp_done)
  );

  cycle_cntr cycle_counter(
    .clk(clk),
    .reset(cntr_rst),
    .en(cntr_en),
    .increment(opp_out),
    .cycle(cycle)
  );

  //b mux, b register, and left shifter data path links (Top Third of diagram)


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
    .shift(opp_out),
    .out(b_shift_out)
  );

  //result mux, result register, adder, and adder mux data path links (bottom third of diagram)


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


module cntrlpath(
  input logic clk,
  input logic reset,

  input logic istream_val,
  output logic istream_rdy,

  input logic ostream_rdy,
  output logic ostream_val,

  //need for datapath signals
  input logic b_lsb,

  output logic a_mux_sel,
  output logic b_mux_sel,
  output logic result_mux_sel,
  output logic result_en,
  output logic add_mux_sel,

  //alt design
  input logic opp_done,
  output logic cntr_rst,
  output logic cntr_en
);

  typedef enum logic [1:0] {STATE_IDLE, STATE_CALC, STATE_DONE} state_t;
  state_t state;
  state_t next_state;

  assign istream_rdy = (state == STATE_IDLE);
  assign ostream_val = (state == STATE_DONE);

  //next state logic
  always_ff @(posedge clk) begin
    if(reset) begin
      state <= STATE_IDLE;
    end else begin
      state <= next_state;
    end
  end
  //state transition logic
  always_comb begin
    next_state = state;
    case (state)
      STATE_IDLE: begin
        if (istream_val) begin
          next_state = STATE_CALC;
        end
      end
      STATE_CALC: begin
        if(opp_done) begin
          next_state = STATE_DONE;
        end
      end
      STATE_DONE: begin
        if (ostream_rdy) begin
          next_state = STATE_IDLE;
        end
      end
      default: begin
        next_state = STATE_IDLE;
      end
    endcase
  end
  //output logic 
  always_comb begin
    a_mux_sel = 1'b0;
    b_mux_sel = 1'b0;
    result_mux_sel = 1'b0;
    add_mux_sel = 1'b0;
    result_en = 1'b0;
    cntr_rst = 1'b0;
    cntr_en = 1'b0;

    case (state)
      STATE_IDLE: begin
        result_en = 1'b1;
        cntr_rst = 1'b1;
      end

      STATE_CALC: begin
        a_mux_sel = 1'b1;
        b_mux_sel = 1'b1;
        result_mux_sel = 1'b1;
        add_mux_sel = b_lsb;
        result_en = 1'b1;
        cntr_rst = 1'b0;
        cntr_en = !opp_done;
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

module lab1_imul_IntMulAlt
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

  logic a_mux_sel;
  logic b_mux_sel;
  logic result_mux_sel;
  logic add_mux_sel;
  logic result_en;

  logic b_lsb;

  logic opp_done;
  logic cntr_rst;
  logic cntr_en;

  logic [5:0] cycle;


  cntrlpath cpath (
    .clk            (clk),
    .reset          (reset),

    .istream_val    (istream_val),
    .istream_rdy    (istream_rdy),

    .ostream_rdy    (ostream_rdy),
    .ostream_val    (ostream_val),

    .b_lsb          (b_lsb),

    .a_mux_sel      (a_mux_sel),
    .b_mux_sel      (b_mux_sel),
    .result_mux_sel (result_mux_sel),
    .result_en      (result_en),
    .add_mux_sel    (add_mux_sel),

    .opp_done       (opp_done),
    .cntr_rst       (cntr_rst),
    .cntr_en        (cntr_en)
  );

  datapath dpath (
    .clk            (clk),
    .reset          (reset),

    .istream_val    (istream_val),
    .istream_rdy    (),       // Controlled by cpath
    .istream_msg    (istream_msg),

    .a_mux_sel      (a_mux_sel),
    .b_mux_sel      (b_mux_sel),
    .result_mux_sel (result_mux_sel),
    .add_mux_sel    (add_mux_sel),
    .result_en      (result_en),

    .b_lsb          (b_lsb),

    .cntr_rst       (cntr_rst),
    .cntr_en        (cntr_en),
    .cycle          (cycle),
    .opp_done       (opp_done),

    .ostream_val    (),       // Controlled by cpath
    .ostream_rdy    (ostream_rdy),
    .ostream_msg    (ostream_msg)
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


    vc_trace.append_str( trace_str, ")" );

    $sformat( str, "%x", ostream_msg );
    vc_trace.append_val_rdy_str( trace_str, ostream_val, ostream_rdy, str );

  end
  `VC_TRACE_END

  `endif /* SYNTHESIS */

endmodule

`endif /* LAB1_IMUL_INT_MUL_ALT_V */

