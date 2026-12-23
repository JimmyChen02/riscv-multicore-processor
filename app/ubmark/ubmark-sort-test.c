//========================================================================
// Unit tests for ubmark sort
//========================================================================

#include "ece4750.h"
#include "ubmark-sort.h"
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

  ubmark_sort( a, 4 );

  for ( int i = 0; i < 4; i++ )
    ECE4750_CHECK_INT_EQ( a[i] , a_ref[i] );

  ECE4750_CHECK_INT_EQ( ece4750_get_heap_usage(), 0 );
}

void test_case_2_sizes()
{
  ECE4750_CHECK(L"test_case_2_sizes");

  ubmark_sort(NULL, 0);

  for (int n = 1; n <= 33; n++) {
    int a[35];

    a[0] = 12345;
    a[n + 1] = -12345;

    for (int i = 0; i < n; i++)
      a[i + 1] = n - i;

    ubmark_sort(&a[1], n);

    for (int i = 0; i < n; i++)
      ECE4750_CHECK_INT_EQ(a[i + 1], i + 1);

    ECE4750_CHECK_INT_EQ(a[0], 12345);
    ECE4750_CHECK_INT_EQ(a[n + 1], -12345);
  }

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}


void test_case_3_values()
{
  ECE4750_CHECK(L"test_case_3_values");

  int a[] = {
    2147483647, -3, 0, -2147483647 - 1, -3, 7, 0
  };

  int ref[] = {
    -2147483647 - 1, -3, -3, 0, 0, 7, 2147483647
  };

  ubmark_sort(a, 7);

  for (int i = 0; i < 7; i++)
    ECE4750_CHECK_INT_EQ(a[i], ref[i]);

  ubmark_sort(a, 7);

  for (int i = 0; i < 7; i++)
    ECE4750_CHECK_INT_EQ(a[i], ref[i]);

  int equal[33];

  for (int i = 0; i < 33; i++)
    equal[i] = -5;

  ubmark_sort(equal, 33);

  for (int i = 0; i < 33; i++)
    ECE4750_CHECK_INT_EQ(equal[i], -5);

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}


void test_case_4_random()
{
  ECE4750_CHECK(L"test_case_4_random");

  ece4750_srand(0x4750);

  int sizes[] = {5, 16, 17, 31, 65, 100, 131};

  for (int t = 0; t < 7; t++) {
    int a[131];
    int n = sizes[t];

    // Shuffle known values so the exact sorted output is known.
    for (int i = 0; i < n; i++)
      a[i] = (i / 4) - 10;

    for (int i = n - 1; i > 0; i--) {
      int j;

      do {
        j = ece4750_rand() & 255;
      } while (j > i);

      int temp = a[i];
      a[i] = a[j];
      a[j] = temp;
    }

    ubmark_sort(a, n);

    for (int i = 0; i < n; i++)
      ECE4750_CHECK_INT_EQ(a[i], (i / 4) - 10);
  }

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}


void test_case_5_helpers()
{
  ECE4750_CHECK(L"test_case_5_helpers");

  int a[] = {99, 4, -1, 4, 0, 88};
  int ref[] = {99, -1, 0, 4, 4, 88};

  ubmark_sort_insertion(a, 1, 4);

  for (int i = 0; i < 6; i++)
    ECE4750_CHECK_INT_EQ(a[i], ref[i]);

  // Empty and singleton subranges.
  ubmark_sort_insertion(a, 2, 1);
  ubmark_sort_insertion(a, 2, 2);

  for (int i = 0; i < 6; i++)
    ECE4750_CHECK_INT_EQ(a[i], ref[i]);

  static const int inputs[5][7] = {
    {99, 5, 4, 3, 2, 1, 88},
    {99, 1, 2, 3, 4, 5, 88},
    {99, -1, 2, -1, 0, 2, 88},
    {99, -5, -5, -5, -5, -5, 88},
    {99, 2147483647, 0, -2147483647 - 1, -1, 1, 88}
  };

  for (int t = 0; t < 5; t++) {
    int b[7];

    for (int i = 0; i < 7; i++)
      b[i] = inputs[t][i];

    int p = ubmark_sort_partition(b, 1, 5);

    ECE4750_CHECK_INT_EQ(p >= 1 && p < 5, 1);
    ECE4750_CHECK_INT_EQ(b[0], 99);
    ECE4750_CHECK_INT_EQ(b[6], 88);

    // Every left-side value must be <= every right-side value.
    if (p >= 1 && p < 5) {
      for (int i = 1; i <= p; i++) {
        for (int j = p + 1; j <= 5; j++)
          ECE4750_CHECK_INT_EQ(b[i] <= b[j], 1);
      }
    }

    for (int i = 1; i <= 5; i++) {
      int before = 0;
      int after = 0;

      for (int j = 1; j <= 5; j++) {
        if (inputs[t][j] == inputs[t][i])
          before++;

        if (b[j] == inputs[t][i])
          after++;
      }

      ECE4750_CHECK_INT_EQ(after, before);
    }
  }
}


void test_case_6_eval_dataset()
{
  ECE4750_CHECK(L"test_case_6_eval_dataset");

  ubmark_sort(eval_src, eval_size);

  for (int i = 0; i < eval_size; i++)
    ECE4750_CHECK_INT_EQ(eval_src[i], eval_ref[i]);

  ECE4750_CHECK_INT_EQ(ece4750_get_heap_usage(), 0);
}

//------------------------------------------------------------------------
// main
//------------------------------------------------------------------------

int main( int argc, char** argv )
{
  __n = ( argc == 1 ) ? 0 : ece4750_atoi( argv[1] );

  if ( (__n <= 0) || (__n == 1 ) ) test_case_1_sort_basic();
  if ((__n <= 0) || (__n == 2)) test_case_2_sizes();
  if ((__n <= 0) || (__n == 3)) test_case_3_values();
  if ((__n <= 0) || (__n == 4)) test_case_4_random();
  if ((__n <= 0) || (__n == 5)) test_case_5_helpers();
  if ((__n <= 0) || (__n == 6)) test_case_6_eval_dataset();

  ece4750_wprintf( L"\n\n" );
  return ece4750_check_status;
}
