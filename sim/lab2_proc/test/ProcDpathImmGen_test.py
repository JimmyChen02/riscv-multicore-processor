#=========================================================================
# ProcDpathImmGen unit tests
#=========================================================================

from pymtl3 import *
from pymtl3.stdlib.test_utils import run_test_vector_sim

from lab2_proc.ProcDpathImmGen import ProcDpathImmGen

#-------------------------------------------------------------------------
# test I-type
#-------------------------------------------------------------------------

def test_immgen_i( cmdline_opts ):
  dut = ProcDpathImmGen()

  run_test_vector_sim( dut, [
    ('imm_type inst                                imm*'),
    [ 0,       0b11111111111100000000000000000000, 0b11111111111111111111111111111111],
    [ 0,       0b00000000000011111111111111111111, 0b00000000000000000000000000000000],
    [ 0,       0b01111111111100000000000000000000, 0b00000000000000000000011111111111],
    [ 0,       0b11111111111000000000000000000000, 0b11111111111111111111111111111110],
  ], cmdline_opts )

#-------------------------------------------------------------------------
# test B-type
#-------------------------------------------------------------------------

def test_immgen_b( cmdline_opts ):
  dut = ProcDpathImmGen()

  run_test_vector_sim( dut, [
    ('imm_type inst                                imm*'),
    [ 2,       0b11111110000000000000111110000000, 0b11111111111111111111111111111110],
    [ 2,       0b00000001111111111111000001111111, 0b00000000000000000000000000000000],
    [ 2,       0b11000000000000000000111100000000, 0b11111111111111111111010000011110],
  ], cmdline_opts )


#-------------------------------------------------------------------------
# additional tests
#-------------------------------------------------------------------------
IMM_TYPE = {
  "I": 0,
  "S": 1,
  "B": 2,
  "U": 3,
  "J": 4,
}


def _imm_type(kind):
  code = IMM_TYPE[kind]
  assert code is not None, "Set the confirmed immediate type code for " + kind
  return code


def test_immgen_i_bits( cmdline_opts ):
  kind = _imm_type("I")
  run_test_vector_sim( ProcDpathImmGen(), [
    "imm_type inst imm*",
    [kind, 0x00000000, 0x00000000],
    [kind, 0x000fffff, 0x00000000],
    [kind, 0xfff00000, 0xffffffff],
    [kind, 0xffffffff, 0xffffffff],
    [kind, 0x80000000, 0xfffff800],
    [kind, 0x800fffff, 0xfffff800],
    [kind, 0x7ff00000, 0x000007ff],
    [kind, 0x7fffffff, 0x000007ff],
    [kind, 0x00100000, 0x00000001],
    [kind, 0x001fffff, 0x00000001],
    [kind, 0x00200000, 0x00000002],
    [kind, 0x002fffff, 0x00000002],
    [kind, 0x00400000, 0x00000004],
    [kind, 0x004fffff, 0x00000004],
    [kind, 0x00800000, 0x00000008],
    [kind, 0x008fffff, 0x00000008],
    [kind, 0x01000000, 0x00000010],
    [kind, 0x010fffff, 0x00000010],
    [kind, 0x02000000, 0x00000020],
    [kind, 0x020fffff, 0x00000020],
    [kind, 0x04000000, 0x00000040],
    [kind, 0x040fffff, 0x00000040],
    [kind, 0x08000000, 0x00000080],
    [kind, 0x080fffff, 0x00000080],
    [kind, 0x10000000, 0x00000100],
    [kind, 0x100fffff, 0x00000100],
    [kind, 0x20000000, 0x00000200],
    [kind, 0x200fffff, 0x00000200],
    [kind, 0x40000000, 0x00000400],
    [kind, 0x400fffff, 0x00000400],
  ], cmdline_opts )


