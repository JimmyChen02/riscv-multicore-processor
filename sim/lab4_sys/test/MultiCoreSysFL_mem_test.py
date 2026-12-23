#=========================================================================
# MultiCoreSysFL_mem_test.py
#=========================================================================
# This is where you should include directed tests meant to specifically
# stress the multicore memory system. So focus on tests with different
# load/store access patterns, but keep in mind that different cores
# should not load/store the same word! If two cores load, modify, store
# different values to the same address there is no guarantee what the
# final correct result should be. This is a "race condition". You
# _should_ include tests where multiple cores are accessing different
# words on the same cache line. Random testing is also great to help
# stress the multicore memory system.

import pytest

from pymtl3 import *

from lab4_sys.test.harness import asm_test
from lab4_sys.test.harness import run_mcore_test as run_test

from lab4_sys.MultiCoreSysFL import MultiCoreSysFL

from lab4_sys.test  import inst_mem_mcore

#-------------------------------------------------------------------------
# Tests
#-------------------------------------------------------------------------

@pytest.mark.usefixtures("cmdline_opts")
class Tests:

  @classmethod
  def setup_class( cls ):
    cls.SysType = MultiCoreSysFL

  #-----------------------------------------------------------------------
  # mem_mcore
  #-----------------------------------------------------------------------

  @pytest.mark.parametrize( "name,test", [
    asm_test( inst_mem_mcore.gen_basic_test     ),
    asm_test(inst_mem_mcore.gen_same_line_test),
    asm_test(inst_mem_mcore.gen_different_lines_test),
    asm_test(inst_mem_mcore.gen_strided_test),
    asm_test(inst_mem_mcore.gen_random_test),
    asm_test(inst_mem_mcore.gen_different_banks_test),
    asm_test(inst_mem_mcore.gen_conflict_test),
    asm_test(inst_mem_mcore.gen_mixed_test),
    asm_test(inst_mem_mcore.gen_random_addresses_test),
  ])
  @pytest.mark.parametrize(
    "delays", [False, True], ids=["normal", "delayed"]
  )
  def test_mem_mcore( s, name, test, delays ):
    run_test( s.SysType, test, delays = delays, cmdline_opts=s.__class__.cmdline_opts )

