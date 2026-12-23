#=========================================================================
# ProcDpathAlu unit tests
#=========================================================================

from pymtl3 import *
from pymtl3.stdlib.test_utils import run_test_vector_sim

from lab2_proc.ProcDpathAlu import ProcDpathAlu

#-------------------------------------------------------------------------
# add
#-------------------------------------------------------------------------

def test_alu_add( cmdline_opts ):
  dut = ProcDpathAlu()

  run_test_vector_sim( dut, [
    ('in0           in1           fn  out*          ops_eq*   ops_lt*  ops_ltu*'),
    [ 0x00000000,   0x00000000,   0,  0x00000000,   '?',      '?',       '?'      ],
    [ 0x0ffaa660,   0x00012304,   0,  0x0ffbc964,   '?',      '?',       '?'      ],
    # pos-neg
    [ 0x00132050,   0xd6620040,   0,  0xd6752090,   '?',      '?',       '?'      ],
    [ 0xfff0a440,   0x00004450,   0,  0xfff0e890,   '?',      '?',       '?'      ],
    # neg-neg
    [ 0xfeeeeaa3,   0xf4650000,   0,  0xf353eaa3,   '?',      '?',       '?'      ],
  ], cmdline_opts )

ALU_FN = {
  "sub": 1,
  "and": 2,
  "or": 3,
  "xor": 4,
  "slt": 5,
  "sll": 6,
  "srl": 7,
  "sra": 8,
  "compare": 14,
}

def _alu_fn(operation):
  code = ALU_FN[operation]
  assert code is not None, "Set the confirmed ALU function code for " + operation
  return code


def test_alu_sub( cmdline_opts ):
  fn = _alu_fn("sub")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000000],
    [0x00000000, 0x00000001, fn, 0xffffffff],
    [0xffffffff, 0x00000001, fn, 0xfffffffe],
    [0x80000000, 0x00000001, fn, 0x7fffffff],
    [0x7fffffff, 0xffffffff, fn, 0x80000000],
    [0x55555555, 0xaaaaaaaa, fn, 0xaaaaaaab],
    [0x80000001, 0x0000001f, fn, 0x7fffffe2],
    [0x80000001, 0x00000020, fn, 0x7fffffe1],
    [0x80000001, 0xffffffff, fn, 0x80000002],
  ], cmdline_opts )


def test_alu_and( cmdline_opts ):
  fn = _alu_fn("and")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000001],
    [0x00000000, 0x00000001, fn, 0x00000000],
    [0xffffffff, 0x00000001, fn, 0x00000001],
    [0x80000000, 0x00000001, fn, 0x00000000],
    [0x7fffffff, 0xffffffff, fn, 0x7fffffff],
    [0x55555555, 0xaaaaaaaa, fn, 0x00000000],
    [0x80000001, 0x0000001f, fn, 0x00000001],
    [0x80000001, 0x00000020, fn, 0x00000000],
    [0x80000001, 0xffffffff, fn, 0x80000001],
  ], cmdline_opts )


def test_alu_or( cmdline_opts ):
  fn = _alu_fn("or")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000001],
    [0x00000000, 0x00000001, fn, 0x00000001],
    [0xffffffff, 0x00000001, fn, 0xffffffff],
    [0x80000000, 0x00000001, fn, 0x80000001],
    [0x7fffffff, 0xffffffff, fn, 0xffffffff],
    [0x55555555, 0xaaaaaaaa, fn, 0xffffffff],
    [0x80000001, 0x0000001f, fn, 0x8000001f],
    [0x80000001, 0x00000020, fn, 0x80000021],
    [0x80000001, 0xffffffff, fn, 0xffffffff],
  ], cmdline_opts )


def test_alu_xor( cmdline_opts ):
  fn = _alu_fn("xor")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000000],
    [0x00000000, 0x00000001, fn, 0x00000001],
    [0xffffffff, 0x00000001, fn, 0xfffffffe],
    [0x80000000, 0x00000001, fn, 0x80000001],
    [0x7fffffff, 0xffffffff, fn, 0x80000000],
    [0x55555555, 0xaaaaaaaa, fn, 0xffffffff],
    [0x80000001, 0x0000001f, fn, 0x8000001e],
    [0x80000001, 0x00000020, fn, 0x80000021],
    [0x80000001, 0xffffffff, fn, 0x7ffffffe],
  ], cmdline_opts )


def test_alu_slt( cmdline_opts ):
  fn = _alu_fn("slt")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000000],
    [0x00000000, 0x00000001, fn, 0x00000001],
    [0xffffffff, 0x00000001, fn, 0x00000001],
    [0x80000000, 0x00000001, fn, 0x00000001],
    [0x7fffffff, 0xffffffff, fn, 0x00000000],
    [0x55555555, 0xaaaaaaaa, fn, 0x00000000],
    [0x80000001, 0x0000001f, fn, 0x00000001],
    [0x80000001, 0x00000020, fn, 0x00000001],
    [0x80000001, 0xffffffff, fn, 0x00000001],
  ], cmdline_opts )


def test_alu_sra( cmdline_opts ):
  fn = _alu_fn("sra")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000000],
    [0x00000000, 0x00000001, fn, 0x00000000],
    [0xffffffff, 0x00000001, fn, 0xffffffff],
    [0x80000000, 0x00000001, fn, 0xc0000000],
    [0x7fffffff, 0xffffffff, fn, 0x00000000],
    [0x55555555, 0xaaaaaaaa, fn, 0x00155555],
    [0x80000001, 0x0000001f, fn, 0xffffffff],
    [0x80000001, 0x00000020, fn, 0x80000001],
    [0x80000001, 0xffffffff, fn, 0xffffffff],
  ], cmdline_opts )


