#=========================================================================
# jalr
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

    # Use r3 to track the control flow pattern
    addi  x3, x0, 0           # 0x0200
                              #
    lui x1,      %hi[label_a] # 0x0204
    addi x1, x1, %lo[label_a] # 0x0208
                              #
    nop                       # 0x020c
    nop                       # 0x0210
    nop                       # 0x0214
    nop                       # 0x0218
    nop                       # 0x021c
    nop                       # 0x0220
    nop                       # 0x0224
    nop                       # 0x0228
                              #
    jalr  x31, x1, 0          # 0x022c
    addi  x3, x3, 0b01        # 0x0230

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
    csrw  proc2mngr, x31 > 0x0230

    # Only the second bit should be set if jump was taken
    csrw  proc2mngr, x3  > 0b10

  """

def _gen_jumps(cases):
  code = []
  pc = 0x200
  for gap, src_nops, dest_nops, imm, odd, rd, rs in cases:
    # csrr + source nops + jalr + poison + gap precede the target
    target = pc + 4 * (3 + src_nops + gap)
    base = (target + odd - imm) & 0xffffffff
    link = pc + 4 * (2 + src_nops)
    code.append(f"""
      csrr x{rs}, mngr2proc < {base}
      {gen_nops(src_nops)}
      jalr x{rd}, x{rs}, {imm}
      csrw proc2mngr, x0
      {gen_nops(gap)}
      {gen_nops(dest_nops)}
      csrw proc2mngr, x{rd} > {link if rd else 0}
    """)
    pc = target + 4 * (dest_nops + 1)
  return code


def gen_src_dep_test():
  return _gen_jumps([(2, n, 0, 0, 0, 31, 1) for n in range(5, -1, -1)])


def gen_dest_dep_test():
  return _gen_jumps([(2, 8, n, 0, 0, 31, 1) for n in range(5, -1, -1)])


def gen_srcs_dest_test():
  return _gen_jumps([(1, n, 0, 0, 0, 1, 1) for n in range(5, -1, -1)])


def gen_value_test():
  # Clear bit zero AFTER adding the signed immediate to the base.
  return _gen_jumps([(1, 0, 0, imm, odd, 31, 1)
                     for imm in (-2048, -1, 0, 1, 2047) for odd in (0, 1)])


def gen_zero_reg_test():
  return _gen_jumps([(1, 0, 0, 0, 0, 0, 1)])


def gen_backward_test():
  return """
    csrr x1, mngr2proc < 0x214
    jalr x5, x1, 0
    csrw proc2mngr, x5 > 0x208
    jal x0, indirect_done
    csrw proc2mngr, x0
    csrr x1, mngr2proc < 0x208
    jalr x0, x1, 0
    csrw proc2mngr, x0
  indirect_done:
    csrw proc2mngr, x0 > 0
  """

def gen_random_test():
  rng = random.Random(0x475002)
  return _gen_jumps([(rng.randrange(8), rng.randrange(6), rng.randrange(6),
                      rng.randrange(-2048, 2048), rng.randrange(2),
                      rng.choice((0, 1, 31)), 1) for _ in range(40)])