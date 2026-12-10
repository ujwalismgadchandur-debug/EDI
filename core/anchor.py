"""Anchor stores for externally retaining signed ledger heads."""
import json
import os
import threading
from abc import ABC, abstractmethod
from pathlib import Path

from .ledger import verify_anchor


class Anchor(ABC):
    """Storage interface for signed ledger heads."""

    @abstractmethod
    def publish(self, signed_head: dict) -> None:
        """Persist one signed ledger head."""

    @abstractmethod
    def latest(self) -> dict | None:
        """Return the latest signed ledger head, if any."""


class MemoryAnchor(Anchor):
    """In-memory anchor for tests and the dashboard demonstration."""

    def __init__(self):
        self._heads = []
        self._lock = threading.Lock()

    def publish(self, signed_head: dict) -> None:
        with self._lock:
            self._heads.append(dict(signed_head))

    def latest(self) -> dict | None:
        with self._lock:
            return dict(self._heads[-1]) if self._heads else None


class FileAnchor(Anchor):
    """Append signed heads as JSONL, flushing each entry to disk."""

    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def publish(self, signed_head: dict) -> None:
        line = json.dumps(signed_head, sort_keys=True, separators=(",", ":"), allow_nan=False)
        with self._lock, self.path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def latest(self) -> dict | None:
        with self._lock:
            if not self.path.exists():
                return None
            lines = self.path.read_text(encoding="utf-8").splitlines()
        return json.loads(lines[-1]) if lines else None


def verify_against_anchor(ledger, anchor: Anchor, trusted_public_key: str):
    """Verify the stored head signature and the ledger chain against it.

    Returns ``None`` for a valid chain, otherwise the first broken/missing index.
    """
    signed_head = anchor.latest()
    if not verify_anchor(signed_head, trusted_public_key):
        return 0
    return ledger.verify(expected_head=signed_head, trusted_public_key=trusted_public_key)
"""Anchor stores for externally retaining signed ledger heads."""
import json
import os
import threading
from abc import ABC, abstractmethod
from pathlib import Path

from .ledger import verify_anchor


class Anchor(ABC):
    """Storage interface for signed ledger heads."""

    @abstractmethod
    def publish(self, signed_head: dict) -> None:
        """Persist one signed ledger head."""

    @abstractmethod
    def latest(self) -> dict | None:
        """Return the latest signed ledger head, if any."""


class MemoryAnchor(Anchor):
    """In-memory anchor for tests and the dashboard demonstration."""

    def __init__(self):
        self._heads = []
        self._lock = threading.Lock()

    def publish(self, signed_head: dict) -> None:
        with self._lock:
            self._heads.append(dict(signed_head))

    def latest(self) -> dict | None:
        with self._lock:
            return dict(self._heads[-1]) if self._heads else None


class FileAnchor(Anchor):
    """Append signed heads as JSONL, flushing each entry to disk."""

    def __init__(self, path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def publish(self, signed_head: dict) -> None:
        line = json.dumps(signed_head, sort_keys=True, separators=(",", ":"), allow_nan=False)
        with self._lock, self.path.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(line + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def latest(self) -> dict | None:
        with self._lock:
            if not self.path.exists():
                return None
            lines = self.path.read_text(encoding="utf-8").splitlines()
        return json.loads(lines[-1]) if lines else None


def verify_against_anchor(ledger, anchor: Anchor, trusted_public_key: str):
    """Verify the stored head signature and the ledger chain against it.

    Returns ``None`` for a valid chain, otherwise the first broken/missing index.
    """
    signed_head = anchor.latest()
    if not verify_anchor(signed_head, trusted_public_key):
        return 0
    return ledger.verify(expected_head=signed_head, trusted_public_key=trusted_public_key)