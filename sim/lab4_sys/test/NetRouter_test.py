#=========================================================================
# NetRouter_test
#=========================================================================
# Tests assume shortest-path routing with this output port mapping:
#   port 0 : terminal (eject)
#   port 1 : toward router_id + 1
#   port 2 : toward router_id - 1
# Ties (2 hops either way) go out port 1.
#
# Arbitration is round-robin, so when several inputs send to the same
# output the arrival order depends on timing. Those tests use unordered
# sinks. Tests where only one input sends use ordered sinks, since a
# single input's messages must leave each output in the order sent.

import pytest
import random

from pymtl3 import *
from pymtl3.stdlib.test_utils import mk_test_case_table, run_sim
from pymtl3.stdlib.stream import StreamSourceFL, StreamSinkFL

from lab4_sys.NetMsg import mk_net_msg
from lab4_sys.NetRouter import NetRouter

#-------------------------------------------------------------------------
# Message Types
#-------------------------------------------------------------------------

NetMsgType = mk_net_msg( 32 )

#-------------------------------------------------------------------------
# expected_port
#-------------------------------------------------------------------------


def expected_port( msg, router_id ):
  hops = ( int(msg.dest) - router_id ) % 4
  if hops == 0: return 0   # arrived: terminal
  if hops == 3: return 2   # one hop in the decreasing direction
  return 1                 # one hop increasing, or 2-hop tie

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness( Component ):

  def construct( s, router_id=0 ):

    # Instantiate models

    s.srcs   = [ StreamSourceFL( NetMsgType ) for _ in range(3) ]
    s.router = NetRouter( p_msg_nbits=44 )
    s.sinks  = [ StreamSinkFL( NetMsgType ) for _ in range(3) ]

    # Connect

    s.router.router_id //= router_id
    for i in range(3):
      s.srcs[i].ostream   //= s.router.istream[i]
      s.router.ostream[i] //= s.sinks[i].istream

  def done( s ):
    for i in range(3):
      if not s.srcs[i].done() or not s.sinks[i].done():
        return False
    return True

  def line_trace( s ):
    srcs_str  = "|".join([ src.line_trace()  for src  in s.srcs  ])
    sinks_str = "|".join([ sink.line_trace() for sink in s.sinks ])
    return f"{srcs_str} > ({s.router.line_trace()}) > {sinks_str}"

#-------------------------------------------------------------------------
# Helper: configure and run the harness
#-------------------------------------------------------------------------
# Each message is injected on the input port given by its src field
# (src must be 0, 1, or 2) and is expected on expected_port().

def run_test( msgs, router_id, cmdline_opts, src_delay=0, sink_delay=0,
              delay_mode='fixed', ordered=False ):

  th = TestHarness( router_id=router_id )

  for i in range(3):
    th.set_param(f"top.srcs[{i}].construct",
      msgs                = [ m for m in msgs if int(m.src) == i ],
      interval_delay_mode = delay_mode,
      initial_delay       = src_delay,
      interval_delay      = src_delay )

  for p in range(3):
    th.set_param(f"top.sinks[{p}].construct",
      msgs                = [ m for m in msgs if expected_port( m, router_id ) == p ],
      interval_delay_mode = delay_mode,
      initial_delay       = sink_delay,
      interval_delay      = sink_delay,
      ordered             = ordered )

  th.elaborate()

  run_sim( th, cmdline_opts, duts=['router'] )

#-------------------------------------------------------------------------
# test_basic
#-------------------------------------------------------------------------

def test_basic( cmdline_opts ):

  msgs = [
    #           src  dest opaq  payload
    NetMsgType( 1,   0,   0x10, 0x10101010 ),
    NetMsgType( 2,   1,   0x11, 0x11111111 ),
    NetMsgType( 0,   2,   0x12, 0x12121212 ),
  ]

  run_test( msgs, 0, cmdline_opts )

#-------------------------------------------------------------------------
# Directed test messages
#-------------------------------------------------------------------------

one = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
]

rotate0 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   0,   0x10, 0x10101010 ),
  NetMsgType( 2,   1,   0x11, 0x11111111 ),
  NetMsgType( 0,   2,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x13, 0x13131313 ),
]

rotate1 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   3,   0x13, 0x13131313 ),
  NetMsgType( 2,   0,   0x10, 0x10101010 ),
  NetMsgType( 0,   1,   0x11, 0x11111111 ),
  NetMsgType( 0,   2,   0x12, 0x12121212 ),
]

rotate2 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   2,   0x12, 0x12121212 ),
  NetMsgType( 2,   3,   0x13, 0x13131313 ),
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
  NetMsgType( 0,   1,   0x11, 0x11111111 ),
]

rotate3 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   1,   0x11, 0x11111111 ),
  NetMsgType( 2,   2,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x13, 0x13131313 ),
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
]

