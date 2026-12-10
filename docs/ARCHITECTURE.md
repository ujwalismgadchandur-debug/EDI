# Architecture

## Components and request path

```mermaid
flowchart TD
    Agent[Agent key and request] --> Issuer[Issuer-signed credential]
    Agent --> Gateway[Verification gateway]
    Issuer --> Gateway
    Gateway --> S1[1 Shape]
    S1 --> S2[2 Issuer signature]
    S2 --> S3[3 Revocation]
    S3 --> S4[4 Expiry]
    S4 --> S5[5 Domain]
    S5 --> S6[6 Request signature]
    S6 --> S7[7 Owner]
    S7 --> S8[8 Action scope]
    S8 --> S9[9 Limits]
    S9 --> S10[10 Replay and freshness]
    S10 -->|passed| Reserve[Reserve nonce and rate slot]
    Reserve --> WAL[Append intent]
    WAL --> Backend[Domain backend action]
    Backend --> Outcome[Append outcome]
    S1 -. failed .-> Denied[Append denial]
    S2 -. failed .-> Denied
    S3 -. failed .-> Denied
    S4 -. failed .-> Denied
    S5 -. failed .-> Denied
    S6 -. failed .-> Denied
    S7 -. failed .-> Denied
    S8 -. failed .-> Denied
    S9 -. failed .-> Denied
    S10 -. failed .-> Denied
    WAL --> Ledger[Signed hash-chain ledger]
    Outcome --> Ledger
    Denied --> Ledger
    Ledger --> Anchor[MemoryAnchor or FileAnchor]
    TrustedKey[Trusted ledger public key] --> AnchorCheck[Anchor and chain verification]
    Anchor --> AnchorCheck
    Ledger --> AnchorCheck
```

Each failed check stops the protected request before the backend. `trace()` reports the ordered checks without reserving state; `handle()` then reserves the nonce and optional rate slot atomically before writing intent and calling the backend.

## Components

- **Agent**: owns an Ed25519 key pair. A request carries the credential ID, action, parameters, nonce, integer timestamp, audience/domain, credential-body hash, credential and request signature.
- **Issuer**: signs a credential body binding an agent ID and public key to a domain, allowed actions and limits, validity dates, issuer ID and credential ID. Revocation IDs live in the issuer process.
- **Gateway**: checks the issuer and agent proofs, policy and freshness; reserves replay/rate state; invokes a domain action; and writes decision records.
- **Backend**: a domain action callable. The gateway invokes it only after successful checks and reservation.
- **Ledger signer**: the gateway process owns an Ed25519 key that signs every block. The public key must be pinned by the verifier.
- **Anchor**: retains signed heads outside the ledger object. `MemoryAnchor` is for the demo/tests; `FileAnchor` appends JSONL and fsyncs. An anchor is not a blockchain.

## Ledger format

Each block has `index`, `ts`, `data`, `prev`, `hash`, and `sig`. `hash` is SHA-256 of the canonical JSON representation of `[index, ts, data, prev]`; `sig` signs that hash with context `T-ledger-v1`. The first block points to 64 zeroes. Later blocks point to the previous block hash.

An exported signed head contains `index`, `hash`, `public_key`, and `sig`. The signature covers `{index, hash}` with context `T-ledger-v1`. Verification checks the anchor signature and pinned public key, verifies every block signature with the pinned key, and confirms that the chain contains the anchored hash at the anchored index. Additional blocks after the anchor are accepted if the full chain remains valid; truncation before the anchored index fails.

The optional persistent ledger is JSONL and fsyncs each appended block. Reload requires the original signing key. Anchor JSONL is separate from ledger JSONL.

## Trust boundaries

| Boundary | Trust decision |
|---|---|
| Issuer → gateway | Trust the issuer public key and its signed credential claims. |
| Agent → gateway | Trust a request only when the credential-bound agent key signs its canonical fields. |
| Gateway → backend | The gateway controls which backend action is invoked and with which validated parameters. |
| Gateway → ledger | The gateway process controls the signing key and can write or re-sign blocks. |
| Ledger → anchor | The verifier trusts an anchor only after checking its signature with a separately pinned public key. |
| Process → process | Nonces, rate limits and revocation state are local to one running process. |
