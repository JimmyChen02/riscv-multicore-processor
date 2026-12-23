#=========================================================================
# extra multicore memory tests
#=========================================================================

import random

# Fix the random seed so results are reproducible
random.seed(0xdeadbeef)

from pymtl3 import *

#-------------------------------------------------------------------------
# gen_basic_test
#-------------------------------------------------------------------------

def gen_basic_test():
  return """
    csrr x1, mngr2proc < {0x00002000,0x00002004,0x00002008,0x0000200c}
    csrr x2, mngr2proc < {0x0a0b0c0d,0x1a1b1c1d,0x2a2b2c2d,0x3a3b3c3d}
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
    csrw proc2mngr, x3 > {0x0a0b0c0d,0x1a1b1c1d,0x2a2b2c2d,0x3a3b3c3d}

    .data
    .word 0x01020304
    .word 0x11121314
    .word 0x21222324
    .word 0x31323334
  """

def _vector(values):
  return "{" + ",".join(hex(value) for value in values) + "}"


def _access_test(lines, stride, core_stride, random_values=False):
  rng = random.Random(0x4750)
  asm = []
  accesses = []

  for i, line in enumerate(lines):
    addresses = [
      0x2000 + line * stride + core * core_stride
      for core in range(4)
    ]

    if random_values:
      values = [rng.getrandbits(32) for _ in range(4)]
    else:
      values = [
        0x12340000 + core * 0x1000 + i
        for core in range(4)
      ]

    asm.append(f"""
      csrr x1, mngr2proc < {_vector(addresses)}
      csrr x2, mngr2proc < {_vector(values)}
      sw   x2, 0(x1)
    """)

    accesses.append((addresses, values))

  # Reload after all stores to exercise retained/evicted data.
  for addresses, values in reversed(accesses):
    asm.append(f"""
      csrr x1, mngr2proc < {_vector(addresses)}
      lw   x3, 0(x1)
      csrw proc2mngr, x3 > {_vector(values)}
    """)

  return "\n".join(asm + [".data"] + [".word 0"] * 1024)

# Different words within the same cache line.
def gen_shared_line_test():
  return _access_test(range(8), 16, 4)

# Different banks for the four cores.
def gen_different_banks_test():
  return _access_test(range(8), 64, 16)

# Multiple dirty lines mapping to the same bank and set.
def gen_conflict_test():
  return _access_test(range(8), 512, 4)

# Reproducible random addresses and values.
def gen_random_addresses_test():
  rng = random.Random(0x4750)
  return _access_test(rng.sample(range(64), 24), 16, 4, True)

# Repeated stores must be observed in program order.
def gen_store_order_test():
  asm = [
    "csrr x1, mngr2proc < {0x2000,0x2004,0x2008,0x200c}"
  ]

  patterns = [
    [0xffffffff, 0x80000000, 0, 0x7fffffff],
    [0, 0, 0, 0],
    [1, 2, 3, 4],
  ]

  for values in patterns:
    asm.append(f"""
      csrr x2, mngr2proc < {_vector(values)}
      sw   x2, 0(x1)
      lw   x3, 0(x1)
      csrw proc2mngr, x3 > {_vector(values)}
    """)

  return "\n".join(asm + [".data"] + [".word 0"] * 4)

# Arithmetic, memory, and control flow on every core.
def gen_mixed_test():
  return """
    csrr x1, mngr2proc < {0x2000,0x2004,0x2008,0x200c}
    csrr x2, mngr2proc < {1,2,3,4}
    addi x3, x0, 2
    addi x4, x0, 4
    addi x5, x0, 0

  mcore_mixed_loop:
    mul  x6, x2, x3
    sw   x6, 0(x1)
    lw   x7, 0(x1)
    add  x5, x5, x7
    addi x2, x2, 1
    addi x4, x4, -1
    bne  x4, x0, mcore_mixed_loop

    jal  x0, mcore_mixed_done
    addi x5, x5, 1000

  mcore_mixed_done:
    csrw proc2mngr, x5 > {20,28,36,44}

    .data
    .word 0
    .word 0
    .word 0
    .word 0
  """
def _mcore_values(values):
  return "{" + ",".join(f"0x{value:08x}" for value in values) + "}"

def _gen_mcore_memory_test(operations):
  initial = [0x12340000 + i for i in range(128)]
  expected = initial[:]
  asm = []

  for operation, indices, values in operations:
    assert len(indices) == 4
    assert all(
      0 <= index < 128 and index % 4 == core
      for core, index in enumerate(indices)
    )

    addresses = [0x2000 + 4 * index for index in indices]
    asm.append("csrr x1, mngr2proc < " + _mcore_values(addresses))

    if operation == "store":
      assert len(values) == 4
      asm.append("csrr x2, mngr2proc < " + _mcore_values(values))
      asm.append("sw x2, 0(x1)")

      for index, value in zip(indices, values):
        expected[index] = value

    else:
      assert operation == "load"
      asm.append("lw x3, 0(x1)")
      result = [expected[index] for index in indices]
      asm.append("csrw proc2mngr, x3 > " + _mcore_values(result))

  for line in range(32):
    indices = [4 * line + core for core in range(4)]
    addresses = [0x2000 + 4 * index for index in indices]
    result = [expected[index] for index in indices]

    asm.append("csrr x1, mngr2proc < " + _mcore_values(addresses))
    asm.append("lw x3, 0(x1)")
    asm.append("csrw proc2mngr, x3 > " + _mcore_values(result))

  asm.append(".data")
  asm.extend(f".word 0x{value:08x}" for value in initial)

  return "\n".join(asm)


def gen_same_line_test():
  operations = []

  for repeat in range(3):
    for line in range(8):
      indices = [4 * line + core for core in range(4)]
      values = [
        0x10000000 + (repeat << 16) + (line << 8) + core
        for core in range(4)
      ]

      operations.append(("store", indices, values))
      operations.append(("load", indices, None))

  return _gen_mcore_memory_test(operations)


def gen_different_lines_test():
  operations = []

  for repeat in range(2):
    for step in range(8):
      indices = [16 * step + 5 * core for core in range(4)]
      values = [
        0x20000000 + (repeat << 16) + (step << 8) + core
        for core in range(4)
      ]

      operations.append(("store", indices, values))

    for step in reversed(range(8)):
      indices = [16 * step + 5 * core for core in range(4)]
      operations.append(("load", indices, None))

  return _gen_mcore_memory_test(operations)


def gen_strided_test():
  patterns = [0, 0xffffffff, 0x80000000, 0x7fffffff]
  operations = []

  for repeat in range(2):
    for slot in range(8):
      indices = [16 * slot + core for core in range(4)]
      values = [
        patterns[(slot + core) % 4] ^
        (0x55555555 if repeat else 0)
        for core in range(4)
      ]

      operations.append(("store", indices, values))

    for slot in reversed(range(8)):
      indices = [16 * slot + core for core in range(4)]
      operations.append(("load", indices, None))

  return _gen_mcore_memory_test(operations)


def gen_random_test():
  rng = random.Random(0x4750)
  operations = []

  for _ in range(96):
    indices = [4 * rng.randrange(32) + core for core in range(4)]

    if rng.randrange(2):
      values = [rng.getrandbits(32) for _ in range(4)]
      operations.append(("store", indices, values))
    else:
      operations.append(("load", indices, None))

  return _gen_mcore_memory_test(operations)