#=========================================================================
# jal
#=========================================================================

from pymtl3 import *
from lab2_proc.test.inst_utils import *

#-------------------------------------------------------------------------
# gen_basic_test
#-------------------------------------------------------------------------

def gen_basic_test():
  return """

    # Use r3 to track the control flow pattern
    addi  x3, x0, 0     # 0x0200
                        #
    nop                 # 0x0204
    nop                 # 0x0208
    nop                 # 0x020c
    nop                 # 0x0210
    nop                 # 0x0214
    nop                 # 0x0218
    nop                 # 0x021c
    nop                 # 0x0220
                        #
    jal   x1, label_a   # 0x0224
    addi  x3, x3, 0b01  # 0x0228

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

    # Check the link address
    csrw  proc2mngr, x1 > 0x0228

    # Only the second bit should be set if jump was taken
    csrw  proc2mngr, x3 > 0b10

  """

def _gen_jumps(cases):
  code = []
  pc = 0x200
  for i, (gap, nops, rd) in enumerate(cases):
    link = pc + 4
    code.append(f"""
      jal x{rd}, jal_target_{i}
      csrw proc2mngr, x0
      {gen_nops(gap)}
    jal_target_{i}:
      {gen_nops(nops)}
      csrw proc2mngr, x{rd} > {link if rd else 0}
    """)
    pc += 4 * (3 + gap + nops)
  return code


def gen_dest_dep_test():
  return _gen_jumps([(2, n, 1) for n in range(5, -1, -1)])


def gen_zero_reg_test():
  return _gen_jumps([(0, 0, 0), (5, 0, 0)])


def gen_value_test():
  # Cross the J-immediate bit-11 boundary while staying below .data
  return _gen_jumps([(gap, 0, 31) for gap in (0, 1, 31, 512)])


def gen_multijump_test():
  # Forward -> backward -> forward; retain all links, squash wrong paths
  return """
    addi x3, x0, 0
    jal x1, jump_a
    addi x3, x3, 1
  jump_b:
    addi x3, x3, 2
    addi x5, x1, 0
    jal x1, jump_c
    addi x3, x3, 4
  jump_a:
    addi x3, x3, 8
    addi x4, x1, 0
    jal x1, jump_b
    addi x3, x3, 16
  jump_c:
    addi x3, x3, 32
    addi x6, x1, 0
    csrw proc2mngr, x3 > 42
    csrw proc2mngr, x4 > 0x208
    csrw proc2mngr, x5 > 0x228
    csrw proc2mngr, x6 > 0x218
  """

def gen_random_test():
  import random
  rng = random.Random(0x475002)
  return _gen_jumps([(rng.randrange(12), rng.randrange(6), rng.randrange(32))
                     for _ in range(40)])