def test_immgen_s( cmdline_opts ):
  kind = _imm_type("S")
  run_test_vector_sim( ProcDpathImmGen(), [
    "imm_type inst imm*",
    [kind, 0x00000000, 0x00000000],
    [kind, 0x01fff07f, 0x00000000],
    [kind, 0xfe000f80, 0xffffffff],
    [kind, 0xffffffff, 0xffffffff],
    [kind, 0x80000000, 0xfffff800],
    [kind, 0x81fff07f, 0xfffff800],
    [kind, 0x7e000f80, 0x000007ff],
    [kind, 0x7fffffff, 0x000007ff],
    [kind, 0x00000080, 0x00000001],
    [kind, 0x01fff0ff, 0x00000001],
    [kind, 0x00000100, 0x00000002],
    [kind, 0x01fff17f, 0x00000002],
    [kind, 0x00000200, 0x00000004],
    [kind, 0x01fff27f, 0x00000004],
    [kind, 0x00000400, 0x00000008],
    [kind, 0x01fff47f, 0x00000008],
    [kind, 0x00000800, 0x00000010],
    [kind, 0x01fff87f, 0x00000010],
    [kind, 0x02000000, 0x00000020],
    [kind, 0x03fff07f, 0x00000020],
    [kind, 0x04000000, 0x00000040],
    [kind, 0x05fff07f, 0x00000040],
    [kind, 0x08000000, 0x00000080],
    [kind, 0x09fff07f, 0x00000080],
    [kind, 0x10000000, 0x00000100],
    [kind, 0x11fff07f, 0x00000100],
    [kind, 0x20000000, 0x00000200],
    [kind, 0x21fff07f, 0x00000200],
    [kind, 0x40000000, 0x00000400],
    [kind, 0x41fff07f, 0x00000400],
  ], cmdline_opts )


def test_immgen_b_bits( cmdline_opts ):
  kind = _imm_type("B")
  run_test_vector_sim( ProcDpathImmGen(), [
    "imm_type inst imm*",
    [kind, 0x00000000, 0x00000000],
    [kind, 0x01fff07f, 0x00000000],
    [kind, 0xfe000f80, 0xfffffffe],
    [kind, 0xffffffff, 0xfffffffe],
    [kind, 0x80000000, 0xfffff000],
    [kind, 0x81fff07f, 0xfffff000],
    [kind, 0x7e000f80, 0x00000ffe],
    [kind, 0x7fffffff, 0x00000ffe],
    [kind, 0x00000100, 0x00000002],
    [kind, 0x01fff17f, 0x00000002],
    [kind, 0x00000200, 0x00000004],
    [kind, 0x01fff27f, 0x00000004],
    [kind, 0x00000400, 0x00000008],
    [kind, 0x01fff47f, 0x00000008],
    [kind, 0x00000800, 0x00000010],
    [kind, 0x01fff87f, 0x00000010],
    [kind, 0x02000000, 0x00000020],
    [kind, 0x03fff07f, 0x00000020],
    [kind, 0x04000000, 0x00000040],
    [kind, 0x05fff07f, 0x00000040],
    [kind, 0x08000000, 0x00000080],
    [kind, 0x09fff07f, 0x00000080],
    [kind, 0x10000000, 0x00000100],
    [kind, 0x11fff07f, 0x00000100],
    [kind, 0x20000000, 0x00000200],
    [kind, 0x21fff07f, 0x00000200],
    [kind, 0x40000000, 0x00000400],
    [kind, 0x41fff07f, 0x00000400],
    [kind, 0x00000080, 0x00000800],
    [kind, 0x01fff0ff, 0x00000800],
  ], cmdline_opts )


