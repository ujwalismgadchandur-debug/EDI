# Algorithms

## Credential issuance

```text
issue(agent_id, agent_public_key, domain, allowed_actions, ttl):
    body = {
        credential_id: random UUID,
        agent_id, public_key: agent_public_key, domain, allowed_actions,
        issued_at: now, not_before: now, expires_at: now + ttl,
        issuer: issuer_public_key, kid: issuer_public_key
    }
    issuer_sig = Ed25519_sign(issuer_private_key,
                              "T-cred-v1" || NUL || canonical_json(body))
    return {body, issuer_sig}
```

The demonstration issues 86,400-second credentials for its agents and refreshes demo credentials that expire within 60 seconds. The explicit expired scenario uses a negative TTL.

## Request signing

```text
sign_request(agent_key, credential, action, params):
    signed_fields = {
        agent_id, credential_id, action, params,
        nonce: random UUID, ts: integer Unix time,
        aud: gateway domain,
        cred_hash: SHA256(canonical_json(credential.body))
    }
    signature = Ed25519_sign(agent_private_key,
                             "T-req-v1" || NUL || canonical_json(signed_fields))
    return signed_fields + credential + signature
```

## Gateway verification

Checks run in order. The first failure prevents later checks and backend execution.

| Order | Key | Check | Failure reason |
|---:|---|---|---|
| 1 | `shape` | Required fields and types; length, count, canonical-size and hex bounds. | `malformed request` |
| 2 | `issuer` | Credential signature validates under the configured issuer key. | `credential not signed by trusted issuer` |
| 3 | `revoked` | Credential ID is absent from the process-local revocation set. | `credential revoked` |
| 4 | `expiry` | Credential has not expired and is not more than five seconds before `not_before`. | `credential expired` or `credential not yet valid` |
| 5 | `domain` | Credential domain equals this gateway's domain. | `credential domain does not match gateway domain` |
| 6 | `sig` | Agent signature verifies and `cred_hash` matches the credential body. | `request signature does not match agent key or credential body (impersonation)` |
| 7 | `owner` | Credential agent ID and credential ID match the request. | `credential belongs to a different agent or credential id` |
| 8 | `scope` | Action is both credential-authorized and available as a backend. | `action '<name>' outside granted scope` or `backend unavailable for action '<name>'` |
| 9 | `limits` | Constraint grammar and values are valid; parameters meet min/max and reserved rate policy. | Unknown/malformed constraint, missing or invalid numeric parameter, max/min violation, invalid rate config, or `max_calls_per_minute exceeded`. |
| 10 | `replay` | Audience matches; timestamp is within 60 seconds; `(agent_id, nonce)` is unseen. | Audience mismatch, timestamp outside freshness window, or nonce reused. |

The request-size rules cap identity/action/nonce/audience strings at 128 characters, parameters at 32 entries and 4,096 canonical bytes, and `allowed_actions` at 4,096 canonical bytes. `max_calls_per_minute` must be an integer of at least one. `max_<param>` rejects negative values. The trace path reads rate state; `_reserve()` rechecks and reserves the slot atomically with nonce state.

## Reservation, write-ahead logging and execution

```text
handle(request):
    trace = run_checks_without_reserving(request)
    if first check failed:
        append denial (or count it in the flood summary)
        return denied with that check key

    under nonce lock:
        reject duplicate (agent_id, nonce)
        recheck the per-(credential_id, action) rate limit
        record nonce and rate slot

    append signed intent block                 # write-ahead record
    try backend[action](params)
    on backend exception:
        append failed outcome with exception class only
        return backend error
    append successful outcome
    return allowed
```

Ledger append failures return key `ledger` and a generic `ledger error` reason. Denial logging keeps at most 1,000 individual denial blocks per rolling 60 seconds; one signed summary entry per overflow interval accumulates the suppressed count.

## Ledger append and verification

```text
append(data):
    index = number of current blocks
    previous = last block hash, or 64 zeroes for genesis
    hash = SHA256(canonical_json([index, timestamp, data, previous]))
    signature = Ed25519_sign(ledger_key, "T-ledger-v1" || NUL || hash)
    append {index, ts, data, prev, hash, sig}
    if persistent: write one JSON line, flush and fsync
```

```text
verify(ledger, anchor, trusted_public_key):
    reject anchor unless its public_key equals trusted_public_key
        and its signature over {index, hash} verifies under T-ledger-v1
    for each block in order:
        check its index, previous hash, canonical data hash and signature
        verify block signature using trusted_public_key
    require the anchored index to exist and contain the anchored hash
    return None if valid, otherwise the first failing/missing index
```

`verify_against_anchor()` loads the latest signed head from an `Anchor`, verifies it, then passes it and the pinned key to `Ledger.verify()`. Anchors publish after the configured number of appended blocks (50 by default) and can be published on demand. `run_all()` publishes the final head before returning.
