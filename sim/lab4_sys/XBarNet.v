// Crossbar Network

`ifndef LAB4_SYS_XBAR_NET_V
`define LAB4_SYS_XBAR_NET_V

`include "vc/net-msgs.v"
`include "vc/trace.v"
`include "vc/queues.v"

`include "lab4_sys/XBarNetRouteUnit.v"
`include "lab4_sys/XBarNetSwitchUnit.v"

//XBar network router for single cycle routing
module lab4_sys_XBarNet
#(
    parameter p_msg_nbits = 44
)
(
    input  logic                   clk,
    input  logic                   reset,

    // Input streams

    input  logic [p_msg_nbits-1:0] istream_msg [4],
    input  logic                   istream_val [4],
    output logic                   istream_rdy [4],

    // Output streams

    output logic [p_msg_nbits-1:0] ostream_msg [4],
    output logic                   ostream_val [4],
    input  logic                   ostream_rdy [4]
);

    //connecting wires
    logic [p_msg_nbits-1:0] route_msg [4][4];
    logic                   route_val [4][4];
    logic                   route_rdy [4][4];

    logic [p_msg_nbits-1:0] switch_msg [4][4];
    logic                   switch_val [4][4];
    logic                   switch_rdy [4][4];

    logic [p_msg_nbits-1:0] queue_msg [4];
    logic                   queue_val [4];
    logic                   queue_rdy [4];

    genvar i, j;

    //route units
    generate
        for (i = 0; i < 4; i++) begin: route_units
            lab4_sys_XBarNetRouteUnit#(p_msg_nbits) route_unit(
                .clk(clk),
                .reset(reset),
                .istream_msg(istream_msg[i]),
                .istream_val(istream_val[i]),
                .istream_rdy(istream_rdy[i]),
                .ostream_msg(route_msg[i]),
                .ostream_val(route_val[i]),
                .ostream_rdy(route_rdy[i])
            );
        end
    endgenerate

    //crossbar wiring
    generate
        for (i = 0; i < 4; i++) begin: xbar_wiring
            for (j = 0; j < 4; j++) begin: xbar_wiring_inner
                assign switch_msg[i][j] = route_msg[j][i];
                assign route_rdy[j][i] = switch_rdy[i][j];
                assign switch_val[i][j] = route_val[j][i];
            end
        end
    endgenerate

    //switch units + queues
    generate
        for (j = 0; j < 4; j++) begin: switch_units
            //switch units
            lab4_sys_XBarNetSwitchUnit#(p_msg_nbits) switch_unit(
                .clk(clk),
                .reset(reset),
                .istream_msg(switch_msg[j]),
                .istream_val(switch_val[j]),
                .istream_rdy(switch_rdy[j]),
                .ostream_msg(queue_msg[j]),
                .ostream_val(queue_val[j]),
                .ostream_rdy(queue_rdy[j])
            );

            //queues
            logic [2:0] num_free_entries;

            vc_Queue#(`VC_QUEUE_NORMAL, p_msg_nbits, 4) queue(
                .clk(clk),
                .reset(reset),
                .enq_val(queue_val[j]),
                .enq_rdy(queue_rdy[j]),
                .enq_msg(queue_msg[j]),
                .deq_val(ostream_val[j]),
                .deq_rdy(ostream_rdy[j]),
                .deq_msg(ostream_msg[j]),
                .num_free_entries(num_free_entries)
            );
        end
    endgenerate

    //line trace (CacheNet calls this)
    `ifndef SYNTHESIS

    `VC_TRACE_BEGIN
    begin
        vc_trace.append_str( trace_str, "x" );
    end
    `VC_TRACE_END

    `endif /* SYNTHESIS */

endmodule

`endif /* LAB4_SYS_XBAR_NET_V */