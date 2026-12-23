//========================================================================
// mtbmark-sort
//========================================================================

#include "mtbmark-sort.h"
#include "ece4750.h"

// We include ubmark-sort.h so you can call the single-threaded sort
// (which is already tested!) in your multi-threaded sort if you want.

#include "ubmark-sort.h"

// mtbmark_sort
void mtbmark_sort_merge( int* dest, int* a, int a_size, int* b, int b_size )
{
  int i = 0;
  int j = 0;
  int k = 0;
  while ( i < a_size && j < b_size ) {
    if ( a[i] <= b[j] )
      dest[k++] = a[i++];
    else
      dest[k++] = b[j++];
  }
  while ( i < a_size )
    dest[k++] = a[i++];
  while ( j < b_size )
    dest[k++] = b[j++];
}

typedef struct
{
  int* x;
  int  size;
}
sort_arg_t;

static void sort_work( void* arg_vptr )
{
  sort_arg_t* arg_ptr = (sort_arg_t*) arg_vptr;
  ubmark_sort( arg_ptr->x, arg_ptr->size );
}

typedef struct
{
  int* dest;
  int* a;
  int  a_size;
  int* b;
  int  b_size;
}
merge_arg_t;

static void merge_work( void* arg_vptr )
{
  merge_arg_t* arg_ptr = (merge_arg_t*) arg_vptr;
  mtbmark_sort_merge( arg_ptr->dest, arg_ptr->a, arg_ptr->a_size,
                      arg_ptr->b, arg_ptr->b_size );
}

// mtbmark_sort
void mtbmark_sort( int* x, int size )
{
  if ( size < 2 )
    return;

  int q  = size >> 2;
  int s1 = q;
  int s2 = q + q;
  int s3 = s2 + q;

  sort_arg_t sort_args[4] = {
    { x,      s1        },
    { x + s1, s2 - s1   },
    { x + s2, s3 - s2   },
    { x + s3, size - s3 },
  };

  ece4750_bthread_spawn( 1, &sort_work, &sort_args[1] );
  ece4750_bthread_spawn( 2, &sort_work, &sort_args[2] );
  ece4750_bthread_spawn( 3, &sort_work, &sort_args[3] );

  sort_work( &sort_args[0] );

  ece4750_bthread_join( 1 );
  ece4750_bthread_join( 2 );
  ece4750_bthread_join( 3 );

  int* tmp = (int*) ece4750_malloc( size * (int) sizeof(int) );
  merge_arg_t merge_arg = { tmp + s2, x + s2, s3 - s2, x + s3, size - s3 };

  ece4750_bthread_spawn( 1, &merge_work, &merge_arg );
  mtbmark_sort_merge( tmp, x, s1, x + s1, s2 - s1 );
  ece4750_bthread_join( 1 );
  mtbmark_sort_merge( x, tmp, s2, tmp + s2, size - s2 );
  ece4750_free( tmp );
}