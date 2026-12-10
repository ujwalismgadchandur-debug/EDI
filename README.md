# Trusted Identity Verification for Autonomous AI Agents

A verification gateway that sits between autonomous AI agents and the real systems they act on. Instead of trusting an agent because of its name, the gateway verifies **who the agent is**, **who vouched for it**, and **what it is allowed to do**, and records every decision in a tamper-evident ledger.

---

## Table of Contents

- [Overview](#overview)
- [The Problem](#the-problem)
- [How It Works](#how-it-works)
- [Verification Checks](#verification-checks)
- [Protected vs. Unprotected Mode](#protected-vs-unprotected-mode)
- [Supported Domains](#supported-domains)
- [Project Structure](#project-structure)
- [Documentation](#documentation)
- [Results](#results)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Adding a New Domain](#adding-a-new-domain)
- [Testing](#testing)
- [Tech Stack](#tech-stack)
  
---

## Overview

AI agents increasingly take real actions: approving expenses, accessing patient records, moving money, changing traffic signals. Most existing pipelines authorize them with a simple name whitelist, which is trivially spoofed and offers no accountability.

This project demonstrates a stronger model:

- Every agent holds an **Ed25519 key pair**.
- Every agent carries an **issuer-signed permission credential** describing exactly what it may do.
- Every request is **signed** by the agent and checked by a **gateway** before it reaches the target system.
- Every decision (allow or deny) is appended to a **tamper-evident, signed, hash-chained ledger**.

## The Problem

| Weakness of name-based whitelists | How this project addresses it |
|---|---|
| Anyone can claim an agent's name | Requests must be signed with the agent's private key |
| No scoping of permissions | Credentials define allowed actions and limits |
| No way to revoke access | Credentials are checked against a revocation list |
| Captured requests can be reused | Replay protection rejects duplicate requests |
| Logs can be edited after the fact | Hash-chained ledger exposes tampering |

## How It Works

```
 ┌──────────┐   signed request +    ┌───────────────────┐     allowed      ┌────────────────┐
 │ AI Agent │ ────────────────────► │  Verification     │ ───────────────► │  Target System │
 │ (Ed25519 │      credential       │  Gateway          │                  │  (domain)      │
 │   key)   │                       │                   │ ──┐ denied       └────────────────┘
 └──────────┘                       └─────────┬─────────┘   │
                                              │             ▼
                                              ▼        request rejected
                                     ┌─────────────────┐
                                     │ Hash-chained    │
                                     │ Ledger          │
                                     └─────────────────┘
```

1. An **issuer** signs a credential binding an agent's public key to a set of permissions, limits, and an expiry.
2. The **agent** signs each request with its private key and attaches its credential.
3. The **gateway** runs all verification checks.
4. The outcome, allowed or denied, with the reason, is appended to the **ledger**.

## Verification Checks

For every request the gateway verifies:

1. **Shape**: required request and credential fields have valid types.
2. **Issuer signature**: the credential was signed by a trusted issuer.
3. **Revocation**: the credential has not been revoked.
4. **Expiry**: the credential is within its validity window, including the not-before time.
5. **Domain**: the credential and request audience match this gateway.
6. **Request signature**: the request and credential hash were signed by the key named in the credential.
7. **Owner**: the credential belongs to the requesting agent.
8. **Action scope**: the requested action is permitted by the credential and an action backend exists.
9. **Limits**: the request is within configured limits (e.g. amount thresholds).
10. **Replay and freshness**: the nonce is new and the signed timestamp is within 60 seconds.

## Protected vs. Unprotected Mode

- **Protected mode** runs the full gateway pipeline described above.
- **Unprotected mode** mimics existing pipelines: it whitelists agents **by name only**, with no cryptographic verification.

Running the same scenarios in both modes makes the security gap visible. The dashboard also shows misuse inside an agent's valid scope and stolen private keys as losses the gateway cannot stop.

## Supported Domains

| Domain | Example use |
|---|---|
| Corporate expenses | Agents approving or submitting expense claims |
| Hospital | Agents accessing or updating patient records |
| Bank | Agents initiating transfers or payments |
| College | Agents handling grades, admissions, or records |
| Smart-city traffic | Agents controlling signals or reporting incidents |

## Project Structure

Key project files include `incidents.py`, `story.py`, `ui.py`, `tests/`, `.github/workflows/`, and `scripts/` alongside the core gateway and domain specs.

```
.
├── core/             # Keys, credentials, ledger, gateway
├── domains/          # Domain specs + scenario runner
├── app.py            # Streamlit dashboard
├── demo.py           # CLI before/after demo
├── requirements.txt
└── tests/            # Test suite (run with pytest)
```

| Path | Responsibility |
|---|---|
| `core/` | Cryptographic keys, credential issuance/validation, the hash-chained ledger, and the verification gateway |
| `domains/` | One module per domain, each exposing a `SPEC`, plus the scenario runner |
| `app.py` | Interactive Streamlit dashboard |
| `demo.py` | Command-line demo comparing unprotected vs. protected behavior |
| `incidents.py`, `story.py`, `ui.py` | Incident mappings, narrative, and dashboard components |
| `tests/`, `.github/` | Security tests and continuous integration |
| `scripts/benchmark.py` | Latency, throughput, and ledger verification benchmark |

## Documentation

- [Architecture and trust boundaries](docs/ARCHITECTURE.md)
- [Algorithms and verification steps](docs/ALGORITHM.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Design comparison](docs/COMPARISON.md)
- [Changes since the baseline](docs/CHANGES.md)
- [Ledger anchoring](docs/ledger-anchoring.md)
- [Benchmark report](benchmarks.md)

## Results

The current benchmark snapshot reports the following local measurements. See [benchmarks.md](benchmarks.md) for the environment and methodology; these are not performance guarantees.

| Measurement | Result |
|---|---:|
| Protected gateway median latency | 0.351 ms/request |
| Protected gateway p95 latency | 0.500 ms/request |
| Protected gateway throughput | 2,720.2 requests/second |
| Naive gateway median latency | 0.012 ms/request |
| Ledger verification, 10,000 blocks | 954.280 ms |
| Ledger append throughput | 24,403.7 blocks/second |
| File anchor median publish | 0.535 ms |
| Persistent ledger load and constructor verification, 10,000 blocks | 1,020.857 ms |
| Persistent ledger standalone verification, 10,000 blocks | 997.442 ms |

Scenario impact figures shown in the dashboard and CLI are **illustrative assumptions**, not measured financial losses. Hospital harm/fine estimates are reported separately and are not combined with monetary totals.

## Threat Model

| Category | Coverage or assumption |
|---|---|
| Defended | Forged credentials, request impersonation, out-of-scope actions, invalid limits, stale or replayed requests, revoked passes, and edits to signed ledger blocks |
| Not defended | A genuine agent misusing an allowed action, a stolen agent private key, compromised issuer keys, or harmful behavior fully within granted permissions |
| Key theft | Agent, issuer, and ledger signing keys remain secret; stolen signing keys can impersonate their owners or replace a ledger chain |
| Ledger signing key | The ledger signing key lives in the gateway process. An attacker who steals it can re-sign a replacement chain; anchoring and a pinned public key are the only mitigation provided here |
| Decision details | Reason strings reveal which check failed |
| Issuer compromise | The issuer's public key is trusted; compromise of its signing key permits forged credentials |
| Revocation distribution | Revocation state is checked in-process and is not synchronized across separate gateway instances |
| Clock skew | Requests allow a 60-second freshness window; credentials allow 5 seconds before `not_before` |
| Process-local state | Rate limits and replay nonces are per process; both reset when the gateway process restarts and are not shared across instances |
| Persistent ledger restart | Reloading a JSONL ledger requires the same signing key; starting with a new random key fails verification. The signing key must be persisted and protected separately |

## Limitations

This demonstration does not distribute keys, credentials, or revocation updates across machines. Its in-memory nonce and revocation state is suitable for a prototype, not a multi-instance production deployment. The ledger defaults to in-memory storage; optional JSONL persistence requires the original signing key to reload and verify the file. Restarting without that key fails verification, so deployments must persist and protect the key separately. The ledger can detect edits when its signing key and a published head remain trusted; an attacker controlling both the process and signing key can create a replacement chain. The gateway enforces declared permissions but cannot judge intent or stop misuse inside those permissions. Scenario impact values are illustrative assumptions, not observed losses; hospital harm or fine estimates are reported separately from monetary totals.

## Getting Started

### Prerequisites

- Python 3.11+
- `pip`

### Installation

```bash
git clone https://github.com/ujwalismgadchandur-debug/EDI.git
cd EDI
```

Create and install into a virtual environment. Run the commands for your shell.

**Windows PowerShell:**

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe demo.py
.venv\Scripts\streamlit.exe run app.py
```

**Linux or macOS:**

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python demo.py
.venv/bin/streamlit run app.py
```

## Usage

### CLI demo (before/after comparison)

```bash
python demo.py
```

Runs the domain scenarios first against the unprotected pipeline, then against the protected gateway, so you can compare outcomes.

### Streamlit dashboard

```bash
streamlit run app.py
```

Opens an interactive dashboard to explore domains, run scenarios, and inspect the ledger.

## Adding a New Domain

1. Create a new file: `domains/<name>.py`.
2. Define a `SPEC` object in it describing the domain (agents, actions, limits, and scenarios).
3. The domain is picked up automatically by the scenario runner and dashboard.

Use any existing file in `domains/` as a template.

## Testing

```bash
python -m pytest
```

## Tech Stack

- **Python**
- **Ed25519** signatures for agent and issuer identity
- **Hash-chained ledger** for tamper-evident auditing
- **Streamlit** for the dashboard
- **pytest** for testing

