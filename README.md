# Multicore RISC-V Processor

A four-core TinyRV2 system built in Verilog for Cornell ECE 4750, Fall 2026. Each core has a private instruction cache. The cores share a four-bank data cache, with crossbars routing requests and responses between cores, cache banks, and memory.

**Team** · [JimmyChen02](https://github.com/JimmyChen02) and [jhc328-1](https://github.com/jhc328-1). 

## Results

The four-core system achieved a **1.66× to 2.59× simulated speedup** over the single-core baseline across five workloads. Sorting 100 elements took 18,320 cycles on four cores versus 30,454 on one.

[Read the design notes, architecture and sorting diagrams, and benchmark tables](docs/design.md)

## Explore the design

Start with [MultiCoreSys.v](sim/lab4_sys/MultiCoreSys.v) to see how the cores and caches connect. Follow a data request through [CacheNet.v](sim/lab4_sys/CacheNet.v) to the [shared data cache](sim/lab4_sys/MultiCoreDataCache.v). The final design uses [crossbars](sim/lab4_sys/XBarNet.v). A separate [ring network](sim/lab4_sys/Net.v) is also included.

| Component | Implementation |
| --- | --- |
| [Integer multiplier](sim/lab1_imul) | 32-bit multiplication with zero skipping |
| [Processor](sim/lab2_proc) | Five-stage pipeline with data forwarding and load-use stalls |
| [Memory hierarchy](sim/lab3_mem) | Direct-mapped and two-way set-associative caches |
| [System integration](sim/lab4_sys) | Single-core and multicore systems, interconnects, and simulation tests |
| [C benchmarks](app) | [Single-threaded](app/ubmark) and [multithreaded](app/mtbmark) workloads, including sorting |

## Run the tests

See the [workflow reference](docs/run_tests.yml) (inactive) for the Python, PyMTL3, Verilator, and system dependencies. From the repository root, run the RTL simulation tests in a separate build directory.

```sh
mkdir -p sim/build
(cd sim/build && pytest ../lab1_imul ../lab2_proc ../lab3_mem ../lab4_sys)
```

Run the native C tests separately.

```sh
mkdir -p app/build
(cd app/build && ../configure && make check)
```

This repository contains a snapshot of the final team submission at `cc625f7`, with a new README and the original CI workflow archived in `docs/`.
