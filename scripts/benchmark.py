"""Measure gateway latency/throughput and signed ledger verification cost."""
from pathlib import Path
from statistics import median
from time import perf_counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.ledger import Ledger
from domains import ALL
from domains.base import World


REQUESTS = 1000


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, int((len(ordered) * p + 0.999999)) - 1)]


def gateway_benchmark(mode):
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    gateway = world.gateway(mode)
    requests = [world.build_request(scenario) for _ in range(REQUESTS)]
    timings = []
    start = perf_counter()
    for request in requests:
        before = perf_counter()
        gateway.handle(request)
        timings.append(perf_counter() - before)
    elapsed = perf_counter() - start
    return median(timings) * 1000, percentile(timings, 0.95) * 1000, REQUESTS / elapsed


def ledger_benchmark(count):
    ledger = Ledger()
    for n in range(count):
        ledger.append({"event": "outcome", "agent": "benchmark", "action": "transfer",
                       "allowed": True, "params_hash": str(n)})
    start = perf_counter()
    valid = ledger.verify()
    elapsed = perf_counter() - start
    if valid is not None:
        raise RuntimeError(f"benchmark ledger failed verification at block {valid}")
    return elapsed * 1000


def main():
    protected = gateway_benchmark("protected")
    naive = gateway_benchmark("naive")
    rows = [
        ("Gateway protected", f"{protected[0]:.3f} ms", f"{protected[1]:.3f} ms", f"{protected[2]:,.1f}"),
        ("Gateway naive", f"{naive[0]:.3f} ms", f"{naive[1]:.3f} ms", f"{naive[2]:,.1f}"),
    ]
    ledger_rows = [(n, ledger_benchmark(n)) for n in (100, 1000, 10000)]
    lines = ["# Trusted Agent Gateway Benchmarks", "",
             f"Gateway results use {REQUESTS:,} legitimate Bank transfer requests. Latencies are per request; throughput is requests per second.",
             "", "| Mode | Median latency | p95 latency | Throughput (req/s) |",
             "|---|---:|---:|---:|"]
    lines.extend(f"| {mode} | {med} | {p95} | {rps} |" for mode, med, p95, rps in rows)
    lines += ["", "Ledger timings include verification of each signed block.", "",
              "| Ledger blocks | Verify time |", "|---:|---:|"]
    lines.extend(f"| {count:,} | {elapsed:.3f} ms |" for count, elapsed in ledger_rows)
    report = "\n".join(lines) + "\n"
    print(report, end="")
    ROOT.joinpath("benchmarks.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
