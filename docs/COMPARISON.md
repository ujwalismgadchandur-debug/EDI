# Design comparison

Verify each cell against the cited specification before presenting.

These are broad design distinctions, not deployment recommendations. The exact behavior of OAuth, JWT, SPIFFE, and credential systems depends on profiles and implementation policy. This project is a demo, not a conforming implementation of those standards.

| Design | Who proves identity | Per-request signing | Scoped limits | Revocation | Replay protection | Tamper-evident audit |
|---|---|---|---|---|---|---|
| This project | Issuer-signed credential binds an agent ID to an Ed25519 public key; agent signs request fields. | Yes; every request has a context-separated Ed25519 signature. | Credential action map supports min/max constraints and a per-action call cap. | In-process credential-ID set. | Signed timestamp and nonce; per process. | Signed hash chain plus signed head anchor; storage is memory or JSONL in this demo. |
| Signed JWT with scopes | Token issuer signs claims identifying a subject/client; resource server validates the token. | A signed JWT authenticates the token. A bearer request itself is not thereby signed; sender-constrained profiles are separate. | Scope claims can express authorization; fine-grained numeric limits are application policy. | Expiry and deployment-specific revocation/introspection. | Bearer tokens can be replayed while valid unless another sender-constraining mechanism is used. | No append-only audit log is required by JWT. |
| OAuth 2.0 access token | Authorization server issues a token to a client for a resource owner/resource server context. Token may be opaque or self-contained. | Not generally; OAuth access-token use does not require each API request to carry an independent signature. | Scopes are part of the framework; resource-specific enforcement is policy. | RFC 7009 defines a revocation endpoint; propagation/validation behavior depends on deployment. | Not inherent for bearer tokens; use sender constraint or application replay controls as required. | Not provided by the authorization framework itself. |
| mTLS / SPIFFE | mTLS authenticates a TLS client certificate; SPIFFE SVIDs identify workloads using either X.509 certificates or JWTs. | mTLS authenticates the TLS connection, not each application message. A JWT-SVID is a bearer token, not a signature over each API request. | Authorization policy is layered on workload identity; the identity specifications do not define an application action/limit policy. | Certificate/SVID expiry, issuance, and trust-bundle lifecycle are handled by the deployment. | X.509-SVID over TLS is bound to the connection; JWT-SVIDs remain replayable bearer tokens, with audience and expiry limiting exposure. | No application audit chain is required by these identity specifications. |
| W3C Verifiable Credentials / DIDs | An issuer signs credential claims; DID documents can identify verification methods/controllers. | Credential/presentation proofs are possible; signing each API request is a separate protocol choice. | Claims can carry authorization data, but action/limit enforcement is application policy. | VC Data Model defines `credentialStatus` as a discovery mechanism; actual status semantics and DID method/key lifecycle depend on selected mechanisms. | The VC data model alone does not prevent replay. Data Integrity proofs can bind a proof to `domain` and a one-time `challenge`; API request replay still needs its own protocol. | The data model does not itself provide an append-only operational audit log. |

## References

- [RFC 6749: The OAuth 2.0 Authorization Framework](https://www.rfc-editor.org/rfc/rfc6749.html)
- [RFC 6750: OAuth 2.0 Bearer Token Usage](https://www.rfc-editor.org/rfc/rfc6750.html)
- [RFC 7009: OAuth 2.0 Token Revocation](https://www.rfc-editor.org/rfc/rfc7009.html)
- [RFC 8705: OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens](https://www.rfc-editor.org/rfc/rfc8705.html)
- [RFC 9068: JWT Profile for OAuth 2.0 Access Tokens](https://www.rfc-editor.org/rfc/rfc9068.html)
- [SPIFFE X.509-SVID specification](https://spiffe.io/docs/latest/spiffe-specs/x509-svid/)
- [SPIFFE JWT-SVID specification](https://spiffe.io/docs/latest/spiffe-specs/jwt-svid/)
- [W3C Verifiable Credentials Data Model v2.0](https://www.w3.org/TR/vc-data-model/)
- [W3C Verifiable Credential Data Integrity 1.0](https://www.w3.org/TR/vc-data-integrity/)
- [W3C Decentralized Identifiers (DIDs) v1.0](https://www.w3.org/TR/did-core/)
