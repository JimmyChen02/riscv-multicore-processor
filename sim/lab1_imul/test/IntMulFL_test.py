#=========================================================================
# IntMulFL_test
#=========================================================================

import pytest

from random import randint

from pymtl3 import *
from pymtl3.stdlib.test_utils import mk_test_case_table, run_sim
from pymtl3.stdlib.stream import StreamSourceFL, StreamSinkFL

from lab1_imul.IntMulFL import IntMulFL

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

class TestHarness( Component ):

  def construct( s, imul ):

    # Instantiate models

    s.src  = StreamSourceFL( Bits64 )
    s.sink = StreamSinkFL( Bits32 )
    s.imul = imul

    # Connect

    s.src.ostream  //= s.imul.istream
    s.imul.ostream //= s.sink.istream

  def done( s ):
    return s.src.done() and s.sink.done()

  def line_trace( s ):
    return s.src.line_trace() + " > " + s.imul.line_trace() + " > " + s.sink.line_trace()

#-------------------------------------------------------------------------
# mk_imsg/mk_omsg
#-------------------------------------------------------------------------

# Make input message, truncate ints to ensure they fit in 32 bits.

def mk_imsg( a, b ):
  return concat( Bits32( a, trunc_int=True ), Bits32( b, trunc_int=True ) )

# Make output message, truncate ints to ensure they fit in 32 bits.

def mk_omsg( a ):
  return Bits32( a, trunc_int=True )

#----------------------------------------------------------------------
# Test Case: small positive * positive
#----------------------------------------------------------------------

small_pos_pos_msgs = [
  mk_imsg(  2,  3 ), mk_omsg(   6 ),
  mk_imsg(  4,  5 ), mk_omsg(  20 ),
  mk_imsg(  3,  4 ), mk_omsg(  12 ),
  mk_imsg( 10, 13 ), mk_omsg( 130 ),
  mk_imsg(  8,  7 ), mk_omsg(  56 ),
]

#----------------------------------------------------------------------
# Test Case: zero, one, negative one
#----------------------------------------------------------------------

zero_one_negone_msgs = [
  mk_imsg(  0,  5 ), mk_omsg(   0 ),
  mk_imsg(  5,  0 ), mk_omsg(   0 ),
  mk_imsg(  1,  7 ), mk_omsg(   7 ),
  mk_imsg(  7,  1 ), mk_omsg(   7 ),
  mk_imsg( -1,  7 ), mk_omsg(  -7 ),
  mk_imsg(  7, -1 ), mk_omsg(  -7 ),
  mk_imsg( -1, -1 ), mk_omsg(   1 ),
]

#----------------------------------------------------------------------
# Test Case: small negative * positive
#----------------------------------------------------------------------

small_neg_pos_msgs = [
  mk_imsg( -2,  3 ), mk_omsg(  -6 ),
  mk_imsg( -4,  5 ), mk_omsg( -20 ),
  mk_imsg( -3,  4 ), mk_omsg( -12 ),
  mk_imsg( -8,  7 ), mk_omsg( -56 ),
]

#----------------------------------------------------------------------
# Test Case: small positive * negative
#----------------------------------------------------------------------

small_pos_neg_msgs = [
  mk_imsg(  2, -3 ), mk_omsg(  -6 ),
  mk_imsg(  4, -5 ), mk_omsg( -20 ),
  mk_imsg(  3, -4 ), mk_omsg( -12 ),
  mk_imsg(  8, -7 ), mk_omsg( -56 ),
]

#----------------------------------------------------------------------
# Test Case: small negative * negative
#----------------------------------------------------------------------

small_neg_neg_msgs = [
  mk_imsg( -2, -3 ), mk_omsg(  6 ),
  mk_imsg( -4, -5 ), mk_omsg( 20 ),
  mk_imsg( -3, -4 ), mk_omsg( 12 ),
  mk_imsg( -8, -7 ), mk_omsg( 56 ),
]

#----------------------------------------------------------------------
# Test Case: large positive * positive
#----------------------------------------------------------------------

large_pos_pos_msgs = [
  mk_imsg( 100000, 20000 ), mk_omsg( 2000000000 ),
  mk_imsg( 12345,  54321 ), mk_omsg( 670592745 ),
]

#----------------------------------------------------------------------
# Test Case: large positive * negative
#----------------------------------------------------------------------

large_pos_neg_msgs = [
  mk_imsg( 100000, -20000 ), mk_omsg( -2000000000 ),
  mk_imsg( 12345,  -54321 ), mk_omsg( -670592745 ),
]

#----------------------------------------------------------------------
# Test Case: large negative * positive
#----------------------------------------------------------------------

large_neg_pos_msgs = [
  mk_imsg( -100000, 20000 ), mk_omsg( -2000000000 ),
  mk_imsg( -12345,  54321 ), mk_omsg( -670592745 ),
]

#----------------------------------------------------------------------
# Test Case: large negative * negative
#----------------------------------------------------------------------

large_neg_neg_msgs = [
  mk_imsg( -100000, -20000 ), mk_omsg( 2000000000 ),
  mk_imsg( -12345,  -54321 ), mk_omsg( 670592745 ),
]

#----------------------------------------------------------------------
# Test Case: low order bits masked off
#----------------------------------------------------------------------

