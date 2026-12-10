# Trusted Agent Gateway Benchmarks

Gateway results use 1,000 legitimate Bank transfer requests. Latencies are per request; throughput is requests per second.

| Mode | Median latency | p95 latency | Throughput (req/s) |
|---|---:|---:|---:|
| Gateway protected | 0.366 ms | 0.696 ms | 2,450.3 |
| Gateway naive | 0.007 ms | 0.012 ms | 100,474.2 |

Ledger timings include verification of each signed block.

| Ledger blocks | Verify time |
|---:|---:|
| 100 | 9.355 ms |
| 1,000 | 142.640 ms |
| 10,000 | 1068.185 ms |
