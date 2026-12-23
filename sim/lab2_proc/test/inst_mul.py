#=========================================================================
# mul
#=========================================================================

import random

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

from pymtl3 import *
from lab2_proc.test.inst_utils import *

#-------------------------------------------------------------------------
# gen_basic_test
#-------------------------------------------------------------------------

def gen_basic_test():
  return """
    csrr x1, mngr2proc < 5
    csrr x2, mngr2proc < 4
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mul x3, x1, x2
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    csrw proc2mngr, x3 > 20
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
  """

MASK32 = 0xffffffff
EDGE_VALUES = (0, 1, 2, 31, 32, 0x7fffffff, 0x80000000,
               0x80000001, 0xfffffffe, 0xffffffff, 0x55555555, 0xaaaaaaaa)


def signed32(value):
  value &= MASK32
  return value - (1 << 32) if value & (1 << 31) else value



def _result(a, b):
  return (a * b) & MASK32


def gen_dest_dep_test():
  return [gen_rr_dest_dep_test(n, "mul", 0x87654321, 3,
                                  _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_src0_dep_test():
  return [gen_rr_src0_dep_test(n, "mul", 0x87654321, 3,
                                  _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_src1_dep_test():
  return [gen_rr_src1_dep_test(n, "mul", 0x87654321, 3,
                                  _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_srcs_dep_test():
  return [gen_rr_srcs_dep_test(n, "mul", 0x87654321, 3,
                                  _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_srcs_dest_test():
  return [
    gen_rr_src0_eq_dest_test("mul", 0x87654321, 3, _result(0x87654321, 3)),
    gen_rr_src1_eq_dest_test("mul", 0x87654321, 3, _result(0x87654321, 3)),
    gen_rr_src0_eq_src1_test("mul", 0x8000001f, _result(0x8000001f, 0x8000001f)),
    gen_rr_srcs_eq_dest_test("mul", 0x8000001f, _result(0x8000001f, 0x8000001f)),
  ]


def gen_value_test():
  # Cross signed extrema, carry/borrow boundaries, and alternating bits.
  # Shift operands include 32 and -1 to check masking to five bits.
  return [gen_rr_value_test("mul", a, b, _result(a, b))
          for a in EDGE_VALUES for b in EDGE_VALUES]


def gen_random_test():
  rng = random.Random(0x475002)
  return [gen_rr_value_test("mul", a, b, _result(a, b))
          for a, b in [(rng.getrandbits(32), rng.getrandbits(32))
                       for _ in range(100)]]


def gen_zero_reg_test():
  return f"""
    csrr x1, mngr2proc < 0x87654321
    mul x3, x0, x1
    csrw proc2mngr, x3 > {_result(0, 0x87654321)}
    mul x3, x1, x0
    csrw proc2mngr, x3 > {_result(0x87654321, 0)}
    csrr x2, mngr2proc < 3
    mul x0, x1, x2
    csrw proc2mngr, x0 > 0
    mul x3, x0, x0
    csrw proc2mngr, x3 > {_result(0, 0)}
  """


def gen_pipeline_test():
  # Consecutive writes to the same register must forward the newest value.
  first = _result(0x87654321, 3)
  second = _result(first, 3)
  third = _result(second, 3)
  return f"""
    csrr x1, mngr2proc < 0x87654321
    csrr x2, mngr2proc < 3
    mul x3, x1, x2
    mul x3, x3, x2
    mul x3, x3, x2
    add x4, x3, x3
    csrw proc2mngr, x4 > {(third + third) & MASK32}
    csrw proc2mngr, x3 > {third}
  """