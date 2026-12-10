"""Measure gateway, ledger, anchor, and persistence performance."""
import argparse
import os
import platform
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.anchor import FileAnchor
from core.keys import KeyPair, canonical
from core.ledger import Ledger
from domains import ALL
from domains.base import World


LEDGER_BLOCKS = 10_000


def percentile(values, p):
    ordered = sorted(values)
    return ordered[max(0, int((len(ordered) * p + 0.999999)) - 1)]


def gateway_benchmark(mode, iterations):
    world = World(ALL["Bank"])
    scenario = ALL["Bank"]["scenarios"][0]
    gateway = world.gateway(mode)
    requests = [world.build_request(scenario) for _ in range(iterations)]
    timings = []
    start = perf_counter()
    for request in requests:
        before = perf_counter()
        gateway.handle(request)
        timings.append(perf_counter() - before)
    elapsed = perf_counter() - start
    return median(timings) * 1000, percentile(timings, 0.95) * 1000, iterations / elapsed


def build_ledger(count):
    ledger = Ledger()
    for n in range(count):
        ledger.append({"event": "outcome", "agent": "benchmark", "action": "transfer",
                       "allowed": True, "params_hash": str(n)})
    return ledger


def ledger_verify_benchmark(count):
    ledger = build_ledger(count)
    start = perf_counter()
    valid = ledger.verify()
    elapsed = perf_counter() - start
    if valid is not None:
        raise RuntimeError(f"benchmark ledger failed verification at block {valid}")
    return elapsed * 1000


def ledger_append_benchmark(count):
    ledger = Ledger()
    start = perf_counter()
    for n in range(count):
        ledger.append({"event": "outcome", "agent": "benchmark", "action": "transfer",
                       "allowed": True, "params_hash": str(n)})
    elapsed = perf_counter() - start
    return count / elapsed


def anchor_publish_benchmark(count, signed_head, directory):
    anchor = FileAnchor(Path(directory) / "anchor.jsonl")
    timings = []
    for _ in range(count):
        start = perf_counter()
        anchor.publish(signed_head)
        timings.append(perf_counter() - start)
    return median(timings) * 1000


def persistent_ledger_benchmark(count, directory):
    key = KeyPair()
    ledger = Ledger(signing_key=key)
    for n in range(count):
        ledger.append({"event": "outcome", "agent": "benchmark", "action": "transfer",
                       "allowed": True, "params_hash": str(n)})
    path = Path(directory) / "persistent-ledger.jsonl"
    with path.open("wb") as stream:
        for block in ledger.blocks:
            stream.write(canonical(block) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())

    start = perf_counter()
    loaded = Ledger(signing_key=key, path=path)  # construction also verifies the loaded chain
    load_and_constructor_verify_ms = (perf_counter() - start) * 1000
    start = perf_counter()
    valid = loaded.verify()
    verify_ms = (perf_counter() - start) * 1000
    if valid is not None:
        raise RuntimeError(f"persistent benchmark ledger failed at block {valid}")
    return load_and_constructor_verify_ms, verify_ms


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="use 50 gateway and anchor iterations")
    args = parser.parse_args(argv)
    request_count = 50 if args.quick else 1_000
    anchor_count = 50

    protected = gateway_benchmark("protected", request_count)
    naive = gateway_benchmark("naive", request_count)
    append_rps = ledger_append_benchmark(LEDGER_BLOCKS)
    ledger_rows = [(n, ledger_verify_benchmark(n)) for n in (100, 1_000, LEDGER_BLOCKS)]
    with TemporaryDirectory(prefix="agent-gateway-benchmark-") as directory:
        key = KeyPair()
        signed_head = Ledger(signing_key=key).export_head()
        anchor_ms = anchor_publish_benchmark(anchor_count, signed_head, directory)
        load_verify_ms, persisted_verify_ms = persistent_ledger_benchmark(LEDGER_BLOCKS, directory)

    cpu = platform.processor() or "not reported by platform.processor()"
    environment = (f"- Python: {platform.python_version()}\n"
                   f"- OS/platform: {platform.platform()}\n"
                   f"- CPU: {cpu}")
    rows = [
        ("Gateway protected", f"{protected[0]:.3f} ms", f"{protected[1]:.3f} ms", f"{protected[2]:,.1f}"),
        ("Gateway naive", f"{naive[0]:.3f} ms", f"{naive[1]:.3f} ms", f"{naive[2]:,.1f}"),
    ]
    lines = ["# Trusted Agent Gateway Benchmarks", "", "## Environment", "", environment,
             "", f"Gateway results use {request_count:,} legitimate Bank transfer requests. "
             "Latencies are per request; throughput is requests per second.", "",
             "| Mode | Median latency | p95 latency | Throughput (req/s) |",
             "|---|---:|---:|---:|"]
    lines.extend(f"| {mode} | {med} | {p95} | {rps} |" for mode, med, p95, rps in rows)
    lines += ["", "Ledger verification times cover every signed block.", "",
              "| Ledger blocks | Verify time |", "|---:|---:|"]
    lines.extend(f"| {count:,} | {elapsed:.3f} ms |" for count, elapsed in ledger_rows)
    lines += ["", f"Ledger append throughput: {append_rps:,.1f} blocks/second over {LEDGER_BLOCKS:,} in-memory appends.",
              f"FileAnchor median publish time: {anchor_ms:.3f} ms over {anchor_count} fsynced head publications.",
              f"Persistent {LEDGER_BLOCKS:,}-block ledger load plus constructor verification: {load_verify_ms:.3f} ms.",
              f"Persistent {LEDGER_BLOCKS:,}-block ledger standalone verification: {persisted_verify_ms:.3f} ms.",
              "", "These local measurements are not performance guarantees. `--quick` reduces gateway requests to 50; anchor publications remain at 50 and ledger checks remain at 10,000 blocks."]
    report = "\n".join(lines) + "\n"
    print(report, end="")
    ROOT.joinpath("benchmarks.md").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
