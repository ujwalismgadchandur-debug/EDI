# Trusted Agent Gateway Benchmarks

Gateway results use 1,000 legitimate Bank transfer requests. Latencies are per request; throughput is requests per second.

| Mode | Median latency | p95 latency | Throughput (req/s) |
|---|---:|---:|---:|
| Gateway protected | 0.335 ms | 0.514 ms | 2,768.9 |
| Gateway naive | 0.007 ms | 0.013 ms | 116,537.9 |

Ledger timings include verification of each signed block.

| Ledger blocks | Verify time |
|---:|---:|
| 100 | 10.481 ms |
| 1,000 | 97.130 ms |
| 10,000 | 979.011 ms |
