# Four-core TinyRV2 design and evaluation

[Project overview](../README.md) · [Top-level RTL](../sim/lab4_sys/MultiCoreSys.v) · [Parallel sort](../app/mtbmark/mtbmark-sort.c)

## How the cores reach memory

Each of the four five-stage cores fetches instructions through its own cache. Loads and stores from all four cores share four data-cache banks. Address bits select the bank, so requests to different banks can proceed together. Requests to the same bank compete for access.

![Final four-core cache hierarchy and the hit, eviction and refill paths inside a two-way data bank](figures/cache.png)

[Full-resolution diagram](figures/cache.png) · [Editable TikZ source](figures/cache.tex)

Each crossbar box represents two 4 × 4 networks, one for requests and one for responses. The [cache network](../sim/lab4_sys/CacheNet.v) connects cores to banks. Two instances of the [memory network](../sim/lab4_sys/MemNet.v) handle instruction and data traffic separately.

The first multicore design used six rings. The final design replaced all six with [crossbars](../sim/lab4_sys/XBarNet.v). A transfer can reach its destination in one routing step, avoiding intermediate ring hops. The cost is more wiring as the number of endpoints grows.

## Inside the blocking cache

Each private instruction cache holds 256 bytes. The [shared data cache](../sim/lab4_sys/MultiCoreDataCache.v) holds 1 KiB across four 256-byte banks. Each bank handles one request at a time. The diagram above follows ordinary loads and stores.

| Address field | Private I-cache | Shared D-cache |
| --- | --- | --- |
| Stored tag | [31:7] | [31:7] |
| Set within the bank | [6:4] | [8:6] |
| Bank | Fixed per core | [5:4] |
| Word in a 16-byte line | [3:2] | [3:2] |
| Byte in a word | [1:0] | [1:0] |

The [network adapter](../sim/lab4_sys/NetMsgAdapters.v) selects a data bank before lookup. The [datapath](../sim/lab3_mem/CacheAltDpath.v) stores 25 tag bits in both configurations. In four-bank mode bits 8 and 7 are also part of the set index. Those two bits are redundant within a set. For a dirty eviction, the bank concatenates the victim's stored tag, request bits [6:4], and four zeros to reconstruct the line address.

### Data and tag paths

![Two parallel tag comparators, per-way data arrays, word selection, refill input and eviction address construction](figures/cache-datapath.png)

*Lab 3, Figure 1.* Red identifies the second way and selection logic. Blue signals carry the tag matches to the controller. A word store enables four byte lanes in the selected way. A refill enables all sixteen. The same read register supplies a 32-bit word to the requester or a 128-bit dirty line to memory.

### Controller transitions

![Blocking cache state machine with hit, eviction, refill and response paths](figures/cache-fsm.png)

*Lab 3, Figure 2.* The [controller](../sim/lab3_mem/CacheAltCtrl.v) latches the selected way during tag check (TC). It prefers invalid way 0, then invalid way 1, then the least recently used way. A dirty victim passes through eviction prepare, request and wait (EP, ER, EW). Both miss paths converge at refill request, wait and update (RR, RW, RU).

Initialization (IN) writes the selected word directly and marks the line valid and clean. Initialization, read (RD) and write (WD) all update the set's LRU bit and enter W. The controller holds the response until accepted. The report omits wait-state self-loops.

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

## Figures from the lab reports

### Processor forwarding

![Decode, execute, memory and writeback stages with forwarding to both operand multiplexers](figures/bypass.png)

*Lab 2, Figure 1.* The simplified [processor datapath](../sim/lab2_proc/ProcAltDpath.v) shows the four stages after fetch. Red paths return results to decode. A dependent instruction immediately after a load still stalls for one cycle.

### Original ring system

![Four cores, private instruction caches and four shared data banks in the ring implementation](figures/ring.png)

*Lab 4, Figure 1.* Each network block here represents two rings. The final build keeps the same endpoints and replaces the rings with crossbars.

<details>
<summary>Component measurements · multiplier latency and processor CPI</summary>

![Cycles per multiplication for seven operand datasets](figures/multiplier.png)

*Lab 1, Figure 1.* The variable-latency multiplier saves cycles on sparse inputs. Dense inputs take 35.12 cycles per multiplication versus 34.18 for the baseline.

![Cycles per instruction for stalling and forwarding processors on five benchmarks](figures/pipeline-cpi.png)

*Lab 2, Figure 2.* Forwarding reduces binary search from 2.97 to 1.38 cycles per instruction (CPI). Both designs reach 1.10 CPI for optimized vector addition.

</details>

<details>
<summary>Ring system measurements · normalized speedup and CPI</summary>

Both charts use the original ring system. ST and MT denote single-threaded and multithreaded programs. Base is the single-core system. Alt uses the multicore hardware, with one or four active cores for the MT runs.

![Speedup of the five ring-study configurations relative to the single-threaded baseline](figures/ring-speedup.png)

*Lab 4, Figure 2.* The four-worker ring configuration reaches 1.50× to 2.42×. The system benchmark table above includes the subsequent crossbar measurements.

![Core 0 CPI for four configurations and system CPI for the four-worker configuration](figures/ring-cpi.png)

*Lab 4, Figure 3.* The purple bars divide four-worker cycles by the instruction count of the multithreaded program on the single-core baseline. The other bars show core 0 CPI.

</details>

## Verification and contributions

The Lab 4 report records 551 passing system-lab tests, including 36 multicore memory stress cases across functional and RTL models. Across all four labs, 1,782 tests passed, including 14 encoding tests run separately. These counts describe the reported evaluation, independent of the current repository's CI status.

Jimmy Chen implemented the baseline multiplier control path, processor jumps and branches, and initial multithreaded sort. He evaluated the caches, expanded network and system tests, added memory stress tests, and ran regressions. Joseph Cobb implemented the variable-latency multiplier, forwarding, cache RTL, and multicore integration. He revised the sort and measured system performance. Both teammates contributed to the reports.
