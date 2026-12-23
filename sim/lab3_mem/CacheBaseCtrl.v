//=========================================================================
// Base Blocking Cache Control
//=========================================================================

`ifndef LAB3_MEM_CACHE_BASE_CTRL_V
`define LAB3_MEM_CACHE_BASE_CTRL_V

`include "vc/mem-msgs.v"

module lab3_mem_CacheBaseCtrl
#(
  parameter p_num_banks = 1
)
(
  input  logic        clk,
  input  logic        reset,

  // Processor <-> Cache Interface

  input  logic        proc2cache_reqstream_val,
  output logic        proc2cache_reqstream_rdy,

  output logic        proc2cache_respstream_val,
  input  logic        proc2cache_respstream_rdy,

  // Cache <-> Memory Interface

  output logic        cache2mem_reqstream_val,
  input  logic        cache2mem_reqstream_rdy,

  input  logic        cache2mem_respstream_val,
  output logic        cache2mem_respstream_rdy,

  // Control signals (ctrl -> dpath)

  output logic        cachereq_en,
  output logic        memresp_en,
  output logic        write_data_mux_sel,
  output logic        wben_mux_sel,
  output logic        tag_array_ren,
  output logic        tag_array_wen,
  output logic        data_array_ren,
  output logic        data_array_wen,
  output logic        read_data_zero_mux_sel,
  output logic        read_data_reg_en,
  output logic        evict_addr_reg_en,
  output logic        memreq_addr_mux_sel,
  output logic [2:0]  memreq_type,
  output logic [2:0]  cacheresp_type,
  output logic        hit,

  // Status signals (dpath -> ctrl)

  input  logic [2:0]  cachereq_type,
  input  logic [3:0]  cachereq_idx,
  input  logic        tag_match
);

  localparam c_read  = 3'd0;
  localparam c_write = 3'd1;
  localparam c_init  = 3'd2;

  // State Definitions

  localparam STATE_IDLE              = 5'd0;
  localparam STATE_TAG_CHECK         = 5'd1;
  localparam STATE_INIT_DATA_ACCESS  = 5'd2;
  localparam STATE_READ_DATA_ACCESS  = 5'd3;
  localparam STATE_WRITE_DATA_ACCESS = 5'd4;
  localparam STATE_REFILL_REQUEST    = 5'd5;
  localparam STATE_REFILL_WAIT       = 5'd6;
  localparam STATE_REFILL_UPDATE     = 5'd7;
  localparam STATE_EVICT_PREPARE     = 5'd8;
  localparam STATE_EVICT_REQUEST     = 5'd9;
  localparam STATE_EVICT_WAIT        = 5'd10;
  localparam STATE_WAIT              = 5'd11;

  //Dirty bits
  logic [15:0] valid_bits;
  logic [15:0] dirty_bits;

  logic        valid_wen;
  logic        dirty_wen;
  logic        dirty_wdata;

  always_ff @(posedge clk) begin
    if ( reset ) begin
      valid_bits <= 16'b0;
      dirty_bits <= 16'b0;
    end
    else begin
      if ( valid_wen ) valid_bits[cachereq_idx] <= 1'b1;
      if ( dirty_wen ) dirty_bits[cachereq_idx] <= dirty_wdata;
    end
  end

  logic line_valid;
  logic line_dirty;
  assign line_valid = valid_bits[cachereq_idx];
  assign line_dirty = dirty_bits[cachereq_idx];

  // Hit detection
  logic tc_hit;
  assign tc_hit = line_valid && tag_match;

  logic hit_reg;
  always_ff @(posedge clk) begin
    if ( reset )
      hit_reg <= 1'b0;
    else if ( state_reg == STATE_TAG_CHECK )
      hit_reg <= tc_hit && ( cachereq_type != c_init );
  end

  assign hit            = hit_reg;
  assign cacheresp_type = cachereq_type;

  // State register
  logic [4:0] state_reg, state_next;

  always_ff @(posedge clk) begin
    if ( reset ) state_reg <= STATE_IDLE;
    else         state_reg <= state_next;
  end

  // Next state logic
  always_comb begin
    state_next = state_reg;
    case ( state_reg )

      STATE_IDLE:
        if ( proc2cache_reqstream_val ) state_next = STATE_TAG_CHECK;

      STATE_TAG_CHECK:
        if      ( cachereq_type == c_init )             state_next = STATE_INIT_DATA_ACCESS;
        else if ( tc_hit && cachereq_type == c_read  )  state_next = STATE_READ_DATA_ACCESS;
        else if ( tc_hit && cachereq_type == c_write )  state_next = STATE_WRITE_DATA_ACCESS;
        else if ( line_valid && line_dirty )            state_next = STATE_EVICT_PREPARE;
        else                                            state_next = STATE_REFILL_REQUEST;

      STATE_INIT_DATA_ACCESS:   state_next = STATE_WAIT;
      STATE_READ_DATA_ACCESS:   state_next = STATE_WAIT;
      STATE_WRITE_DATA_ACCESS:  state_next = STATE_WAIT;

      STATE_EVICT_PREPARE:      state_next = STATE_EVICT_REQUEST;

      STATE_EVICT_REQUEST:
        if ( cache2mem_reqstream_rdy ) state_next = STATE_EVICT_WAIT;

      STATE_EVICT_WAIT:
        if ( cache2mem_respstream_val ) state_next = STATE_REFILL_REQUEST;

      STATE_REFILL_REQUEST:
        if ( cache2mem_reqstream_rdy ) state_next = STATE_REFILL_WAIT;

      STATE_REFILL_WAIT:
        if ( cache2mem_respstream_val ) state_next = STATE_REFILL_UPDATE;

      STATE_REFILL_UPDATE:
        if ( cachereq_type == c_read ) state_next = STATE_READ_DATA_ACCESS;
        else state_next = STATE_WRITE_DATA_ACCESS;

      STATE_WAIT:
        if ( proc2cache_respstream_rdy ) state_next = STATE_IDLE;

      default:
        state_next = STATE_IDLE;

    endcase
  end

  //signals to dpath
  always_comb begin

    proc2cache_reqstream_rdy  = 0;
    proc2cache_respstream_val = 0;
    cache2mem_reqstream_val   = 0;
    cache2mem_respstream_rdy  = 0;

    cachereq_en               = 0;
    memresp_en                = 0;
    write_data_mux_sel        = 0;
    wben_mux_sel              = 0;
    tag_array_ren             = 0;
    tag_array_wen             = 0;
    data_array_ren            = 0;
    data_array_wen            = 0;
    read_data_zero_mux_sel    = 0;
    read_data_reg_en          = 0;
    evict_addr_reg_en         = 0;
    memreq_addr_mux_sel       = 0;
    memreq_type               = c_read;

    valid_wen                 = 0;
    dirty_wen                 = 0;
    dirty_wdata               = 0;

    case ( state_reg )

      STATE_IDLE: begin
        proc2cache_reqstream_rdy = 1;
        cachereq_en              = 1;
      end

      STATE_TAG_CHECK: begin
        tag_array_ren = 1;
      end

      STATE_INIT_DATA_ACCESS: begin
        tag_array_wen          = 1;
        data_array_wen         = 1;
        write_data_mux_sel     = 0;
        wben_mux_sel           = 0;
        read_data_zero_mux_sel = 1;
        read_data_reg_en       = 1;
        valid_wen              = 1;
        dirty_wen              = 1;
        dirty_wdata            = 0;
      end

      STATE_READ_DATA_ACCESS: begin
        data_array_ren         = 1;
        read_data_zero_mux_sel = 0;
        read_data_reg_en       = 1;
      end

      STATE_WRITE_DATA_ACCESS: begin
        data_array_wen         = 1;
        write_data_mux_sel     = 0;
        wben_mux_sel           = 0;
        read_data_zero_mux_sel = 1;
        read_data_reg_en       = 1;
        dirty_wen              = 1;
        dirty_wdata            = 1;
      end

      STATE_EVICT_PREPARE: begin
        tag_array_ren          = 1;
        data_array_ren         = 1;
        read_data_zero_mux_sel = 0;
        read_data_reg_en       = 1;
        evict_addr_reg_en      = 1;
      end

      STATE_EVICT_REQUEST: begin
        cache2mem_reqstream_val = 1;
        memreq_type             = c_write;
        memreq_addr_mux_sel     = 0;
      end

      STATE_EVICT_WAIT: begin
        cache2mem_respstream_rdy = 1;
      end

      STATE_REFILL_REQUEST: begin
        cache2mem_reqstream_val = 1;
        memreq_type             = c_read;
        memreq_addr_mux_sel     = 1;
      end

      STATE_REFILL_WAIT: begin
        cache2mem_respstream_rdy = 1;
        memresp_en               = cache2mem_respstream_val;
      end

      STATE_REFILL_UPDATE: begin
        tag_array_wen      = 1;
        data_array_wen     = 1;
        write_data_mux_sel = 1;
        wben_mux_sel       = 1;
        valid_wen          = 1;
        dirty_wen          = 1;
        dirty_wdata        = 0;
      end

      STATE_WAIT: begin
        proc2cache_respstream_val = 1;
      end

      default: ;

    endcase
  end

endmodule

`endif