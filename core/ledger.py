"""Tamper-evident hash-chained ledger (blockchain-style audit log)."""
import hashlib
import json
import os
import threading
import time


def _hash(index, ts, data, prev):
    return hashlib.sha256(canonical([index, ts, data, prev])).hexdigest()


def verify_anchor(anchor, trusted_public_key):
    """Check that a signed chain head was issued by the pinned ledger key."""
    try:
        if not isinstance(anchor, dict):
            return False
        payload = {"index": anchor["index"], "hash": anchor["hash"]}
        return (anchor["public_key"] == trusted_public_key
                and isinstance(anchor["index"], int) and anchor["index"] >= 0
                and isinstance(anchor["hash"], str)
                and verify(trusted_public_key, payload, anchor["sig"], "T-ledger-v1"))
    except Exception:
        return False


class Ledger:
    def __init__(self):
        self.blocks = []
        self._lock = threading.Lock()
        self.path = Path(path) if path is not None else None
        if self.path is not None and self.path.exists():
            try:
                lines = self.path.read_text(encoding="utf-8").splitlines()
                if not lines:
                    raise ValueError("persistent ledger is empty")
                self.blocks = [json.loads(line) for line in lines]
            except Exception as exc:
                raise ValueError("could not load persistent ledger") from exc
            broken = self.verify(trusted_public_key=self.public_key)
            if broken is not None:
                raise ValueError(f"persistent ledger is invalid at block {broken}")
        else:
            self.append({"event": "genesis", "agent": "genesis", "action": "start", "allowed": None})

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
        if expected_head is not None:
            if isinstance(expected_head, dict):
                if not verify_anchor(expected_head, trusted):
                    return expected_head.get("index", 0)
                index, digest = expected_head["index"], expected_head["hash"]
            else:
                index, digest = expected_head
            if len(self.blocks) <= index:
                return len(self.blocks)
            if self.blocks[index]["hash"] != digest:
                return index
        return None

    def head(self):
        if not self.blocks:
            return (-1, "0" * 64)
        b = self.blocks[-1]
        return (b["index"], b["hash"])

    def export_head(self):
        index, digest = self.head()
        payload = {"index": index, "hash": digest}
        return {**payload, "public_key": self.public_key,
                "sig": self.signing_key.sign(payload, "T-ledger-v1")}

    def tamper(self, index, new_data):
        """Demo helper: silently edit a past entry."""
        self.blocks[index]["data"] = new_data

    def tamper_and_rehash(self, index, new_data):
        """Edit a block and recompute later hashes without valid signatures."""
        canonical(new_data)
        self.blocks[index]["data"] = new_data
        for i in range(index, len(self.blocks)):
            b = self.blocks[i]
            b["prev"] = self.blocks[i - 1]["hash"] if i else "0" * 64
            b["hash"] = _hash(b["index"], b["ts"], b["data"], b["prev"])

    def rewrite(self, index, new_data):
        """Demo helper: a smarter insider edits an entry AND recomputes every later hash,
        but cannot re-sign because the signing key is not theirs."""
        self.blocks[index]["data"] = new_data
        for i in range(index, len(self.blocks)):
            b = self.blocks[i]
            if i:
                b["prev"] = self.blocks[i - 1]["hash"]
            b["hash"] = _hash(b["index"], b["ts"], b["data"], b["prev"])