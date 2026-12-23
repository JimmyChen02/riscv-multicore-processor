//========================================================================
// Network Router Switch Unit
//========================================================================

`ifndef LAB4_SYS_NET_ROUTER_SWITCH_UNIT_V
`define LAB4_SYS_NET_ROUTER_SWITCH_UNIT_V

`include "vc/net-msgs.v"
`include "vc/trace.v"

module lab4_sys_NetRouterSwitchUnit
#(
  parameter p_msg_nbits = 44
)
(
  input  logic                   clk,
  input  logic                   reset,

  // Input streams

  input  logic [p_msg_nbits-1:0] istream_msg [3],
  input  logic                   istream_val [3],
  output logic                   istream_rdy [3],

  // Output stream

  output logic [p_msg_nbits-1:0] ostream_msg,
  output logic                   ostream_val,
  input  logic                   ostream_rdy
);

  logic [1:0] last_grant;
  logic [1:0] sel;
  logic       any_val;

  assign any_val = istream_val[0] | istream_val[1] | istream_val[2];

  always_comb begin
    case ( last_grant )
      2'd0: begin                         // priority: 1, 2, 0
        if      ( istream_val[1] ) sel = 2'd1;
        else if ( istream_val[2] ) sel = 2'd2;
        else                       sel = 2'd0;
      end
      2'd1: begin                         // priority: 2, 0, 1
        if      ( istream_val[2] ) sel = 2'd2;
        else if ( istream_val[0] ) sel = 2'd0;
        else                       sel = 2'd1;
      end
      default: begin                      // priority: 0, 1, 2
        if      ( istream_val[0] ) sel = 2'd0;
        else if ( istream_val[1] ) sel = 2'd1;
        else                       sel = 2'd2;
      end
    endcase
  end

  always_comb begin
    case ( sel )
      2'd0:    ostream_msg = istream_msg[0];
      2'd1:    ostream_msg = istream_msg[1];
      default: ostream_msg = istream_msg[2];
    endcase
  end

  assign ostream_val = any_val;
  assign istream_rdy[0] = istream_val[0] && ( sel == 2'd0 ) && ostream_rdy;
  assign istream_rdy[1] = istream_val[1] && ( sel == 2'd1 ) && ostream_rdy;
  assign istream_rdy[2] = istream_val[2] && ( sel == 2'd2 ) && ostream_rdy;


  always_ff @( posedge clk ) begin
    if ( reset )
      last_grant <= 2'd2;               // so input 0 has priority first
    else if ( ostream_val && ostream_rdy )
      last_grant <= sel;
  end
  //----------------------------------------------------------------------
  // Line Tracing
  //----------------------------------------------------------------------

  `ifndef SYNTHESIS

  integer num_reqs = 0;

  logic [`VC_TRACE_NBITS-1:0] str;
  `VC_TRACE_BEGIN
  begin

    num_reqs = istream_val[0] + istream_val[1] + istream_val[2];

    case ( num_reqs )
      0: vc_trace.append_str( trace_str, " " );
      1: vc_trace.append_str( trace_str, "." );
      2: vc_trace.append_str( trace_str, ":" );
      3: vc_trace.append_str( trace_str, "#" );
    endcase

  end
  `VC_TRACE_END

  `endif /* SYNTHESIS */

endmodule

`endif /* NET_ROUTER_SWITCH_UNIT_V */
