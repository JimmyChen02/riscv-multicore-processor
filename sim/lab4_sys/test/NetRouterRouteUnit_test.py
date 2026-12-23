#=========================================================================
# NetRouterRouteUnit_test
#=========================================================================
# Tests assume shortest-path routing with this output port mapping:
#   port 0 : terminal (eject)
#   port 1 : toward router_id + 1 
#   port 2 : toward router_id - 1 

import pytest
import random

from pymtl3 import *
from pymtl3.stdlib.test_utils import mk_test_case_table, run_sim
from pymtl3.stdlib.stream import StreamSourceFL, StreamSinkFL

from lab4_sys.NetMsg import mk_net_msg
from lab4_sys.NetRouterRouteUnit import NetRouterRouteUnit

#-------------------------------------------------------------------------
# Message Types
#-------------------------------------------------------------------------

NetMsgType = mk_net_msg( 32 )

#-------------------------------------------------------------------------
# expected_port
#-------------------------------------------------------------------------

def expected_port( msg, router_id ):
  hops = ( int(msg.dest) - router_id ) % 4
  if hops == 0: return 0  
  if hops == 3: return 2  
  return 1                 

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness( Component ):

  def construct( s, router_id=0 ):

    # Instantiate models

    s.src   = StreamSourceFL( NetMsgType )
    s.runit = NetRouterRouteUnit( p_msg_nbits=44 )
    s.sinks = [ StreamSinkFL( NetMsgType ) for _ in range(3) ]

    # Connect

    s.runit.router_id  //= router_id
    s.src.ostream      //= s.runit.istream
    s.runit.ostream[0] //= s.sinks[0].istream
    s.runit.ostream[1] //= s.sinks[1].istream
    s.runit.ostream[2] //= s.sinks[2].istream

  def done( s ):
    return s.src.done() and s.sinks[0].done() and s.sinks[1].done() and s.sinks[2].done()

  def line_trace( s ):
    return s.src.line_trace()   + " > (" + \
           s.runit.line_trace() + ") > " + \
           s.sinks[0].line_trace() + "|" + \
           s.sinks[1].line_trace() + "|" + \
           s.sinks[2].line_trace()

#-------------------------------------------------------------------------
# test_basic
#-------------------------------------------------------------------------

def test_basic( cmdline_opts ):

  th = TestHarness( router_id=0 )

  msgs = [
    #           src  dest opaq  payload
    NetMsgType( 0,   0,   0x10, 0x10101010 ),
    NetMsgType( 0,   1,   0x11, 0x11111111 ),
    NetMsgType( 0,   2,   0x12, 0x12121212 ),
    NetMsgType( 0,   3,   0x13, 0x13131313 ),
  ]

  th.set_param("top.src.construct", msgs=msgs )
  for p in range(3):
    th.set_param(f"top.sinks[{p}].construct",
      msgs=[ m for m in msgs if expected_port( m, 0 ) == p ] )

  th.elaborate()

  run_sim( th, cmdline_opts, duts=['runit'] )

#-------------------------------------------------------------------------
# Directed test messages
#-------------------------------------------------------------------------

one = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
]

four = [
  #           src  dest opaq  payload
  NetMsgType( 0,   0,   0x10, 0x10101010 ),
  NetMsgType( 0,   1,   0x11, 0x11111111 ),
  NetMsgType( 0,   2,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x13, 0x13131313 ),
]

four_diff_src = [
  #           src  dest opaq  payload
  NetMsgType( 3,   0,   0x10, 0x10101010 ),
  NetMsgType( 2,   1,   0x11, 0x11111111 ),
  NetMsgType( 1,   2,   0x12, 0x12121212 ),
  NetMsgType( 0,   3,   0x13, 0x13131313 ),
]

# Every destination, twice, in reverse order (exercises port switching)

