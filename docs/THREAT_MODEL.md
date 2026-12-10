# Threat model

The gateway protects a backend from requests that fail identity, credential, scope, limit, freshness or replay checks. It assumes the issuer key, agent keys, trusted ledger key, gateway process and configured backend are trustworthy unless a row below says otherwise.

| Attacker capability or condition | Example scenario | Check or control | Residual risk |
|---|---|---|---|
| Forge a credential | Self-issued permission pass | Issuer signature (`issuer`) | Compromise of the issuer key defeats this check. |
| Impersonate an agent without its key | Spoofed transfer or approval | Agent request signature and credential hash (`sig`) | A stolen agent key can sign requests. |
| Use a valid credential outside its actions | Agent calls a different backend action | Scope (`scope`) | A backend bug or incorrect policy definition can still cause harm. |
| Exceed a declared numeric limit | Transfer above the pass maximum | Limits (`limits`) | The gateway enforces only declared constraints and currently supported parameter grammar. |
| Replay a captured request | Send a previously accepted nonce again | Freshness and nonce checks (`replay`) | Nonces are process-local and disappear on restart; state is not shared across processes. |
| Use a revoked credential | Continue using a pass after issuer revocation | In-process revocation lookup (`revoked`) | Revocation is local to the process; other instances may not learn it. |
| Steal an agent key | Sign as the real agent | No check distinguishes the attacker from the key owner; scope and limits still apply. | The gateway does not stop in-scope misuse. The pass can cap damage only where limits are defined. |
| Trick an agent into an allowed action | Prompt injection produces a valid, in-scope transfer | None; request is cryptographically genuine and policy-compliant. | Intent is not evaluated. |
| Compromise the issuer key | Sign malicious credentials | No gateway-side mitigation for a trusted issuer key compromise | Attacker can mint credentials accepted as issuer-signed. |
| Steal the gateway ledger key | Re-sign a replacement chain | External anchor plus pinned key detects a chain that does not match the retained head | Attacker with the signing key can re-sign blocks; mitigation depends on an independently protected anchor and pinned key. |
| Access a disk containing both ledger and signing key | Rewrite JSONL and re-sign the chain | Anchor/key held separately can detect replacement | If ledger and signing key share the disk, disk access may allow re-signing; persist and protect the key separately. |
| Exploit reason detail | Probe requests to learn which condition failed | No concealment; reasons are returned for the demo/dashboard | Reason strings reveal which check failed and can aid probing. |
| Send requests across processes | Distribute load among gateway instances | Per-process nonce and rate-limit state | Limits and nonces are not global; deployments need shared coordination. |
| Exploit clock drift | Request timestamp differs from gateway time | Request freshness window is 60 seconds; credentials allow five seconds of not-before skew | Larger clock errors can reject valid requests or expand replay opportunity within the freshness window. |

Scenario impact values are illustrative assumptions. Hospital harm/fine estimates are not combined with monetary totals. `FileAnchor` is a local stand-in; it is not an independently operated transparency service.
