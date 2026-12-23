// Crossbar Network Route Unit

`ifndef LAB4_SYS_XBAR_NET_ROUTE_UNIT_V
`define LAB4_SYS_XBAR_NET_ROUTE_UNIT_V

`include "vc/net-msgs.v"

module lab4_sys_XBarNetRouteUnit
#(
    parameter p_msg_nbits = 44
)
(
    input  logic                   clk,
    input  logic                   reset,

    input  logic [p_msg_nbits-1:0] istream_msg,
    input  logic                   istream_val,
    output logic                   istream_rdy,

    output logic [p_msg_nbits-1:0] ostream_msg [4],
    output logic                   ostream_val [4],
    input  logic                   ostream_rdy [4]
);
    net_msg_hdr_t istream_msg_hdr;
    assign istream_msg_hdr = istream_msg[`VC_NET_MSGS_HDR(p_msg_nbits)];

    assign ostream_msg[0] = istream_msg;
    assign ostream_msg[1] = istream_msg;
    assign ostream_msg[2] = istream_msg;
    assign ostream_msg[3] = istream_msg;

    assign ostream_val[0] = istream_val & (istream_msg_hdr.dest == 2'd0);
    assign ostream_val[1] = istream_val & (istream_msg_hdr.dest == 2'd1);
    assign ostream_val[2] = istream_val & (istream_msg_hdr.dest == 2'd2);
    assign ostream_val[3] = istream_val & (istream_msg_hdr.dest == 2'd3);

    assign istream_rdy = ostream_rdy[istream_msg_hdr.dest];

endmodule

`endif /* LAB4_SYS_XBAR_NET_ROUTE_UNIT_V */