all_to_dest0 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   0,   0x10, 0x10101010 ),
  NetMsgType( 2,   0,   0x11, 0x11111111 ),
  NetMsgType( 0,   0,   0x12, 0x12121212 ),
]

all_to_dest1 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   1,   0x10, 0x10101010 ),
  NetMsgType( 2,   1,   0x11, 0x11111111 ),
  NetMsgType( 0,   1,   0x12, 0x12121212 ),
]

all_to_dest2 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   2,   0x10, 0x10101010 ),
  NetMsgType( 2,   2,   0x11, 0x11111111 ),
  NetMsgType( 0,   2,   0x12, 0x12121212 ),
]

all_to_dest3 = [
  #           src  dest opaq  payload
  NetMsgType( 1,   3,   0x10, 0x10101010 ),
  NetMsgType( 2,   3,   0x11, 0x11111111 ),
  NetMsgType( 0,   3,   0x12, 0x12121212 ),
]

# Several messages from every input to every destination (heavy
# contention on every output port)

all_to_all = [
  NetMsgType( src, dest, 0x40 + 4*src + dest, 0x40000000 + 0x100*src + dest )
  for src in range(3) for dest in range(4)
]

# One input only, sending to every destination: no contention, so each
# output must see this input's messages in the order they were sent

single_src0 = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0x50, 0x50505050 ),
  NetMsgType( 0,   1,   0x51, 0x51515151 ),
  NetMsgType( 0,   2,   0x52, 0x52525252 ),
  NetMsgType( 0,   3,   0x53, 0x53535353 ),
  NetMsgType( 0,   3,   0x54, 0x54545454 ),
  NetMsgType( 0,   2,   0x55, 0x55555555 ),
  NetMsgType( 0,   1,   0x56, 0x56565656 ),
  NetMsgType( 0,   0,   0x57, 0x57575757 ),
]

single_src2 = [
  #           src  dest opaq  payload
  NetMsgType( 2,   1,   0x60, 0x60606060 ),
  NetMsgType( 2,   1,   0x61, 0x61616161 ),
  NetMsgType( 2,   3,   0x62, 0x62626262 ),
  NetMsgType( 2,   0,   0x63, 0x63636363 ),
  NetMsgType( 2,   2,   0x64, 0x64646464 ),
  NetMsgType( 2,   3,   0x65, 0x65656565 ),
]

# Payload and opaque edge values (router must pass them through intact)

edge_values = [
  #           src  dest opaq  payload
  NetMsgType( 0,   1,   0x00, 0x00000000 ),
  NetMsgType( 1,   2,   0xff, 0xffffffff ),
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
# Test Case Table
#-------------------------------------------------------------------------

test_case_table = mk_test_case_table([
  (                                  "msgs    src_delay sink_delay delay_mode ordered"),
  [ "one",                            one,                 0,  0,  'fixed',   True  ],
  [ "rotate0",                        rotate0,             0,  0,  'fixed',   False ],
  [ "rotate1",                        rotate1,             0,  0,  'fixed',   False ],
  [ "rotate2",                        rotate2,             0,  0,  'fixed',   False ],
  [ "rotate3",                        rotate3,             0,  0,  'fixed',   False ],
  [ "all_to_dest0",                   all_to_dest0,        0,  0,  'fixed',   False ],
  [ "all_to_dest1",                   all_to_dest1,        0,  0,  'fixed',   False ],
  [ "all_to_dest2",                   all_to_dest2,        0,  0,  'fixed',   False ],
  [ "all_to_dest3",                   all_to_dest3,        0,  0,  'fixed',   False ],
  [ "all_to_all",                     all_to_all,          0,  0,  'fixed',   False ],
  [ "single_src0",                    single_src0,         0,  0,  'fixed',   True  ],
  [ "single_src2",                    single_src2,         0,  0,  'fixed',   True  ],
  [ "edge_values",                    edge_values,         0,  0,  'fixed',   False ],
  [ "random",                         random_msgs,         0,  0,  'fixed',   False ],

  [ "rotate0_src_delay",              rotate0,             3,  0,  'fixed',   False ],
  [ "rotate0_sink_delay",             rotate0,             0,  3,  'fixed',   False ],
  [ "all_to_all_sink_delay",          all_to_all,          0,  5,  'fixed',   False ],
  [ "single_src0_both_delay",         single_src0,         3,  5,  'fixed',   True  ],
  [ "random_rand_delay",              random_msgs,         5,  5,  'random',  False ],
])

#-------------------------------------------------------------------------
# test w/ every router id
#-------------------------------------------------------------------------

@pytest.mark.parametrize( "router_id", [ 0, 1, 2, 3 ] )
@pytest.mark.parametrize( **test_case_table )
def test_router( test_params, router_id, cmdline_opts ):

  run_test( test_params.msgs, router_id, cmdline_opts,
            src_delay  = test_params.src_delay,
            sink_delay = test_params.sink_delay,
            delay_mode = test_params.delay_mode,
            ordered    = test_params.ordered )