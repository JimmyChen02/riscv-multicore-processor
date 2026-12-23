//========================================================================
// ubmark-sort
//========================================================================

#include "ubmark-sort.h"
#include "ece4750.h"

#define UBMARK_SORT_CUTOFF 16

static inline void ubmark_sort_swap( int* x, int i, int j )
{
  int tmp = x[i];
  x[i] = x[j];
  x[j] = tmp;
}

void ubmark_sort_insertion( int* x, int lo, int hi )
{
  for ( int i = lo + 1; i <= hi; i++ ) {
    int key = x[i];
    int j   = i - 1;
    while ( j >= lo && x[j] > key ) {
      x[j+1] = x[j];
      j--;
    }
    x[j+1] = key;
  }
}

int ubmark_sort_partition( int* x, int lo, int hi )
{
  int mid = lo + ( ( hi - lo ) >> 1 );

  if ( x[mid] < x[lo]  ) ubmark_sort_swap( x, lo,  mid );
  if ( x[hi]  < x[lo]  ) ubmark_sort_swap( x, lo,  hi  );
  if ( x[hi]  < x[mid] ) ubmark_sort_swap( x, mid, hi  );

  int pivot = x[mid];
  int i = lo - 1;
  int j = hi + 1;

  while ( 1 ) {
    do { i++; } while ( x[i] < pivot );
    do { j--; } while ( x[j] > pivot );
    if ( i >= j )
      return j;
    ubmark_sort_swap( x, i, j );
  }
}

static void ubmark_sort_quicksort( int* x, int lo, int hi )
{
  while ( hi - lo + 1 > UBMARK_SORT_CUTOFF ) {
    int p = ubmark_sort_partition( x, lo, hi );
    if ( p - lo < hi - p ) {
      ubmark_sort_quicksort( x, lo, p );
      lo = p + 1;
    }
    else {
      ubmark_sort_quicksort( x, p + 1, hi );
      hi = p;
    }
  }
  ubmark_sort_insertion( x, lo, hi );
}


void ubmark_sort( int* x, int size )
{
  if ( size < 2 )
    return;
  ubmark_sort_quicksort( x, 0, size - 1 );
}

