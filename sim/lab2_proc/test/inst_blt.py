#=========================================================================
# blt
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

    # Use x3 to track the control flow pattern
    addi  x3, x0, 0

    csrr  x1, mngr2proc < 2
    csrr  x2, mngr2proc < 1

    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop

    # This branch should be taken
    blt   x2, x1, label_a
    addi  x3, x3, 0b01

    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop

  label_a:
    addi  x3, x3, 0b10

    # Only the second bit should be set if branch was taken
    csrw proc2mngr, x3 > 0b10

  """

MASK32 = 0xffffffff
EDGE_VALUES = (0, 1, 2, 31, 32, 0x7fffffff, 0x80000000,
               0x80000001, 0xfffffffe, 0xffffffff, 0x55555555, 0xaaaaaaaa)


def signed32(value):
  value &= MASK32
  return value - (1 << 32) if value & (1 << 31) else value



def _taken(a, b):
  return signed32(a) < signed32(b)


def gen_src0_dep_taken_test():
  return [gen_br2_src0_dep_test(n, "blt", 1, 2, True)
          for n in range(5, -1, -1)]


def gen_src0_dep_nottaken_test():
  return [gen_br2_src0_dep_test(n, "blt", 2, 1, False)
          for n in range(5, -1, -1)]


def gen_src1_dep_taken_test():
  return [gen_br2_src1_dep_test(n, "blt", 1, 2, True)
          for n in range(5, -1, -1)]


def gen_src1_dep_nottaken_test():
  return [gen_br2_src1_dep_test(n, "blt", 2, 1, False)
          for n in range(5, -1, -1)]


def gen_srcs_dep_taken_test():
  return [gen_br2_srcs_dep_test(n, "blt", 1, 2, True)
          for n in range(5, -1, -1)]


def gen_srcs_dep_nottaken_test():
  return [gen_br2_srcs_dep_test(n, "blt", 2, 1, False)
          for n in range(5, -1, -1)]


def gen_src0_eq_src1_test():
  return [gen_br2_src0_eq_src1_test("blt", a, _taken(a, a))
          for a in EDGE_VALUES]


def gen_value_test():
  return [gen_br2_value_test("blt", a, b, _taken(a, b))
          for a in EDGE_VALUES for b in EDGE_VALUES]


def gen_random_test():
  rng = random.Random(0x475002)
  code = []
  for i in range(40):
    a = rng.getrandbits(32)
    b = a if i % 3 == 0 else rng.getrandbits(32)
    code.append(gen_br2_value_test("blt", a, b, _taken(a, b)))
  return code


def gen_squash_test():
  """A taken branch must squash register, memory, and manager side effects."""
  return f"""
    csrr x1, mngr2proc < 1
    csrr x2, mngr2proc < 2
    csrr x10, mngr2proc < 0x2000
    addi x3, x0, 9
    blt x1, x2, squash_store
    sw x0, 0(x10)
    addi x3, x0, 1
  squash_store:
    blt x1, x2, squash_csr
    csrw proc2mngr, x0
    csrr x4, mngr2proc
  squash_csr:
    csrw proc2mngr, x3 > 9
    lw x5, 0(x10)
    csrw proc2mngr, x5 > 0x12345678
    csrr x4, mngr2proc < 0xabcdef01
    csrw proc2mngr, x4 > 0xabcdef01
    .data
    .word 0x12345678
  """