low_bits_masked_msgs = [
  mk_imsg( 0x00000100, 3 ), mk_omsg( 0x00000300 ),
  mk_imsg( 0x00001000, 5 ), mk_omsg( 0x00005000 ),
  mk_imsg( 0x00010000, 2 ), mk_omsg( 0x00020000 ),
]

#----------------------------------------------------------------------
# Test Case: middle bits masked off
#----------------------------------------------------------------------

middle_bits_masked_msgs = [
  mk_imsg( 0xF000000F, 2 ), mk_omsg( 0xE000001E ),
  mk_imsg( 0x00F0000F, 3 ), mk_omsg( 0x02D0002D ),
]

#----------------------------------------------------------------------
# Test Case: sparse values
#----------------------------------------------------------------------

sparse_msgs = [
  mk_imsg( 0x00000001, 0x00000001 ), mk_omsg( 0x00000001 ),
  mk_imsg( 0x00010000, 0x00000010 ), mk_omsg( 0x00100000 ),
  mk_imsg( 0x00010001, 0x00010001 ), mk_omsg( 0x00020001 ),
]

#----------------------------------------------------------------------
# Test Case: dense values
#----------------------------------------------------------------------

dense_msgs = [
  mk_imsg( 0xFFFFFFFF, 0xFFFFFFFF ), mk_omsg( 0x00000001 ),
  mk_imsg( 0xFFFFFFFE, 0x00000002 ), mk_omsg( 0xFFFFFFFC ),
  mk_imsg( 0xFFFFFFFF, 0x00000002 ), mk_omsg( 0xFFFFFFFE ),
]

#Test cases for corner cases for ALT design
alt_corner_msgs = [
  mk_imsg( 123, 1 ), mk_omsg( 123 ),
  mk_imsg( 123, 2 ), mk_omsg( 246 ),
  mk_imsg( 123, 4 ), mk_omsg( 492 ),
  mk_imsg( 123, 8 ), mk_omsg( 984 ),
  mk_imsg( 3, 0x00010000 ), mk_omsg( 0x00030000 ),
  mk_imsg( 7, 0x00010001 ), mk_omsg( 0x00070007 ),
  mk_imsg( 9, 0x00000003 ), mk_omsg( 27 ),
]

#Random Input test
import random

random.seed(0)

random_msgs = []

for _ in range(10):
  a = random.randint(-100000, 100000)
  b = random.randint(-100000, 100000)
  random_msgs.append( mk_imsg( a, b ) )
  random_msgs.append( mk_omsg( (a * b) & 0xffffffff ) )



#-------------------------------------------------------------------------
# Test Case Table
#-------------------------------------------------------------------------

test_case_table = mk_test_case_table([
  (                           "msgs                   src_delay sink_delay"),
  [ "small_pos_pos",         small_pos_pos_msgs,          0,        0      ],
  [ "zero_one_negone",       zero_one_negone_msgs,        0,        0      ],
  [ "small_neg_pos",         small_neg_pos_msgs,          0,        0      ],
  [ "small_pos_neg",         small_pos_neg_msgs,          0,        0      ],
  [ "small_neg_neg",         small_neg_neg_msgs,          0,        0      ],
  [ "large_pos_pos",         large_pos_pos_msgs,          0,        0      ],
  [ "large_pos_neg",         large_pos_neg_msgs,          0,        0      ],
  [ "large_neg_pos",         large_neg_pos_msgs,          0,        0      ],
  [ "large_neg_neg",         large_neg_neg_msgs,          0,        0      ],
  [ "low_bits_masked",       low_bits_masked_msgs,        0,        0      ],
  [ "middle_bits_masked",    middle_bits_masked_msgs,     0,        0      ],
  [ "sparse",                sparse_msgs,                 0,        0      ],
  [ "dense",                 dense_msgs,                  0,        0      ],
  [ "small_pos_pos_src_delay",      small_pos_pos_msgs,   3,        0      ],
  [ "small_pos_pos_sink_delay",     small_pos_pos_msgs,   0,        3      ],
  [ "small_pos_pos_both_delay",     small_pos_pos_msgs,   3,        3      ],
  [ "small_neg_pos_both_delay",     small_neg_pos_msgs,   2,        4      ],
  [ "large_pos_neg_src_delay",      large_pos_neg_msgs,   5,        0      ],
  [ "sparse_sink_delay",            sparse_msgs,          0,        5      ],
  [ "dense_both_delay",             dense_msgs,           4,        2      ],
  [ "alt_corner_cases",             alt_corner_msgs,      0,        0      ],
  [ "random",                       random_msgs,          0,        0      ]

])

#-------------------------------------------------------------------------
# TestHarness
#-------------------------------------------------------------------------

@pytest.mark.parametrize( **test_case_table )
def test( test_params, cmdline_opts ):

  th = TestHarness( IntMulFL() )

  th.set_param("top.src.construct",
    msgs=test_params.msgs[::2],
    initial_delay=test_params.src_delay+3,
    interval_delay=test_params.src_delay )

  th.set_param("top.sink.construct",
    msgs=test_params.msgs[1::2],
    initial_delay=test_params.sink_delay+3,
    interval_delay=test_params.sink_delay )

  run_sim( th, cmdline_opts, duts=['imul'] )

