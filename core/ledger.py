"""Tamper-evident hash-chained ledger (blockchain-style audit log)."""
import hashlib
import json
import time


def _hash(index, ts, data, prev):
    raw = json.dumps([index, ts, data, prev], sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()


class Ledger:
    def __init__(self):
        self.blocks = []
        self.append({"event": "genesis"})

    def append(self, data):
        prev = self.blocks[-1]["hash"] if self.blocks else "0" * 64
        idx = len(self.blocks)
        ts = time.time()
        self.blocks.append({"index": idx, "ts": ts, "data": data, "prev": prev,
                            "hash": _hash(idx, ts, data, prev)})

    def verify(self):
        """Return None if intact, else index of the first broken block."""
        prev = "0" * 64
        for b in self.blocks:
            if b["prev"] != prev or b["hash"] != _hash(b["index"], b["ts"], b["data"], b["prev"]):
                return b["index"]
            prev = b["hash"]
        return None

    def tamper(self, index, new_data):
        """Demo helper: silently edit a past entry."""
        self.blocks[index]["data"] = new_data
