//========================================================================
// Unit tests for mtbmark sort
//========================================================================

#include "ece4750.h"
#include "mtbmark-sort.h"
#include "ubmark-sort.dat"

//------------------------------------------------------------------------
// is_sorted
//------------------------------------------------------------------------
// Helper function that returns 1 if sorted and 0 if unsorted

int is_sorted( int* x, int n )
{
  for ( int i = 0; i < n-1; i++ ) {
    if ( x[i] > x[i+1] )
      return 0;
  }
  return 1;
}

//------------------------------------------------------------------------
// test_case_1_sort_basic
//------------------------------------------------------------------------

void test_case_1_sort_basic()
{
  ECE4750_CHECK( L"test_case_1_sort_basic" );

  int a[]     = { 4, 3, 6, 5, };
  int a_ref[] = { 3, 4, 5, 6, };

  mtbmark_sort( a, 4 );

  for ( int i = 0; i < 4; i++ )
    ECE4750_CHECK_INT_EQ( a[i] , a_ref[i] );

  ECE4750_CHECK_INT_EQ( ece4750_get_heap_usage(), 0 );
}

//----------------------------------------------------------------------
// test_case_2_small_sizes
// checking empty arrays, single element, and sizes with uneven or empty chunks
//----------------------------------------------------------------------
void test_case_2_small_sizes()
{
  ECE4750_CHECK(L"test_case_2_small_sizes");

  mtbmark_sort(NULL, 0);

  int single[] = {42};

  mtbmark_sort(single, 1);

  ECE4750_CHECK_INT_EQ(single[0], 42);

  for (int n = 2; n <= 19; n++) {
    int a[21];

    a[0] = 12345;
    a[n + 1] = -12345;

    for (int i = 0; i < n; i++) {
      a[i + 1] = n - i;
    }

    mtbmark_sort(&a[1], n);

    for (int i = 0; i < n; i++) {
      ECE4750_CHECK_INT_EQ(a[i + 1], i + 1);
    }

    ECE4750_CHECK_INT_EQ(a[0], 12345);
    ECE4750_CHECK_INT_EQ(a[n + 1], -12345);
    ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
  }
}

//------------------------------------------------------------------------
// test_case_3_values
// Negatives, dupes, extreme values, and already sorted inputs
//------------------------------------------------------------------------
void test_case_3_values()
{
  ECE4750_CHECK(L"test_case_3_values");

  int a[] = {
    2147483647, -3, 0, -2147483647 - 1, -3, 7, 0
  };

  int a_ref[] = {
    -2147483647 - 1, -3, -3, 0, 0, 7, 2147483647
  };

  mtbmark_sort(a, 7);

  for (int i = 0; i < 7; i++) {
    ECE4750_CHECK_INT_EQ(a[i], a_ref[i]);
  }

  mtbmark_sort(a, 7);

  for (int i = 0; i < 7; i++) {
    ECE4750_CHECK_INT_EQ(a[i], a_ref[i]);
  }

  int equal[17];

  for (int i = 0; i < 17; i++) {
    equal[i] = -5;
  }

  mtbmark_sort(equal, 17);

  for (int i = 0; i < 17; i++) {
    ECE4750_CHECK_INT_EQ(equal[i], -5);
  }

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}

