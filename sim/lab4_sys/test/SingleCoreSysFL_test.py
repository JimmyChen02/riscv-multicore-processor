#=========================================================================
# SingleCoreSysFL_test.py
#=========================================================================
# We apply select tests from lab2 to the single core system.

import pytest

from pymtl3 import *

from lab4_sys.test.harness import asm_test
from lab4_sys.test.harness import run_score_test as run_test

from lab4_sys.SingleCoreSysFL import SingleCoreSysFL

from lab2_proc.test import inst_csr
from lab2_proc.test import inst_add
from lab2_proc.test import inst_mul
from lab2_proc.test import inst_addi
from lab2_proc.test import inst_lw
from lab2_proc.test import inst_sw
from lab2_proc.test import inst_bne
from lab2_proc.test import inst_jal

#''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
# Import additional files from lab2_proc.test as necessary
#'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''

#-------------------------------------------------------------------------
# Tests
#-------------------------------------------------------------------------

@pytest.mark.usefixtures("cmdline_opts")
class Tests:

  @classmethod
  def setup_class( cls ):
    cls.SysType = SingleCoreSysFL

  #-----------------------------------------------------------------------
  # csr
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_csr.gen_basic_test      ),
    asm_test( inst_csr.gen_bypass_test     ),
    asm_test( inst_csr.gen_value_test      ),
    asm_test( inst_csr.gen_random_test     ),
    asm_test( inst_csr.gen_core_stats_test ),
  ])
  def test_csr( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  def test_csr_delays( s ):
    run_test( s.SysType, inst_csr.gen_random_test, delays=True,
              cmdline_opts=s.__class__.cmdline_opts )

  #-----------------------------------------------------------------------
  # add
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_add.gen_basic_test     ),
    asm_test( inst_add.gen_dest_dep_test  ),
    asm_test( inst_add.gen_src0_dep_test  ),
    asm_test( inst_add.gen_src1_dep_test  ),
    asm_test( inst_add.gen_srcs_dep_test  ),
    asm_test( inst_add.gen_srcs_dest_test ),
    asm_test( inst_add.gen_value_test     ),
    asm_test( inst_add.gen_random_test    ),
  ])
  def test_add( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  def test_add_delays( s ):
    run_test( s.SysType, inst_add.gen_random_test, delays=True,
              cmdline_opts=s.__class__.cmdline_opts )

  #-----------------------------------------------------------------------
  # mul
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_mul.gen_basic_test     ),
    #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''
    # Add more rows to the test case table to test more complicated
    # scenarios.
    #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  ])
  def test_mul( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  #'''' LAB TASK '''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  # random stall and delay
  #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''

  #-----------------------------------------------------------------------
  # addi
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_addi.gen_basic_test     ) ,

    #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''
    # Add more rows to the test case table to test more complicated
    # scenarios.
    #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  ])
  def test_addi( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  # random stall and delay
  #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''

  #-----------------------------------------------------------------------
  # lw
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_lw.gen_basic_test     ) ,
    asm_test( inst_lw.gen_dest_dep_test  ) ,
    asm_test( inst_lw.gen_base_dep_test  ) ,
    asm_test( inst_lw.gen_srcs_dest_test ) ,
    asm_test( inst_lw.gen_addr_test      ) ,
    asm_test( inst_lw.gen_random_test    ) ,
  ])
  def test_lw( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  def test_lw_delays( s ):
    run_test( s.SysType, inst_lw.gen_random_test, delays=True,
              cmdline_opts=s.__class__.cmdline_opts )

  #-----------------------------------------------------------------------
  # sw
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_sw.gen_basic_test     ),

    #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''
    # Add more rows to the test case table to test more complicated
    # scenarios.
    #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  ])
  def test_sw( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  # random stall and delay
  #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''

  #-----------------------------------------------------------------------
  # bne
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_bne.gen_basic_test             ),
    asm_test( inst_bne.gen_src0_dep_taken_test    ),
    asm_test( inst_bne.gen_src0_dep_nottaken_test ),
    asm_test( inst_bne.gen_src1_dep_taken_test    ),
    asm_test( inst_bne.gen_src1_dep_nottaken_test ),
    asm_test( inst_bne.gen_srcs_dep_taken_test    ),
    asm_test( inst_bne.gen_srcs_dep_nottaken_test ),
    asm_test( inst_bne.gen_src0_eq_src1_test      ),
    asm_test( inst_bne.gen_value_test             ),
    asm_test( inst_bne.gen_random_test            ),
  ])
  def test_bne( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  # random stall and delay
  #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''

  #-----------------------------------------------------------------------
  # jal
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_jal.gen_basic_test        ) ,

    #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''
    # Add more rows to the test case table to test more complicated
    # scenarios.
    #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  ])

  def test_jal( s, name, test ):
    run_test( s.SysType, test, cmdline_opts=s.__class__.cmdline_opts )

  #''' LAB TASK ''''''''''''''''''''''''''''''''''''''''''''''''''''''''''
  # random stall and delay
  #'''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''''


  @pytest.mark.parametrize("name,test", [
    asm_test(inst_mul.gen_dest_dep_test),
    asm_test(inst_mul.gen_src0_dep_test),
    asm_test(inst_mul.gen_src1_dep_test),
    asm_test(inst_mul.gen_value_test),
    asm_test(inst_mul.gen_random_test),

    asm_test(inst_addi.gen_dest_dep_test),
    asm_test(inst_addi.gen_src_dep_test),
    asm_test(inst_addi.gen_value_test),
    asm_test(inst_addi.gen_random_test),

    asm_test(inst_jal.gen_dest_dep_test),
    asm_test(inst_jal.gen_zero_reg_test),
    asm_test(inst_jal.gen_multijump_test),
    asm_test(inst_jal.gen_random_test),
  ])
  @pytest.mark.parametrize("delays", [False, True])
  def test_extra_instructions(s, name, test, delays):
    run_test(
      s.SysType,
      test,
      delays=delays,
      cmdline_opts=s.__class__.cmdline_opts,
    )

  def test_bne_delays(s):
    run_test(
      s.SysType,
      inst_bne.gen_random_test,
      delays=True,
      cmdline_opts=s.__class__.cmdline_opts,
    )

  @pytest.mark.parametrize("name,test", [
    asm_test(inst_sw.gen_base_dep_test),
    asm_test(inst_sw.gen_src_dep_test),
    asm_test(inst_sw.gen_srcs_dep_test),
    asm_test(inst_sw.gen_addr_test),
    asm_test(inst_sw.gen_value_test),
    asm_test(inst_sw.gen_random_test),
  ])

  @pytest.mark.parametrize("delays", [False, True])
  def test_extra_stores(s, name, test, delays):
    run_test(
      s.SysType,
      test,
      delays=delays,
      cmdline_opts=s.__class__.cmdline_opts,
    )

  @pytest.mark.parametrize("delays", [False, True])
  def test_mixed_loop(s, delays):
    # Compute 2 * (1 + ... + 8), storing/reloading each product.
    program = """
      csrr x1, mngr2proc < 0x2000
      addi x2, x0, 1
      addi x3, x0, 2
      addi x4, x0, 9
      addi x5, x0, 0

    mixed_loop:
      mul  x6, x2, x3
      sw   x6, 0(x1)
      lw   x7, 0(x1)
      add  x5, x5, x7
      addi x1, x1, 4
      addi x2, x2, 1
      bne  x2, x4, mixed_loop

      jal  x0, mixed_done
      addi x5, x5, 1000

    mixed_done:
      csrw proc2mngr, x5 > 72

      .data
      .word 0
      .word 0
      .word 0
      .word 0
      .word 0
      .word 0
      .word 0
      .word 0
    """

    run_test(
      s.SysType,
      program,
      delays=delays,
      cmdline_opts=s.__class__.cmdline_opts,
    )