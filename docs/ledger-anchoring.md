# Ledger anchoring

The ledger is a locally signed hash chain. Its block signatures prove that blocks were signed by the ledger key, but a process holding that key can rewrite and re-sign a replacement chain. A verifier needs a signed head retained outside the ledger file and a separately pinned ledger public key to detect replacement or truncation before that head.

## Current anchor stores

`Anchor` defines two operations:

- `publish(signed_head)` retains a ledger's signed `{index, hash, public_key, sig}` head.
- `latest()` returns the latest retained head.

`MemoryAnchor` stores heads in the current process and is used by the dashboard and tests. It is not durable across a restart. `FileAnchor(path)` appends heads as JSON Lines and flushes/fsyncs each publication. Both are local demonstration stores. The file anchor is not independent of its host if the ledger and keys share the same disk or administrator.

The gateway can publish automatically after a configured number of appended blocks (50 by default) and on demand with `Gateway.publish_anchor()`. `run_all()` publishes its final head. `verify_against_anchor(ledger, anchor, trusted_public_key)` verifies that the anchor signature matches the pinned key and then checks the ledger chain and anchored index/hash.

## External transparency service design

The same interface could be implemented by a service that accepts signed heads over an authenticated API and retains them in an append-only transparency log or public chain. A verifier would retrieve a recent head and any required inclusion/consistency proof, then validate the proof independently of the gateway's local ledger. Publication should be authenticated, retained by an operator separate from the gateway, and bound to a pinned ledger key. The API should define availability, retention, key rotation, and recovery behavior.

This repository does not implement a chain client, smart contract, consensus protocol, external service, or inclusion/consistency proof format. `FileAnchor` is a testable local stand-in and should not be described as a blockchain.
