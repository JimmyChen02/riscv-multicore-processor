#=========================================================================
# sw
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
    csrr x1, mngr2proc < 0x00002000
    csrr x2, mngr2proc < 0xdeadbeef
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    sw   x2, 0(x1)
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    lw   x3, 0(x1)
    csrw proc2mngr, x3 > 0xdeadbeef

    .data
    .word 0x01020304
  """

def _store_case(value, offset=0, base_nops=0, data_nops=0, data_first=False):
  # Always address the middle of three sentinel words. Checking both
  # neighbors catches bad address generation and over-wide writes.
  base = 0x2004 - offset
  src_base = f"csrr x1, mngr2proc < {base}\n{gen_nops(base_nops)}"
  src_data = f"csrr x2, mngr2proc < {value}\n{gen_nops(data_nops)}"
  sources = src_data + src_base if data_first else src_base + src_data
  return f"""
    {sources}
    sw x2, {offset}(x1)
    lw x3, {offset}(x1)
    csrw proc2mngr, x3 > {value}
    csrr x4, mngr2proc < 0x2000
    lw x5, 0(x4)
    csrw proc2mngr, x5 > 0x11223344
    lw x5, 8(x4)
    csrw proc2mngr, x5 > 0x55667788
  """


def _with_data(code):
  return code + [gen_word_data([0x11223344, 0, 0x55667788])]


def gen_base_dep_test():
  return _with_data([_store_case(0x87654321, base_nops=n,
                                 data_nops=8, data_first=True)
                     for n in range(5, -1, -1)])


def gen_src_dep_test():
  return _with_data([_store_case(0x12345678, base_nops=8, data_nops=n)
                     for n in range(5, -1, -1)])


def gen_srcs_dep_test():
  return _with_data([_store_case(0xabcdef01, data_nops=n)
                     for n in range(5, -1, -1)])


def gen_addr_test():
  # Effective addresses are aligned even when the base/offset are not.
  return _with_data([_store_case(0xdeadbeef, offset=offset)
                     for offset in (-2048, -2047, -4, -1, 0, 1, 4, 2047)])


def gen_value_test():
  return _with_data([_store_case(value) for value in
                     (0, 1, 0xffffffff, 0x80000000, 0x7fffffff,
                      0xaaaaaaaa, 0x55555555)])


def gen_srcs_dest_test():
  return _with_data(["""
    csrr x1, mngr2proc < 0x2004
    sw x1, 0(x1)
    lw x3, 0(x1)
    csrw proc2mngr, x3 > 0x2004
    sw x0, 0(x1)
    lw x3, 0(x1)
    csrw proc2mngr, x3 > 0
  """])


def gen_random_test():
  rng = random.Random(0x475002)
  values = [0] * 32
  code = ["csrr x1, mngr2proc < 0x2000"]
  # Repeated addresses and consecutive stores test ordering and stale data.
  for _ in range(100):
    index = rng.randrange(len(values))
    values[index] = rng.getrandbits(32)
    code.append(f"""
      csrr x2, mngr2proc < {values[index]}
      sw x2, {4 * index}(x1)
    """)
  for index, value in enumerate(values):
    code.append(f"lw x3, {4 * index}(x1)\ncsrw proc2mngr, x3 > {value}")
  return code + [gen_word_data([0] * len(values))]