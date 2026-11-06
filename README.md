# Trusted Identity Verification for Autonomous AI Agents

A verification gateway that sits between AI agents and real systems. Every agent has an Ed25519 key and an issuer-signed
permission credential. The gateway checks: issuer signature, revocation, expiry, request signature, action scope,
limits, replay. Every decision goes into a hash-chained (blockchain-style) ledger.

Unprotected mode mimics existing pipelines (whitelist by agent name only).

Domains: Corporate expenses, Hospital, Bank, College, Smart-city traffic. Add one by creating `domains/<name>.py` with a `SPEC`.

## Run
```
pip install -r requirements.txt
python demo.py              # CLI before/after
streamlit run app.py        # dashboard
python -m pytest            # tests
```

## Layout
- core/ : keys, credentials, ledger, gateway
- domains/ : domain specs + scenario runner
- app.py : Streamlit dashboard, demo.py : CLI
