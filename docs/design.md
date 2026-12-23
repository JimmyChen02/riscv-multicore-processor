# Four-core TinyRV2 design and evaluation

[Project overview](../README.md) · [Top-level RTL](../sim/lab4_sys/MultiCoreSys.v) · [Parallel sort](../app/mtbmark/mtbmark-sort.c)

## How the cores reach memory

Each of the four five-stage cores fetches instructions through its own cache. Loads and stores from all four cores share four data-cache banks. Address bits select the bank, so requests to different banks can proceed together. Requests to the same bank compete for access.

```mermaid
flowchart TB
    I["Instruction memory port"] <--> IX["Instruction memory crossbars"]
    IX <--> IC["4 private instruction caches"]
    IC <-->|One per core| CPU["4 TinyRV2 cores"]
    CPU <--> CX["Data cache crossbars"]
    CX <--> DC["4 shared data cache banks"]
    DC <--> MX["Data memory crossbars"]
    MX <--> M["Data memory port"]
```

Each crossbar box represents two 4 × 4 networks, one for requests and one for responses. The [cache network](../sim/lab4_sys/CacheNet.v) connects cores to banks. Two instances of the [memory network](../sim/lab4_sys/MemNet.v) handle instruction and data traffic separately.

The first multicore design used six rings. The final design replaced all six with [crossbars](../sim/lab4_sys/XBarNet.v). A transfer can reach its destination in one routing step, avoiding intermediate ring hops. The cost is more wiring as the number of endpoints grows.

## Sorting 100 elements

The [C implementation](../app/mtbmark/mtbmark-sort.c) splits the input into four contiguous chunks. Core 0 starts three workers and sorts its own chunk. After the four sorts finish, two cores merge pairs of chunks into separate regions of a temporary buffer. Core 0 performs the final merge.

```mermaid
flowchart LR
    A["Core 0 · sort 25"] --> E["Core 0 · merge 50"]
    B["Core 1 · sort 25"] --> E
    C["Core 2 · sort 25"] --> F["Core 1 · merge 50"]
    D["Core 3 · sort 25"] --> F
    E --> G["Core 0 · merge 100"]
    F --> G
```

The serial merge and thread startup costs limit speedup on this small input. Switching from rings to crossbars reduced the four-core sort from 20,336 to 18,320 cycles, a 9.9% reduction. Comparing the final result with the single-core baseline gives 30,454 / 18,320 = **1.66×**.

## System benchmarks

The team measured simulated cycles. Speedup divides single-threaded, single-core cycles by multithreaded, four-core cycles for the same workload. This assumes equal clock periods. The comparison changes both hardware and software. To isolate the network change, compare the two four-core columns.

| Workload | Single core | Four cores, rings | Four cores, crossbars | Crossbar system vs. single core |
| --- | ---: | ---: | ---: | ---: |
| Vector addition | 4,267 | 2,728 | 2,405 | 1.77× |
| Complex multiplication | 12,461 | 5,488 | 4,849 | 2.57× |
| Median filter | 29,093 | 12,806 | 11,649 | 2.50× |
| Binary search | 10,705 | 4,426 | 4,138 | 2.59× |
| Sort | 30,454 | 20,336 | 18,320 | 1.66× |

Source · Team Lab 4 report, Tables 2 and 3, December 6, 2026.

## Component experiments

Each row compares two implementations of one component in simulation. These ratios cannot be multiplied together or applied to the whole system.

| Experiment | Baseline cycles | Alternative cycles | Speedup |
| --- | ---: | ---: | ---: |
| Small operands, 50 multiplies, fixed vs. variable latency | 1,709 | 397 | 4.30× |
| Dense operands, 50 multiplies, fixed vs. variable latency | 1,709 | 1,756 | 0.97× |
| Binary search, stalls vs. forwarding | 4,537 | 2,116 | 2.14× |
| Median filter, stalls vs. forwarding | 5,220 | 2,525 | 2.07× |
| Conflict reads and writes, direct-mapped vs. two-way | 9,865 | 1,079 | 9.14× |
| Three-line loop, direct-mapped vs. two-way | 6,384 | 8,109 | 0.79× |

The cache evaluation covered six traces. On `conflict_rw`, two lines competed for the same slot in the direct-mapped cache. The two-way cache could retain both, reducing misses from 256 to 2 across 256 requests and avoiding repeated dirty writebacks. On `loop3`, misses rose from 225 to 300. The benefit depended on the access pattern.

Source · Team Lab 1, 2, and 3 reports, Table 2 in each.

## Verification and contributions

The Lab 4 report records 551 passing system-lab tests, including 36 multicore memory stress cases across functional and RTL models. Across all four labs, 1,782 tests passed, including 14 encoding tests run separately. These counts describe the reported evaluation, independent of the current repository's CI status.

Jimmy Chen implemented the baseline multiplier control path, processor jumps and branches, and initial multithreaded sort. He evaluated the caches, expanded network and system tests, added memory stress tests, and ran regressions. Joseph Cobb implemented the variable-latency multiplier, forwarding, cache RTL, and multicore integration. He revised the sort and measured system performance. Both teammates contributed to the reports.