def test_alu_srl( cmdline_opts ):
  fn = _alu_fn("srl")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000000],
    [0x00000000, 0x00000001, fn, 0x00000000],
    [0xffffffff, 0x00000001, fn, 0x7fffffff],
    [0x80000000, 0x00000001, fn, 0x40000000],
    [0x7fffffff, 0xffffffff, fn, 0x00000000],
    [0x55555555, 0xaaaaaaaa, fn, 0x00155555],
    [0x80000001, 0x0000001f, fn, 0x00000001],
    [0x80000001, 0x00000020, fn, 0x80000001],
    [0x80000001, 0xffffffff, fn, 0x00000001],
  ], cmdline_opts )


def test_alu_sll( cmdline_opts ):
  fn = _alu_fn("sll")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0x00000000, 0x00000000, fn, 0x00000000],
    [0x00000001, 0x00000001, fn, 0x00000002],
    [0x00000000, 0x00000001, fn, 0x00000000],
    [0xffffffff, 0x00000001, fn, 0xfffffffe],
    [0x80000000, 0x00000001, fn, 0x00000000],
    [0x7fffffff, 0xffffffff, fn, 0x80000000],
    [0x55555555, 0xaaaaaaaa, fn, 0x55555400],
    [0x80000001, 0x0000001f, fn, 0x80000000],
    [0x80000001, 0x00000020, fn, 0x80000001],
    [0x80000001, 0xffffffff, fn, 0x80000000],
  ], cmdline_opts )


def test_alu_add_wraparound( cmdline_opts ):
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn out*",
    [0xffffffff, 1, 0, 0],
    [0x7fffffff, 1, 0, 0x80000000],
    [0x80000000, 0x80000000, 0, 0],
  ], cmdline_opts )


def test_alu_comparison_flags( cmdline_opts ):
  fn = _alu_fn("compare")
  run_test_vector_sim( ProcDpathAlu(), [
    "in0 in1 fn ops_eq* ops_lt* ops_ltu*",
    [0, 0, fn, 1, 0, 0],
    [1, 2, fn, 0, 1, 1],
    [2, 1, fn, 0, 0, 0],
    [0xffffffff, 0, fn, 0, 1, 0],
    [0, 0xffffffff, fn, 0, 0, 1],
    [0x80000000, 0x7fffffff, fn, 0, 1, 0],
    [0x7fffffff, 0x80000000, fn, 0, 0, 1],
  ], cmdline_opts )


#-------------------------------------------------------------------------
# cp_op0
#-------------------------------------------------------------------------

def test_alu_cp_op0( cmdline_opts ):
  dut = ProcDpathAlu()

  run_test_vector_sim( dut, [
    ('in0           in1           fn  out*          ops_eq*   ops_lt*  ops_ltu*'),
    [ 0x00000000,   0x00000000,  11,  0x00000000,   '?',      '?',       '?'      ],
    [ 0x0ffaa660,   0x00012304,  11,  0x0ffaa660,   '?',      '?',       '?'      ],
    [ 0x00132050,   0xd6620040,  11,  0x00132050,   '?',      '?',       '?'      ],
    [ 0xfff0a440,   0x00004450,  11,  0xfff0a440,   '?',      '?',       '?'      ],
    [ 0xfeeeeaa3,   0xf4650000,  11,  0xfeeeeaa3,   '?',      '?',       '?'      ],
  ], cmdline_opts )

#-------------------------------------------------------------------------
# cp_op1
#-------------------------------------------------------------------------

def test_alu_cp_op1( cmdline_opts ):
  dut = ProcDpathAlu()

  run_test_vector_sim( dut, [
    ('in0           in1           fn  out*          ops_eq*   ops_lt*  ops_ltu*'),
    [ 0x00000000,   0x00000000,  12,  0x00000000,   '?',      '?',       '?'      ],
    [ 0x0ffaa660,   0x00012304,  12,  0x00012304,   '?',      '?',       '?'      ],
    [ 0x00132050,   0xd6620040,  12,  0xd6620040,   '?',      '?',       '?'      ],
    [ 0xfff0a440,   0x00004450,  12,  0x00004450,   '?',      '?',       '?'      ],
    [ 0xfeeeeaa3,   0xf4650000,  12,  0xf4650000,   '?',      '?',       '?'      ],
  ], cmdline_opts )

#-------------------------------------------------------------------------
# cp_equality
#-------------------------------------------------------------------------

def test_alu_fn_equality( cmdline_opts ):
  dut = ProcDpathAlu()

  run_test_vector_sim( dut, [
    ('in0           in1           fn  out*          ops_eq*   ops_lt*  ops_ltu*'),
    [ 0x00000000,   0x00000000,  14,  0x00000000,   1,        '?',       '?'      ],
    [ 0x0ffaa660,   0x00012304,  14,  0x00000000,   0,        '?',       '?'      ],
    [ 0x00132050,   0xd6620040,  14,  0x00000000,   0,        '?',       '?'      ],
    [ 0xfff0a440,   0x00004450,  14,  0x00000000,   0,        '?',       '?'      ],
    [ 0xfeeeeaa3,   0xf4650000,  14,  0x00000000,   0,        '?',       '?'      ],
  ], cmdline_opts )
