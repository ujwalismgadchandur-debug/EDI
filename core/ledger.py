"""Tamper-evident, signed, hash-chained audit ledger."""
import hashlib
import json
import os
import threading
import time
from pathlib import Path
from .keys import KeyPair, canonical, verify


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
    def __init__(self, signing_key=None, path=None):
        self.signing_key = signing_key or KeyPair()
        self.public_key = self.signing_key.public_hex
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
        canonical(data)  # reject data that cannot be represented in the ledger
        with self._lock:
            prev = self.blocks[-1]["hash"] if self.blocks else "0" * 64
            idx = len(self.blocks)
            ts = time.time()
            digest = _hash(idx, ts, data, prev)
            block = {"index": idx, "ts": ts, "data": data, "prev": prev,
                     "hash": digest, "sig": self.signing_key.sign(digest, "T-ledger-v1")}
            if self.path is not None:
                with self.path.open("ab") as stream:
                    stream.write(canonical(block) + b"\n")
                    stream.flush()
                    os.fsync(stream.fileno())
            self.blocks.append(block)

    def update_block_data(self, index, data):
        """Update an in-progress aggregate entry and re-sign its chain suffix."""
        canonical(data)
        with self._lock:
            updated = [dict(block) for block in self.blocks]
            updated[index]["data"] = data
            for i in range(index, len(updated)):
                block = updated[i]
                block["prev"] = updated[i - 1]["hash"] if i else "0" * 64
                block["hash"] = _hash(block["index"], block["ts"], block["data"], block["prev"])
                block["sig"] = self.signing_key.sign(block["hash"], "T-ledger-v1")
            if self.path is not None:
                temp_path = self.path.with_name(self.path.name + ".tmp")
                with temp_path.open("wb") as stream:
                    for block in updated:
                        stream.write(canonical(block) + b"\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp_path, self.path)
            self.blocks = updated

    def verify(self, expected_head=None, trusted_public_key=None):
        """Return None if intact, else the first broken or missing block index."""
        trusted = self.public_key if trusted_public_key is None else trusted_public_key
        prev = "0" * 64
        for i, b in enumerate(self.blocks):
            try:
                if (b["index"] != i or b["prev"] != prev
                    or b["hash"] != _hash(b["index"], b["ts"], b["data"], b["prev"])
                    or not verify(trusted, b["hash"], b["sig"], "T-ledger-v1")):
                    return i
            except Exception:
                return i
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
