# Changes since `476f89b~`

The table summarizes the commits shown by `git log 476f89b~..HEAD`, in chronological order, and why they were made.

| Commit | Before | After and reason |
|---|---|---|
| `476f89b` | Demo scenarios used shorter-lived credentials and did not fully distinguish attacks from harms inside a valid pass. | Added the domain, scenario, session, rate-limit, and ledger-anchor behavior required for the trusted-agent demo. |
| `a661ed4` | Ledger verification trusted the ledger object's own key and did not verify a signed exported head. | Added pinned-key verification, signed anchors, and app verification against stored key/head values. |
| `667f9db` | Replay nonce retention ended before the full timestamp freshness horizon. | Set a 60-second freshness window and retained nonces for that horizon plus a cleanup margin. |
| `f266a8f` | Request and ledger input sizes were unbounded; denial floods could grow the ledger without limit. | Added size checks, bounded ledger text, and summarized denial floods. |
| `25438eb` | Ledgers existed only in memory. | Added optional fsynced JSONL persistence and load-time signature/chain verification. |
| `3ae0144` | Rate counters were keyed only by credential, and trace did not report exhausted limits. | Keyed counters by credential/action and made trace check limits without consuming a slot. |
| `b0b0eb2` | Exception-based flow control mixed ledger failures with backend failures. | Added reservation/execution helpers, generic ledger errors, and exception class logging. |
| `12dd464` | Threat and gateway limits were not fully documented. | Documented constraint grammar, input bounds, nonce behavior, process-local state and key risks. |
| `e330c59` | Scenario numbers could be read as measured losses; demo showed only a direct edit; bytecode was tracked. | Labeled impacts as illustrative, separated hospital estimates, expanded tamper demonstrations, split scope/backend reasons, and untracked bytecode. |
| `b49f1f5` | Fresh-clone instructions used a placeholder URL and omitted the full test/demo/dashboard path. | Added pinned-dependency setup commands for Windows and Linux/macOS and ignored JSONL data. |
| `50b1ce7` | Dashboard paths had no automated smoke test. | Added AppTest coverage for domains, protection toggles, rerun, tampering and restore. |
| `d297ded` | Request consistency was checked by a finite hand-written set of cases. | Added 500 fixed-seed mutated requests with backend, trace/handle and ledger integrity assertions. |
| `6190a41` | Anchors were only exported signed heads retained in app state. | Added `MemoryAnchor` and fsynced `FileAnchor`, periodic/on-demand publishing, and anchor-object verification. |
| `4409a3e` | Benchmarks omitted the machine and persistence/anchor costs. | Added Python/OS/CPU metadata, 10,000-block append throughput, fsynced anchor timing, and persistent ledger load/verification measurements. |
| `2cdb0d8` | `ui.py` retained unused landing/banner assets and styles; the pipeline animation was slower. | Removed unused landing/banner code and CSS, gave incident/story tags distinct names, moved imports to the top, and shortened step/lane delays while preserving reduced-motion CSS. |
| Polish CI task | CI covered only Python 3.11 and ran only pytest; README benchmark numbers were from an earlier run. | Add a Python 3.11/3.12/3.14 matrix with pip caching, tests, demo and quick benchmarks; refresh `benchmarks.md` and the README result table. |

Impact amounts remain illustrative scenario assumptions, not measured losses.
