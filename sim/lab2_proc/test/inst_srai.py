#=========================================================================
# srai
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
    csrr x1, mngr2proc < 0x00008000
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    srai x3, x1, 0x03
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    csrw proc2mngr, x3 > 0x00001000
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



def _result(a, imm):
  return (signed32(a) >> imm) & MASK32


def gen_dest_dep_test():
  return [gen_rimm_dest_dep_test(n, "srai", 0x87654321, 3,
                                    _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_src_dep_test():
  return [gen_rimm_src_dep_test(n, "srai", 0x87654321, 3,
                                    _result(0x87654321, 3))
          for n in range(5, -1, -1)]


def gen_srcs_dest_test():
  return [gen_rimm_src_eq_dest_test("srai", a, 1, _result(a, 1))
          for a in EDGE_VALUES]


def gen_value_test():
  return [gen_rimm_value_test("srai", a, imm, _result(a, imm))
          for a in EDGE_VALUES for imm in (0, 1, 15, 16, 30, 31)]


def gen_random_test():
  rng = random.Random(0x475002)
  code = []
  for _ in range(100):
    a = rng.getrandbits(32)
    imm = rng.randrange(32) if "srai" in ("srai", "slli") else rng.randrange(-2048, 2048)
    code.append(gen_rimm_value_test("srai", a, imm, _result(a, imm)))
  return code


def gen_zero_reg_test():
  return f"""
    srai x1, x0, 1
    csrw proc2mngr, x1 > {_result(0, 1)}
    csrr x1, mngr2proc < 0x87654321
    srai x0, x1, 1
    csrw proc2mngr, x0 > 0
  """

def gen_pipeline_test():
  result = 0x87654321
  for _ in range(3):
    result = _result(result, 1)
  return f"""
    csrr x3, mngr2proc < 0x87654321
    srai x3, x3, 1
    srai x3, x3, 1
    srai x3, x3, 1
    csrw proc2mngr, x3 > {result}
  """