all_dest_rev = [
  #           src  dest opaq  payload
  NetMsgType( 1,   3,   0x20, 0x20202020 ),
  NetMsgType( 1,   2,   0x21, 0x21212121 ),
  NetMsgType( 1,   1,   0x22, 0x22222222 ),
  NetMsgType( 1,   0,   0x23, 0x23232323 ),
  NetMsgType( 2,   3,   0x24, 0x24242424 ),
  NetMsgType( 2,   2,   0x25, 0x25252525 ),
  NetMsgType( 2,   1,   0x26, 0x26262626 ),
  NetMsgType( 2,   0,   0x27, 0x27272727 ),
]

# Back-to-back messages to the same destination (same port every cycle)

same_dest = [
  #           src  dest opaq  payload
  NetMsgType( 0,   1,   0x30, 0x30303030 ),
  NetMsgType( 1,   1,   0x31, 0x31313131 ),
  NetMsgType( 2,   1,   0x32, 0x32323232 ),
  NetMsgType( 3,   1,   0x33, 0x33333333 ),
  NetMsgType( 0,   1,   0x34, 0x34343434 ),
]

# Payload and opaque edge values (route unit must pass them through)

edge_values = [
  #           src  dest opaq  payload
  NetMsgType( 0,   2,   0x00, 0x00000000 ),
  NetMsgType( 3,   2,   0xff, 0xffffffff ),
  NetMsgType( 1,   3,   0x80, 0x80000000 ),
  NetMsgType( 2,   0,   0x7f, 0x7fffffff ),
]

#-------------------------------------------------------------------------
# Random test messages
#-------------------------------------------------------------------------

random.seed( 0xdeadbeef )

random_msgs = [
  NetMsgType( random.randint(0,3), random.randint(0,3),
              random.randint(0,0xff), random.randint(0,0xffffffff) )
  for _ in range(50)
]

#-------------------------------------------------------------------------
# Test Case Table
#-------------------------------------------------------------------------

test_case_table = mk_test_case_table([
  (                              "msgs          src_delay sink_delay delay_mode"),
  [ "one",                        one,                 0,  0,  'fixed'  ],
  [ "four",                       four,                0,  0,  'fixed'  ],
  [ "four_diff_src",              four_diff_src,       0,  0,  'fixed'  ],
  [ "all_dest_rev",               all_dest_rev,        0,  0,  'fixed'  ],
  [ "same_dest",                  same_dest,           0,  0,  'fixed'  ],
  [ "edge_values",                edge_values,         0,  0,  'fixed'  ],
  [ "random",                     random_msgs,         0,  0,  'fixed'  ],

  [ "four_src_delay",             four,                3,  0,  'fixed'  ],
  [ "four_sink_delay",            four,                0,  3,  'fixed'  ],
  [ "all_dest_rev_delay",         all_dest_rev,        3,  5,  'fixed'  ],
  [ "same_dest_sink_delay",       same_dest,           0,  5,  'fixed'  ],
  [ "random_rand_delay",          random_msgs,         5,  5,  'random' ],
])

#-------------------------------------------------------------------------
# test w/ every router id
#-------------------------------------------------------------------------

@pytest.mark.parametrize( "router_id", [ 0, 1, 2, 3 ] )
@pytest.mark.parametrize( **test_case_table )
def test_router_id( test_params, router_id, cmdline_opts ):

  th = TestHarness( router_id=router_id )

  th.set_param("top.src.construct",
    msgs                = test_params.msgs,
    interval_delay_mode = test_params.delay_mode,
    initial_delay       = test_params.src_delay,
    interval_delay      = test_params.src_delay )

  for p in range(3):
    th.set_param(f"top.sinks[{p}].construct",
      msgs                = [ m for m in test_params.msgs if expected_port( m, router_id ) == p ],
      interval_delay_mode = test_params.delay_mode,
      initial_delay       = test_params.sink_delay,
      interval_delay      = test_params.sink_delay )

  th.elaborate()

  run_sim( th, cmdline_opts, duts=['runit'] )