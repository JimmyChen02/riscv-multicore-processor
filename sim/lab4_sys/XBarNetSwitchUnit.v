// Crossbar Network Switch Unit

`ifndef LAB4_SYS_XBAR_NET_SWITCH_UNIT_V
`define LAB4_SYS_XBAR_NET_SWITCH_UNIT_V

module lab4_sys_XBarNetSwitchUnit
#(
    parameter p_msg_nbits = 44
)
(
    input  logic                   clk,
    input  logic                   reset,

    input  logic [p_msg_nbits-1:0] istream_msg [4],
    input  logic                   istream_val [4],
    output logic                   istream_rdy [4],

    output logic [p_msg_nbits-1:0] ostream_msg,
    output logic                   ostream_val,
    input  logic                   ostream_rdy
);

    logic [1:0] last_grant;
    logic [1:0] sel;
    logic       any_val;

    //update last grant reg
    always_ff @(posedge clk) begin
        if (reset) begin
            last_grant <= 2'd3;
        end else if (ostream_val && ostream_rdy) begin
            last_grant <= sel;
        end
    end

    //last grant round robin arbiter
    always_comb begin
        sel = last_grant;
        any_val = 1'b0;
        for (int i = 1; i <= 4; i++) begin
            logic [1:0] idx;
            idx = last_grant + 2'(i);
            if(istream_val[idx] & !any_val) begin
                sel = idx;
                any_val = 1'b1;
            end
        end
    end

    //assign outputs
    assign ostream_msg = istream_msg[sel];
    assign ostream_val = any_val;

    assign istream_rdy[0] = any_val & (sel == 2'd0) & ostream_rdy;
    assign istream_rdy[1] = any_val & (sel == 2'd1) & ostream_rdy;
    assign istream_rdy[2] = any_val & (sel == 2'd2) & ostream_rdy;
    assign istream_rdy[3] = any_val & (sel == 2'd3) & ostream_rdy;

endmodule

`endif /* LAB4_SYS_XBAR_NET_SWITCH_UNIT_V */