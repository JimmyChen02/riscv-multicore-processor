#=========================================================================
# NetRouterSwitchUnit_test
#=========================================================================
# Tests assume round-robin arbitration that resets with input 0 having
# highest priority (last_grant resets to 2).
#
# Most tests use an unordered sink: they check that every message gets
# through exactly once, whatever order arbitration picks. The rotation
# tests use an ordered sink to check the exact round-robin order.

import pytest
import random

from pymtl3 import *
from pymtl3.stdlib.test_utils import mk_test_case_table, run_sim
from pymtl3.stdlib.stream import StreamSourceFL, StreamSinkFL

from lab4_sys.NetMsg import mk_net_msg
from lab4_sys.NetRouterSwitchUnit import NetRouterSwitchUnit

#-------------------------------------------------------------------------
# Message Types
#-------------------------------------------------------------------------

NetMsgType = mk_net_msg( 32 )

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness( Component ):

  def construct( s ):

    # Instantiate models

    s.srcs  = [ StreamSourceFL( NetMsgType ) for _ in range(3) ]
    s.sunit = NetRouterSwitchUnit( p_msg_nbits=44 )
    s.sink  = StreamSinkFL( NetMsgType )

    # Connect

    s.srcs[0].ostream //= s.sunit.istream[0]
    s.srcs[1].ostream //= s.sunit.istream[1]
    s.srcs[2].ostream //= s.sunit.istream[2]
    s.sunit.ostream   //= s.sink.istream

  def done( s ):
    return s.srcs[0].done() and s.srcs[1].done() and s.srcs[2].done() and s.sink.done()

  def line_trace( s ):
    return s.srcs[0].line_trace()  + "|" + \
           s.srcs[1].line_trace()  + "|" + \
           s.srcs[2].line_trace()  + " > (" + \
           s.sunit.line_trace() + ") > " + \
           s.sink.line_trace()

#-------------------------------------------------------------------------
# Helper: configure and run the harness
#-------------------------------------------------------------------------
# Each message goes into the source given by its src field.

def run_test( msgs, cmdline_opts, src_delay=0, sink_delay=0,
              delay_mode='fixed', ordered=False, sink_msgs=None ):

  th = TestHarness()

  for i in range(3):
    th.set_param(f"top.srcs[{i}].construct",
      msgs                = [ m for m in msgs if int(m.src) == i ],
      interval_delay_mode = delay_mode,
      initial_delay       = src_delay,
      interval_delay      = src_delay )

  th.set_param("top.sink.construct",
    msgs                = msgs if sink_msgs is None else sink_msgs,
    interval_delay_mode = delay_mode,
    initial_delay       = sink_delay,
    interval_delay      = sink_delay,
    ordered             = ordered )

  th.elaborate()

  run_sim( th, cmdline_opts, duts=['sunit'] )

#-------------------------------------------------------------------------
# test_basic
#-------------------------------------------------------------------------

def test_basic( cmdline_opts ):

  msgs = [
    #           src  dest opaq  payload
    NetMsgType( 1,   0,   0x11, 0x11111111 ),
    NetMsgType( 2,   0,   0x12, 0x12121212 ),
    NetMsgType( 0,   0,   0x10, 0x10101010 ),
  ]

  run_test( msgs, cmdline_opts )

#-------------------------------------------------------------------------
# Directed test messages
#-------------------------------------------------------------------------

one = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
]

three = [
  #           src  dest opaq  payload
  NetMsgType( 1,   2,   0x11, 0x11111111 ),
  NetMsgType( 2,   1,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x10, 0x10101010 ),
]

three_diff_dest = [
  #           src  dest opaq  payload
  NetMsgType( 1,   2,   0x11, 0x11111111 ),
  NetMsgType( 2,   1,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x10, 0x10101010 ),
]

# Only one input active at a time (no contention)

only_in0 = [
  #           src  dest opaq  payload
  NetMsgType( 0,   1,   0x00, 0x00000000 ),
  NetMsgType( 0,   2,   0x01, 0x01010101 ),
  NetMsgType( 0,   3,   0x02, 0x02020202 ),
  NetMsgType( 0,   0,   0x03, 0x03030303 ),
]

only_in1 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   1,   0x10, 0x10000000 ),
  NetMsgType( 1,   2,   0x11, 0x11010101 ),
  NetMsgType( 1,   3,   0x12, 0x12020202 ),
  NetMsgType( 1,   0,   0x13, 0x13030303 ),
]

only_in2 = [
  #           src  dest opaq  payload
  NetMsgType( 2,   1,   0x20, 0x20000000 ),
  NetMsgType( 2,   2,   0x21, 0x21010101 ),
  NetMsgType( 2,   3,   0x22, 0x22020202 ),
  NetMsgType( 2,   0,   0x23, 0x23030303 ),
]

# Two inputs competing (input 1 idle)

