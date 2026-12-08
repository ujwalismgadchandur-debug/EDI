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
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Adding a New Domain](#adding-a-new-domain)
- [Testing](#testing)
- [Tech Stack](#tech-stack)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

AI agents increasingly take real actions: approving expenses, accessing patient records, moving money, changing traffic signals. Most existing pipelines authorize them with a simple name whitelist, which is trivially spoofed and offers no accountability.

This project demonstrates a stronger model:

- Every agent holds an **Ed25519 key pair**.
- Every agent carries an **issuer-signed permission credential** describing exactly what it may do.
- Every request is **signed** by the agent and checked by a **gateway** before it reaches the target system.
- Every decision (allow or deny) is appended to a **hash-chained ledger** (blockchain-style), making the audit trail tamper-evident.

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

1. **Issuer signature**: the credential was signed by a trusted issuer.
2. **Revocation**: the credential has not been revoked.
3. **Expiry**: the credential is still within its validity window.
4. **Request signature**: the request was signed by the key named in the credential.
5. **Action scope**: the requested action is permitted by the credential.
6. **Limits**: the request is within configured limits (e.g. amount thresholds).
7. **Replay**: the request has not been seen before.

## Protected vs. Unprotected Mode

- **Protected mode** runs the full gateway pipeline described above.
- **Unprotected mode** mimics existing pipelines: it whitelists agents **by name only**, with no cryptographic verification.

Running the same scenarios in both modes makes the security gap visible: attacks that succeed in unprotected mode are blocked in protected mode.

## Supported Domains

| Domain | Example use |
|---|---|
| Corporate expenses | Agents approving or submitting expense claims |
| Hospital | Agents accessing or updating patient records |
| Bank | Agents initiating transfers or payments |
| College | Agents handling grades, admissions, or records |
| Smart-city traffic | Agents controlling signals or reporting incidents |

## Project Structure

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

## Getting Started

### Prerequisites

- Python 3.9+
- `pip`

### Installation

```bash
git clone <your-repo-url>
cd <repo-folder>

# optional but recommended
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

pip install -r requirements.txt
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

## Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Open a pull request

## License

Add your license here (e.g. MIT) and include a `LICENSE` file in the repository.