//------------------------------------------------------------------------
// test_case_4_merge
// test merger helper
//------------------------------------------------------------------------
void test_case_4_merge()
{
  ECE4750_CHECK(L"test_case_4_merge");

  int left[]  = {-5, 0, 4};
  int right[] = {-3, 0, 7};

  // Merge two sorted arrays into a separate destination.
  int dest[] = {99, 0, 0, 0, 0, 0, 0, 88};
  int ref[]  = {99, -5, -3, 0, 0, 4, 7, 88};

  mtbmark_sort_merge(&dest[1], left, 3, right, 3);

  for (int i = 0; i < 8; i++)
    ECE4750_CHECK_INT_EQ(dest[i], ref[i]);

  int dest_left_empty[] = {99, 0, 0, 0, 88};
  int ref_left_empty[]  = {99, -3, 0, 7, 88};

  mtbmark_sort_merge(&dest_left_empty[1], left, 0, right, 3);

  for (int i = 0; i < 5; i++)
    ECE4750_CHECK_INT_EQ(dest_left_empty[i], ref_left_empty[i]);

  // Empty right input.
  int dest_right_empty[] = {99, 0, 0, 0, 88};
  int ref_right_empty[]  = {99, -5, 0, 4, 88};

  mtbmark_sort_merge(&dest_right_empty[1], left, 3, right, 0);

  for (int i = 0; i < 5; i++)
    ECE4750_CHECK_INT_EQ(dest_right_empty[i], ref_right_empty[i]);

  int dest_both_empty[] = {99, 88};

  mtbmark_sort_merge(&dest_both_empty[1], left, 0, right, 0);

  ECE4750_CHECK_INT_EQ(dest_both_empty[0], 99);
  ECE4750_CHECK_INT_EQ(dest_both_empty[1], 88);

  int left_ref[]  = {-5, 0, 4};
  int right_ref[] = {-3, 0, 7};

  for (int i = 0; i < 3; i++) {
    ECE4750_CHECK_INT_EQ(left[i], left_ref[i]);
    ECE4750_CHECK_INT_EQ(right[i], right_ref[i]);
  }
}

//------------------------------------------------------------------------
// test_case_5_random
// checks order + preservation of all randomly generated values
//------------------------------------------------------------------------
void test_case_5_random()
{
  ECE4750_CHECK(L"test_case_5_random");

  ece4750_srand(0x4750);

  int sizes[] = {5, 31, 65, 100, 131};

  for (int t = 0; t < 5; t++) {
    int a[131];
    int n = sizes[t];

    for (int i = 0; i < n; i++) {
      a[i] = (i / 4) - 10;
    }

    for (int i = n - 1; i > 0; i--) {
      int j;

      do {
        j = ece4750_rand() & 255;
      } while ( j > i );
      int temp = a[i];
      a[i] = a[j];
      a[j] = temp;
    }

    mtbmark_sort(a, n);

    ECE4750_CHECK_INT_EQ(is_sorted(a, n), 1);

    for (int i = 0; i < n; i++) {
      ECE4750_CHECK_INT_EQ(a[i], (i / 4) - 10);
    }
    ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
  }
}

//------------------------------------------------------------------------
// test_case_6_eval_dataset
//------------------------------------------------------------------------
void test_case_6_eval_dataset()
{
  ECE4750_CHECK(L"test_case_6_eval_dataset");

  mtbmark_sort(eval_src, eval_size);

  for (int i = 0; i < eval_size; i++) {
    ECE4750_CHECK_INT_EQ(eval_src[i], eval_ref[i]);
  }

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}

//------------------------------------------------------------------------
// test_case_7_one_worker
//------------------------------------------------------------------------
void test_case_7_one_worker()
{
  ECE4750_CHECK(L"test_case_7_one_worker");

  int original_workers = ece4750_bthread_get_num_workers();

  int a[] = {9, 1, 8, 2, 7, 3, 6, 4, 5};

  ece4750_bthread_set_num_workers(1);

  mtbmark_sort(a, 9);

  ece4750_bthread_set_num_workers(original_workers);

  for (int i = 0; i < 9; i++) {
    ECE4750_CHECK_INT_EQ(a[i], i + 1);
  }

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}

//------------------------------------------------------------------------
// main
//------------------------------------------------------------------------

int main( int argc, char** argv )
{
  __n = ( argc == 1 ) ? 0 : ece4750_atoi( argv[1] );

  if ( (__n <= 0) || (__n == 1 ) ) test_case_1_sort_basic();
  if ( (__n <= 0) || (__n == 2) ) test_case_2_small_sizes();
  if ( (__n <= 0) || (__n == 3) ) test_case_3_values();
  if ( (__n <= 0) || (__n == 4) ) test_case_4_merge();
  if ( (__n <= 0) || (__n == 5) ) test_case_5_random();
  if ( (__n <= 0) || (__n == 6) ) test_case_6_eval_dataset();
  if ( (__n <= 0) || (__n == 7) ) test_case_7_one_worker();

  ece4750_wprintf( L"\n\n" );
  return ece4750_check_status;
}
