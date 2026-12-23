//========================================================================
// Network Router
//========================================================================

`ifndef LAB4_SYS_NET_ROUTER_V
`define LAB4_SYS_NET_ROUTER_V

`include "vc/net-msgs.v"
`include "vc/trace.v"
`include "vc/queues.v"

`include "lab4_sys/NetRouterRouteUnit.v"
`include "lab4_sys/NetRouterSwitchUnit.v"

module lab4_sys_NetRouter
#(
  parameter p_msg_nbits = 44
)
(
  input  logic                   clk,
  input  logic                   reset,

  // Router id (which router is this in the network?)

  input  logic     [1:0]         router_id,

  // Input streams

  input  logic [p_msg_nbits-1:0] istream_msg [3],
  input  logic                   istream_val [3],
  output logic                   istream_rdy [3],

  // Output streams

  output logic [p_msg_nbits-1:0] ostream_msg [3],
  output logic                   ostream_val [3],
  input  logic                   ostream_rdy [3]
);

  logic [p_msg_nbits-1:0] inq_deq_msg [3];
  logic                   inq_deq_val [3];
  logic                   inq_deq_rdy [3];


  logic [2:0] inq0_num_free_entries;
  logic [2:0] inq1_num_free_entries;
  logic [2:0] inq2_num_free_entries;

  vc_Queue#(`VC_QUEUE_NORMAL, p_msg_nbits, 4) inq0
  (
    .clk              (clk),
    .reset            (reset),

    .enq_val          (istream_val[0]),
    .enq_rdy          (istream_rdy[0]),
    .enq_msg          (istream_msg[0]),

    .deq_val          (inq_deq_val[0]),
    .deq_rdy          (inq_deq_rdy[0]),
    .deq_msg          (inq_deq_msg[0]),

    .num_free_entries (inq0_num_free_entries)
  );

  vc_Queue#(`VC_QUEUE_NORMAL, p_msg_nbits, 4) inq1
  (
    .clk              (clk),
    .reset            (reset),

    .enq_val          (istream_val[1]),
    .enq_rdy          (istream_rdy[1]),
    .enq_msg          (istream_msg[1]),

    .deq_val          (inq_deq_val[1]),
    .deq_rdy          (inq_deq_rdy[1]),
    .deq_msg          (inq_deq_msg[1]),

    .num_free_entries (inq1_num_free_entries)
  );

  vc_Queue#(`VC_QUEUE_NORMAL, p_msg_nbits, 4) inq2
  (
    .clk              (clk),
    .reset            (reset),

    .enq_val          (istream_val[2]),
    .enq_rdy          (istream_rdy[2]),
    .enq_msg          (istream_msg[2]),

    .deq_val          (inq_deq_val[2]),
    .deq_rdy          (inq_deq_rdy[2]),
    .deq_msg          (inq_deq_msg[2]),

    .num_free_entries (inq2_num_free_entries)
  );

  logic [p_msg_nbits-1:0] switch_msg0 [3];
  logic                   switch_val0 [3];
  logic                   switch_rdy0 [3];

  lab4_sys_NetRouterRouteUnit#(p_msg_nbits) route_unit0
  (
    .clk         (clk),
    .reset       (reset),

    .router_id   (router_id),

    .istream_msg (inq_deq_msg[0]),
    .istream_val (inq_deq_val[0]),
    .istream_rdy (inq_deq_rdy[0]),

    .ostream_msg (switch_msg0),
    .ostream_val (switch_val0),
    .ostream_rdy (switch_rdy0)
  );

  logic [p_msg_nbits-1:0] switch_msg1 [3];
  logic                   switch_val1 [3];
  logic                   switch_rdy1 [3];
  
  lab4_sys_NetRouterRouteUnit#(p_msg_nbits) route_unit1
  (
    .clk         (clk),
    .reset       (reset),

    .router_id   (router_id),

    .istream_msg (inq_deq_msg[1]),
    .istream_val (inq_deq_val[1]),
    .istream_rdy (inq_deq_rdy[1]),

    .ostream_msg (switch_msg1),
    .ostream_val (switch_val1),
    .ostream_rdy (switch_rdy1)
  );

  logic [p_msg_nbits-1:0] switch_msg2 [3];
  logic                   switch_val2 [3];
  logic                   switch_rdy2 [3];

  lab4_sys_NetRouterRouteUnit#(p_msg_nbits) route_unit2
  (
    .clk         (clk),
    .reset       (reset),

    .router_id   (router_id),

    .istream_msg (inq_deq_msg[2]),
    .istream_val (inq_deq_val[2]),
    .istream_rdy (inq_deq_rdy[2]),

    .ostream_msg (switch_msg2),
    .ostream_val (switch_val2),
    .ostream_rdy (switch_rdy2)
  );

  lab4_sys_NetRouterSwitchUnit#(p_msg_nbits) sunit0
  (
    .clk         (clk),
    .reset       (reset),

    .istream_msg ({switch_msg0[0], switch_msg1[0], switch_msg2[0]}),
    .istream_val ({switch_val0[0], switch_val1[0], switch_val2[0]}),
    .istream_rdy ({switch_rdy0[0], switch_rdy1[0], switch_rdy2[0]}),

    .ostream_msg (ostream_msg[0]),
    .ostream_val (ostream_val[0]),
    .ostream_rdy (ostream_rdy[0])
  );

  lab4_sys_NetRouterSwitchUnit#(p_msg_nbits) sunit1
  (
    .clk         (clk),
    .reset       (reset),

    .istream_msg ({switch_msg0[1], switch_msg1[1], switch_msg2[1]}),
    .istream_val ({switch_val0[1], switch_val1[1], switch_val2[1]}),
    .istream_rdy ({switch_rdy0[1], switch_rdy1[1], switch_rdy2[1]}),

    .ostream_msg (ostream_msg[1]),
    .ostream_val (ostream_val[1]),
    .ostream_rdy (ostream_rdy[1])
  );

  lab4_sys_NetRouterSwitchUnit#(p_msg_nbits) sunit2
  (
    .clk         (clk),
    .reset       (reset),

    .istream_msg ({switch_msg0[2], switch_msg1[2], switch_msg2[2]}),
    .istream_val ({switch_val0[2], switch_val1[2], switch_val2[2]}),
    .istream_rdy ({switch_rdy0[2], switch_rdy1[2], switch_rdy2[2]}),

    .ostream_msg (ostream_msg[2]),
    .ostream_val (ostream_val[2]),
    .ostream_rdy (ostream_rdy[2])
  );

  //----------------------------------------------------------------------
  // Line Tracing
  //----------------------------------------------------------------------

  `ifndef SYNTHESIS

  vc_NetMsgTrace#(p_msg_nbits) ostream0_trace
  (
    .clk   (clk),
    .reset (reset),
    .msg   (ostream_msg[0]),
    .val   (ostream_val[0]),
    .rdy   (ostream_rdy[0])
  );

  vc_NetMsgTrace#(p_msg_nbits) ostream1_trace
  (
    .clk   (clk),
    .reset (reset),
    .msg   (ostream_msg[1]),
    .val   (ostream_val[1]),
    .rdy   (ostream_rdy[1])
  );

  vc_NetMsgTrace#(p_msg_nbits) ostream2_trace
  (
    .clk   (clk),
    .reset (reset),
    .msg   (ostream_msg[2]),
    .val   (ostream_val[2]),
    .rdy   (ostream_rdy[2])
  );

  logic [`VC_TRACE_NBITS-1:0] str;
  `VC_TRACE_BEGIN
  begin

    // Line tracing for input queues

    case ( inq0_num_free_entries )
      4: vc_trace.append_str( trace_str, " " );
      3: vc_trace.append_str( trace_str, "." );
      2: vc_trace.append_str( trace_str, ":" );
      1: vc_trace.append_str( trace_str, "*" );
      0: vc_trace.append_str( trace_str, "#" );
    endcase

    case ( inq1_num_free_entries )
      4: vc_trace.append_str( trace_str, " " );
      3: vc_trace.append_str( trace_str, "." );
      2: vc_trace.append_str( trace_str, ":" );
      1: vc_trace.append_str( trace_str, "*" );
      0: vc_trace.append_str( trace_str, "#" );
    endcase

    case ( inq2_num_free_entries )
      4: vc_trace.append_str( trace_str, " " );
      3: vc_trace.append_str( trace_str, "." );
      2: vc_trace.append_str( trace_str, ":" );
      1: vc_trace.append_str( trace_str, "*" );
      0: vc_trace.append_str( trace_str, "#" );
    endcase

    vc_trace.append_str( trace_str, "|" );

    // Line tracing for switch units

    sunit0.line_trace( trace_str );
    sunit1.line_trace( trace_str );
    sunit2.line_trace( trace_str );

  end
  `VC_TRACE_END

  `endif /* SYNTHESIS */

endmodule

`endif /* NET_ROUTER_V */
