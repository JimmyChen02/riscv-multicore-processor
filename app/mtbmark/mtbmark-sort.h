//========================================================================
// mtbmark-sort
//========================================================================
// This microbenchmark sorts an array of integers.

#ifndef MTBMARK_SORT_H
#define MTBMARK_SORT_H
void mtbmark_sort_merge( int* dest, int* a, int a_size, int* b, int b_size );
void mtbmark_sort( int* x, int size );
#endif /* MTBMARK_SORT_H */