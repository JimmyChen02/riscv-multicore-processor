//=========================================================================
// Alt Blocking Cache Datapath
//=========================================================================

`ifndef LAB3_MEM_CACHE_ALT_DPATH_V
`define LAB3_MEM_CACHE_ALT_DPATH_V

`include "vc/mem-msgs.v"
`include "vc/regs.v"
`include "vc/muxes.v"
`include "vc/srams.v"

module lab3_mem_CacheAltDpath
#(
  parameter p_num_banks = 1
)
(
  input  logic          clk,
  input  logic          reset,

  // Processor <-> Cache Interface

  input  mem_req_4B_t   proc2cache_reqstream_msg,
  output mem_resp_4B_t  proc2cache_respstream_msg,

  // Cache <-> Memory Interface

  output mem_req_16B_t  cache2mem_reqstream_msg,
  input  mem_resp_16B_t cache2mem_respstream_msg,

  // Control signals (ctrl -> dpath)

  input  logic          cachereq_en,
  input  logic          memresp_en,
  input  logic          write_data_mux_sel,
  input  logic          wben_mux_sel,
  input  logic          tag_array_ren,
  input  logic          tag_array_wen,
  input  logic          data_array_ren,
  input  logic          data_array_wen,
  input  logic          way_sel,
  input  logic          read_data_zero_mux_sel,
  input  logic          read_data_reg_en,
  input  logic          evict_addr_reg_en,
  input  logic          memreq_addr_mux_sel,
  input  logic [2:0]    memreq_type,
  input  logic [2:0]    cacheresp_type,
  input  logic          hit,
  output logic [2:0]    cachereq_type,
  output logic [2:0]    cachereq_idx,
  output logic          tag_match0,
  output logic          tag_match1
);

  vc_EnResetReg#(3) cachereq_type_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (cachereq_en),
    .d      (proc2cache_reqstream_msg.type_),
    .q      (cachereq_type)
  );

  logic [7:0] cachereq_opaque_reg_out;
  vc_EnResetReg#(8) cachereq_opaque_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (cachereq_en),
    .d      (proc2cache_reqstream_msg.opaque),
    .q      (cachereq_opaque_reg_out)
  );

  logic [31:0] cachereq_addr_reg_out;
  vc_EnResetReg#(32) cachereq_addr_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (cachereq_en),
    .d      (proc2cache_reqstream_msg.addr),
    .q      (cachereq_addr_reg_out)
  );

  logic [31:0] cachereq_data_reg_out;
  vc_EnResetReg#(32) cachereq_data_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (cachereq_en),
    .d      (proc2cache_reqstream_msg.data),
    .q      (cachereq_data_reg_out)
  );

  logic [24:0] cachereq_tag;
  logic [1:0]  cachereq_word_offset;

  assign cachereq_tag = cachereq_addr_reg_out[31:7];
  assign cachereq_word_offset = cachereq_addr_reg_out[3:2];
  assign cachereq_idx = ( p_num_banks == 4 ) ? cachereq_addr_reg_out[8:6] : cachereq_addr_reg_out[6:4];

  logic [127:0] memresp_data_reg_out;
  vc_EnResetReg#(128) memresp_data_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (memresp_en),
    .d      (cache2mem_respstream_msg.data),
    .q      (memresp_data_reg_out)
  );

  logic [127:0] repl_out;
  assign repl_out = {4{cachereq_data_reg_out}};

  logic [127:0] write_data_mux_out;
  vc_Mux2#(128) write_data_mux
  (
    .in0    (repl_out),
    .in1    (memresp_data_reg_out),
    .sel    (write_data_mux_sel),
    .out    (write_data_mux_out)
  );

  logic [15:0] wben_decoded;
  assign wben_decoded = 16'h000f << {cachereq_word_offset, 2'b00};

  logic [15:0] wben_mux_out;
  vc_Mux2#(16) wben_mux
  (
    .in0    (wben_decoded),
    .in1    (16'hffff),
    .sel    (wben_mux_sel),
    .out    (wben_mux_out)
  );

  logic tag_array0_wen;
  logic tag_array1_wen;
  logic data_array0_wen;
  logic data_array1_wen;

  assign tag_array0_wen  = tag_array_wen  & ~way_sel;
  assign tag_array1_wen  = tag_array_wen  &  way_sel;
  assign data_array0_wen = data_array_wen & ~way_sel;
  assign data_array1_wen = data_array_wen &  way_sel;

  logic [24:0] tag_array0_read_data;
  vc_CombinationalBitSRAM_1rw#(25,8) tag_array0
  (
    .clk        (clk),
    .reset      (reset),
    .read_en    (tag_array_ren),
    .read_addr  (cachereq_idx),
    .read_data  (tag_array0_read_data),
    .write_en   (tag_array0_wen),
    .write_addr (cachereq_idx),
    .write_data (cachereq_tag)
  );

  logic [24:0] tag_array1_read_data;
  vc_CombinationalBitSRAM_1rw#(25,8) tag_array1
  (
    .clk        (clk),
    .reset      (reset),
    .read_en    (tag_array_ren),
    .read_addr  (cachereq_idx),
    .read_data  (tag_array1_read_data),
    .write_en   (tag_array1_wen),
    .write_addr (cachereq_idx),
    .write_data (cachereq_tag)
  );

  assign tag_match0 = ( tag_array0_read_data == cachereq_tag );
  assign tag_match1 = ( tag_array1_read_data == cachereq_tag );

  logic [127:0] data_array0_read_data;
  vc_CombinationalSRAM_1rw#(128,8) data_array0
  (
    .clk           (clk),
    .reset         (reset),
    .read_en       (data_array_ren),
    .read_addr     (cachereq_idx),
    .read_data     (data_array0_read_data),
    .write_en      (data_array0_wen),
    .write_byte_en (wben_mux_out),
    .write_addr    (cachereq_idx),
    .write_data    (write_data_mux_out)
  );

  logic [127:0] data_array1_read_data;
  vc_CombinationalSRAM_1rw#(128,8) data_array1
  (
    .clk           (clk),
    .reset         (reset),
    .read_en       (data_array_ren),
    .read_addr     (cachereq_idx),
    .read_data     (data_array1_read_data),
    .write_en      (data_array1_wen),
    .write_byte_en (wben_mux_out),
    .write_addr    (cachereq_idx),
    .write_data    (write_data_mux_out)
  );

  logic [127:0] data_array_read_data;
  vc_Mux2#(128) data_way_mux
  (
    .in0    (data_array0_read_data),
    .in1    (data_array1_read_data),
    .sel    (way_sel),
    .out    (data_array_read_data)
  );

  logic [24:0] tag_array_read_data;
  vc_Mux2#(25) tag_way_mux
  (
    .in0    (tag_array0_read_data),
    .in1    (tag_array1_read_data),
    .sel    (way_sel),
    .out    (tag_array_read_data)
  );

  logic [127:0] read_data_zero_mux_out;
  vc_Mux2#(128) read_data_zero_mux
  (
    .in0    (data_array_read_data),
    .in1    (128'b0),
    .sel    (read_data_zero_mux_sel),
    .out    (read_data_zero_mux_out)
  );

  logic [127:0] read_data_reg_out;
  vc_EnResetReg#(128) read_data_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (read_data_reg_en),
    .d      (read_data_zero_mux_out),
    .q      (read_data_reg_out)
  );

  logic [31:0] read_word;
  vc_Mux4#(32) read_word_mux
  (
    .in0    (read_data_reg_out[ 31: 0]),
    .in1    (read_data_reg_out[ 63:32]),
    .in2    (read_data_reg_out[ 95:64]),
    .in3    (read_data_reg_out[127:96]),
    .sel    (cachereq_word_offset),
    .out    (read_word)
  );

  logic [31:0] evict_addr;
  assign evict_addr = { tag_array_read_data, cachereq_addr_reg_out[6:4], 4'b0000 };

  logic [31:0] evict_addr_reg_out;
  vc_EnResetReg#(32) evict_addr_reg
  (
    .clk    (clk),
    .reset  (reset),
    .en     (evict_addr_reg_en),
    .d      (evict_addr),
    .q      (evict_addr_reg_out)
  );

  logic [31:0] refill_addr;
  assign refill_addr = { cachereq_addr_reg_out[31:4], 4'b0000 };

  logic [31:0] memreq_addr;
  vc_Mux2#(32) memreq_addr_mux
  (
    .in0    (evict_addr_reg_out),
    .in1    (refill_addr),
    .sel    (memreq_addr_mux_sel),
    .out    (memreq_addr)
  );

  assign cache2mem_reqstream_msg.type_  = memreq_type;
  assign cache2mem_reqstream_msg.opaque = 8'b0;
  assign cache2mem_reqstream_msg.addr   = memreq_addr;
  assign cache2mem_reqstream_msg.len    = 4'b0;
  assign cache2mem_reqstream_msg.data   = read_data_reg_out;

  assign proc2cache_respstream_msg.type_  = cacheresp_type;
  assign proc2cache_respstream_msg.opaque = cachereq_opaque_reg_out;
  assign proc2cache_respstream_msg.test   = { 1'b0, hit };
  assign proc2cache_respstream_msg.len    = 2'b0;
  assign proc2cache_respstream_msg.data   = read_word;

endmodule

`endif