//========================================================================
// ubmark-sort
//========================================================================
// This microbenchmark sorts an array of integers.

#ifndef UBMARK_SORT_H
#define UBMARK_SORT_H


void ubmark_sort_insertion( int* x, int lo, int hi );
int  ubmark_sort_partition( int* x, int lo, int hi );
void ubmark_sort( int* x, int size );

#endif /* UBMARK_SORT_H */