def test_immgen_u( cmdline_opts ):
  kind = _imm_type("U")
  run_test_vector_sim( ProcDpathImmGen(), [
    "imm_type inst imm*",
    [kind, 0x00000000, 0x00000000],
    [kind, 0x00000fff, 0x00000000],
    [kind, 0xfffff000, 0xfffff000],
    [kind, 0xffffffff, 0xfffff000],
    [kind, 0x80000000, 0x80000000],
    [kind, 0x80000fff, 0x80000000],
    [kind, 0x7ffff000, 0x7ffff000],
    [kind, 0x7fffffff, 0x7ffff000],
    [kind, 0x00001000, 0x00001000],
    [kind, 0x00001fff, 0x00001000],
    [kind, 0x00002000, 0x00002000],
    [kind, 0x00002fff, 0x00002000],
    [kind, 0x00004000, 0x00004000],
    [kind, 0x00004fff, 0x00004000],
    [kind, 0x00008000, 0x00008000],
    [kind, 0x00008fff, 0x00008000],
    [kind, 0x00010000, 0x00010000],
    [kind, 0x00010fff, 0x00010000],
    [kind, 0x00020000, 0x00020000],
    [kind, 0x00020fff, 0x00020000],
    [kind, 0x00040000, 0x00040000],
    [kind, 0x00040fff, 0x00040000],
    [kind, 0x00080000, 0x00080000],
    [kind, 0x00080fff, 0x00080000],
    [kind, 0x00100000, 0x00100000],
    [kind, 0x00100fff, 0x00100000],
    [kind, 0x00200000, 0x00200000],
    [kind, 0x00200fff, 0x00200000],
    [kind, 0x00400000, 0x00400000],
    [kind, 0x00400fff, 0x00400000],
    [kind, 0x00800000, 0x00800000],
    [kind, 0x00800fff, 0x00800000],
    [kind, 0x01000000, 0x01000000],
    [kind, 0x01000fff, 0x01000000],
    [kind, 0x02000000, 0x02000000],
    [kind, 0x02000fff, 0x02000000],
    [kind, 0x04000000, 0x04000000],
    [kind, 0x04000fff, 0x04000000],
    [kind, 0x08000000, 0x08000000],
    [kind, 0x08000fff, 0x08000000],
    [kind, 0x10000000, 0x10000000],
    [kind, 0x10000fff, 0x10000000],
    [kind, 0x20000000, 0x20000000],
    [kind, 0x20000fff, 0x20000000],
    [kind, 0x40000000, 0x40000000],
    [kind, 0x40000fff, 0x40000000],
  ], cmdline_opts )


def test_immgen_j( cmdline_opts ):
  kind = _imm_type("J")
  run_test_vector_sim( ProcDpathImmGen(), [
    "imm_type inst imm*",
    [kind, 0x00000000, 0x00000000],
    [kind, 0x00000fff, 0x00000000],
    [kind, 0xfffff000, 0xfffffffe],
    [kind, 0xffffffff, 0xfffffffe],
    [kind, 0x80000000, 0xfff00000],
    [kind, 0x80000fff, 0xfff00000],
    [kind, 0x7ffff000, 0x000ffffe],
    [kind, 0x7fffffff, 0x000ffffe],
    [kind, 0x00200000, 0x00000002],
    [kind, 0x00200fff, 0x00000002],
    [kind, 0x00400000, 0x00000004],
    [kind, 0x00400fff, 0x00000004],
    [kind, 0x00800000, 0x00000008],
    [kind, 0x00800fff, 0x00000008],
    [kind, 0x01000000, 0x00000010],
    [kind, 0x01000fff, 0x00000010],
    [kind, 0x02000000, 0x00000020],
    [kind, 0x02000fff, 0x00000020],
    [kind, 0x04000000, 0x00000040],
    [kind, 0x04000fff, 0x00000040],
    [kind, 0x08000000, 0x00000080],
    [kind, 0x08000fff, 0x00000080],
    [kind, 0x10000000, 0x00000100],
    [kind, 0x10000fff, 0x00000100],
    [kind, 0x20000000, 0x00000200],
    [kind, 0x20000fff, 0x00000200],
    [kind, 0x40000000, 0x00000400],
    [kind, 0x40000fff, 0x00000400],
    [kind, 0x00100000, 0x00000800],
    [kind, 0x00100fff, 0x00000800],
    [kind, 0x00001000, 0x00001000],
    [kind, 0x00001fff, 0x00001000],
    [kind, 0x00002000, 0x00002000],
    [kind, 0x00002fff, 0x00002000],
    [kind, 0x00004000, 0x00004000],
    [kind, 0x00004fff, 0x00004000],
    [kind, 0x00008000, 0x00008000],
    [kind, 0x00008fff, 0x00008000],
    [kind, 0x00010000, 0x00010000],
    [kind, 0x00010fff, 0x00010000],
    [kind, 0x00020000, 0x00020000],
    [kind, 0x00020fff, 0x00020000],
    [kind, 0x00040000, 0x00040000],
    [kind, 0x00040fff, 0x00040000],
    [kind, 0x00080000, 0x00080000],
    [kind, 0x00080fff, 0x00080000],
  ], cmdline_opts )