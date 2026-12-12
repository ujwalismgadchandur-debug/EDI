"""Persistent storage (SQLite) so the gateway survives restarts.

Keeps three things that must not be forgotten:
  * credentials   - every pass the issuer has issued (a registry)
  * revocations   - cancelled passes (a revoked pass must stay revoked)
  * nonces        - one-time numbers already used (so replay protection survives a restart)
The tamper-evident ledger is stored separately by core/ledger.py (path=...).
Uses only the standard library. One connection, guarded by a lock.
"""
import json
import sqlite3
import threading
import time


class Store:
    def __init__(self, path=":memory:"):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(path, check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=FULL")
        with self._lock, self._db:
            self._db.executescript("""
                CREATE TABLE IF NOT EXISTS credentials(
                    credential_id TEXT PRIMARY KEY, agent_id TEXT NOT NULL, domain TEXT,
                    body TEXT NOT NULL, issuer_sig TEXT NOT NULL, issued_at REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS revocations(
                    credential_id TEXT PRIMARY KEY, revoked_at REAL NOT NULL);
                CREATE TABLE IF NOT EXISTS nonces(
                    agent_id TEXT NOT NULL, nonce TEXT NOT NULL, ts REAL NOT NULL,
                    PRIMARY KEY(agent_id, nonce));
            """)

    # credentials
    def save_credential(self, cred):
        b = cred["body"]
        with self._lock, self._db:
            self._db.execute("INSERT OR REPLACE INTO credentials VALUES(?,?,?,?,?,?)",
                             (b["credential_id"], b["agent_id"], b.get("domain"),
                              json.dumps(b, sort_keys=True), cred["issuer_sig"], b["issued_at"]))

    def get_credential(self, credential_id):
        with self._lock:
            r = self._db.execute("SELECT body, issuer_sig FROM credentials WHERE credential_id=?",
                                 (credential_id,)).fetchone()
        return {"body": json.loads(r[0]), "issuer_sig": r[1]} if r else None

    def list_credentials(self, agent_id=None):
        q, a = "SELECT credential_id, agent_id, domain, issued_at FROM credentials", ()
        if agent_id:
            q, a = q + " WHERE agent_id=?", (agent_id,)
        with self._lock:
            return self._db.execute(q + " ORDER BY issued_at", a).fetchall()

    # revocations
    def revoke(self, credential_id):
        with self._lock, self._db:
            self._db.execute("INSERT OR IGNORE INTO revocations VALUES(?,?)", (credential_id, time.time()))

    def is_revoked(self, credential_id):
        with self._lock:
            return self._db.execute("SELECT 1 FROM revocations WHERE credential_id=?",
                                    (credential_id,)).fetchone() is not None

    def revoked_ids(self):
        with self._lock:
            return {r[0] for r in self._db.execute("SELECT credential_id FROM revocations")}

    # nonces
    def use_nonce(self, agent_id, nonce, ts=None):
        """Atomically record a nonce. True if it was new, False if already used (replay)."""
        with self._lock, self._db:
            cur = self._db.execute("INSERT OR IGNORE INTO nonces VALUES(?,?,?)",
                                   (agent_id, nonce, ts if ts is not None else time.time()))
            return cur.rowcount == 1

    def nonce_seen(self, agent_id, nonce):
        with self._lock:
            return self._db.execute("SELECT 1 FROM nonces WHERE agent_id=? AND nonce=?",
                                    (agent_id, nonce)).fetchone() is not None

    def prune_nonces(self, older_than_seconds):
        with self._lock, self._db:
            self._db.execute("DELETE FROM nonces WHERE ts < ?", (time.time() - older_than_seconds,))

    def close(self):
        with self._lock:
            self._db.close()