two_in_0_2 = [
  #           src  dest opaq  payload
  NetMsgType( 0,   1,   0x30, 0x30303030 ),
  NetMsgType( 2,   1,   0x31, 0x31313131 ),
  NetMsgType( 0,   1,   0x32, 0x32323232 ),
  NetMsgType( 2,   1,   0x33, 0x33333333 ),
  NetMsgType( 0,   1,   0x34, 0x34343434 ),
  NetMsgType( 2,   1,   0x35, 0x35353535 ),
]

# All three inputs with several messages each (heavy contention)

all_in_many = [
  NetMsgType( src, (src + k) % 4, 0x40 + 4*src + k, 0x40000000 + 0x100*src + k )
  for k in range(4) for src in range(3)
]

# Payload and opaque edge values (switch must pass them through intact)

edge_values = [
  #           src  dest opaq  payload
  NetMsgType( 0,   3,   0x00, 0x00000000 ),
  NetMsgType( 1,   3,   0xff, 0xffffffff ),
  NetMsgType( 2,   3,   0x80, 0x80000000 ),
  NetMsgType( 0,   0,   0x7f, 0x7fffffff ),
]

#-------------------------------------------------------------------------
# Random test messages
#-------------------------------------------------------------------------

random.seed( 0xdeadbeef )

random_msgs = [
  NetMsgType( random.randint(0,2), random.randint(0,3),
              random.randint(0,0xff), random.randint(0,0xffffffff) )
  for _ in range(60)
]

#-------------------------------------------------------------------------
# Test Case Table (unordered sink)
#-------------------------------------------------------------------------

test_case_table = mk_test_case_table([
  (                               "msgs           src_delay sink_delay delay_mode"),
  [ "one",                         one,                  0,  0,  'fixed'  ],
  [ "three",                       three,                0,  0,  'fixed'  ],
  [ "three_diff_dest",             three_diff_dest,      0,  0,  'fixed'  ],
  [ "only_in0",                    only_in0,             0,  0,  'fixed'  ],
  [ "only_in1",                    only_in1,             0,  0,  'fixed'  ],
  [ "only_in2",                    only_in2,             0,  0,  'fixed'  ],
  [ "two_in_0_2",                  two_in_0_2,           0,  0,  'fixed'  ],
  [ "all_in_many",                 all_in_many,          0,  0,  'fixed'  ],
  [ "edge_values",                 edge_values,          0,  0,  'fixed'  ],
  [ "random",                      random_msgs,          0,  0,  'fixed'  ],

  [ "three_src_delay",             three,                3,  0,  'fixed'  ],
  [ "three_sink_delay",            three,                0,  3,  'fixed'  ],
  [ "all_in_many_src_delay",       all_in_many,          2,  0,  'fixed'  ],
  [ "all_in_many_sink_delay",      all_in_many,          0,  4,  'fixed'  ],
  [ "two_in_0_2_both_delay",       two_in_0_2,           3,  5,  'fixed'  ],
  [ "random_rand_delay",           random_msgs,          5,  5,  'random' ],
])

#-------------------------------------------------------------------------
# test
#-------------------------------------------------------------------------

@pytest.mark.parametrize( **test_case_table )
def test( test_params, cmdline_opts ):

  run_test( test_params.msgs, cmdline_opts,
            src_delay  = test_params.src_delay,
            sink_delay = test_params.sink_delay,
            delay_mode = test_params.delay_mode,
            ordered    = False )

#-------------------------------------------------------------------------
# Round-robin order tests (ordered sink)
#-------------------------------------------------------------------------
# With no source delay, all three inputs stay valid every cycle, so the
# grant order is fully determined: 0, 1, 2, 0, 1, 2, ... Sink delay only
# stalls transfers, and priority must not advance while stalled, so the
# order stays the same. If you change the reset value of last_grant or
# the arbitration algorithm, update rr_expected.

rr_in = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0xa0, 0xa0a0a0a0 ),
  NetMsgType( 0,   0,   0xa1, 0xa1a1a1a1 ),
  NetMsgType( 0,   0,   0xa2, 0xa2a2a2a2 ),
  NetMsgType( 1,   0,   0xb0, 0xb0b0b0b0 ),
  NetMsgType( 1,   0,   0xb1, 0xb1b1b1b1 ),
  NetMsgType( 1,   0,   0xb2, 0xb2b2b2b2 ),
  NetMsgType( 2,   0,   0xc0, 0xc0c0c0c0 ),
  NetMsgType( 2,   0,   0xc1, 0xc1c1c1c1 ),
  NetMsgType( 2,   0,   0xc2, 0xc2c2c2c2 ),
]

rr_expected = [
  rr_in[0], rr_in[3], rr_in[6],   # a0 b0 c0
  rr_in[1], rr_in[4], rr_in[7],   # a1 b1 c1
  rr_in[2], rr_in[5], rr_in[8],   # a2 b2 c2
]

@pytest.mark.parametrize( "sink_delay", [ 0, 3 ] )
def test_rr_order( sink_delay, cmdline_opts ):

  run_test( rr_in, cmdline_opts,
            src_delay  = 0,
            sink_delay = sink_delay,
            ordered    = True,
            sink_msgs  = rr_expected )