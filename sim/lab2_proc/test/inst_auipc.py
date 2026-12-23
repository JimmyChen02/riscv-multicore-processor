#=========================================================================
# auipc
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
    auipc x1, 0x00010                       # PC=0x200
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    csrw  proc2mngr, x1 > 0x00010200
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
  """

def _gen_cases(cases):
  # The first text instruction is at 0x200; each instruction is four bytes
  pc = 0x200
  code = []
  for imm, nops, rd in cases:
    result = ((imm << 12) + (pc if "auipc" == "auipc" else 0)) & 0xffffffff
    code.append(f"auipc x{rd}, {imm}")
    code.append(gen_nops(nops))
    code.append(f"csrw proc2mngr, x{rd} > {result if rd else 0}")
    pc += 4 * (2 + nops)
  return code


def gen_dest_dep_test():
  return _gen_cases([(0xabcde, n, 3) for n in range(5, -1, -1)])


def gen_value_test():
  return _gen_cases([(imm, 0, 31) for imm in
                    (0, 1, 0x7ffff, 0x80000, 0xfffff, 0x55555, 0xaaaaa)])


def gen_zero_reg_test():
  return _gen_cases([(0xfffff, 0, 0), (0x80000, 0, 0), (1, 0, 1)])


def gen_random_test():
  rng = random.Random(0x475002)
  return _gen_cases([(rng.randrange(1 << 20), rng.randrange(6),
                     rng.randrange(1, 32)) for _ in range(100)])