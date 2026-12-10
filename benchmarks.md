# Trusted Agent Gateway Benchmarks

## Environment

- Python: 3.14.3
- OS/platform: Windows-11-10.0.26300-SP0
- CPU: Intel64 Family 6 Model 154 Stepping 3, GenuineIntel

Gateway results use 1,000 legitimate Bank transfer requests. Latencies are per request; throughput is requests per second.

| Mode | Median latency | p95 latency | Throughput (req/s) |
|---|---:|---:|---:|
| Gateway protected | 0.351 ms | 0.500 ms | 2,720.2 |
| Gateway naive | 0.012 ms | 0.015 ms | 74,115.8 |

Ledger verification times cover every signed block.

| Ledger blocks | Verify time |
|---:|---:|
| 100 | 13.650 ms |
| 1,000 | 93.804 ms |
| 10,000 | 954.280 ms |

Ledger append throughput: 24,403.7 blocks/second over 10,000 in-memory appends.
FileAnchor median publish time: 0.535 ms over 50 fsynced head publications.
Persistent 10,000-block ledger load plus constructor verification: 1020.857 ms.
Persistent 10,000-block ledger standalone verification: 997.442 ms.

These local measurements are not performance guarantees. `--quick` reduces gateway requests to 50; anchor publications remain at 50 and ledger checks remain at 10,000 blocks.
