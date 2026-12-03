# BTC-088A code-only implementation evidence

## Scope and recommendation

Starting head: 73de167b1bf867b0329059e8ea59617cde1e53b4.
Main baseline: 432cc943bc8264380fe323b8814712cd2f911f48.
Existing branch feature/btc-088-restricted-transport and draft PR #79 only.
Exactly seven runtime, three test and two documentation files changed.

Code-only acceptance: **NO-GO pending exact acceptance definitions and independent
review**. Operational controls verified: **0/12**. Independent security review:
**incomplete**. Public resolve/connect/transmit/require_isolation/launch/persist/
execute still deny unconditionally, before inspecting caller authority arguments.
No existing authorization gate or risk limit changed.

## Findings and TP reconciliation

| Finding | Implementation and evidence | TP / limits |
|---|---|---|
| F088-01 | One-shot designated-broker interface, reject mixed/special/duplicate answers, immutable versioned expiring pin, numeric AF_INET/AF_INET6 connection, fixed port, peer checks before/after TLS. | TP-002 code implemented; no native broker installed or DNS executed. Socket constructors replaced with doubles. |
| F088-02 | PROTOCOL_TLS_CLIENT, CERT_REQUIRED, hostname checking, minimum TLS 1.2, default trust, fixed SNI, HTTP/1.1 ALPN, certificate/peer checks; trust/key-log environment overrides denied. TCP/TLS share two seconds. | TP-003 dormant implementation; no real context/handshake. Doubles test certificate errors, downgrade and peer changes. |
| F088-03 | Fixed request serialization; split-delimiter incremental parser; cumulative 8192-byte header/body caps; exact 200/JSON/identity/content-length/close framing; duplicates, compression, transfer encoding, trailers, truncation and extra bytes rejected. Two attempts maximum, exact transient timeout only, retained ledger/pin. | TP-001/005 implemented. Retry coordinator takes pre-established channels and closes unused ones; no factory, redirect, proxy or DNS fallback. |
| F088-04 | Immutable isolation claim validates Linux unprivileged UID/group, empty environment, fixed resource limits and twelve required capability names. Valid claim explicitly reports enforcement false. | TP-004 fail-closed interface implemented; no native OS isolation/egress/cgroup backend or caller-claim authorization. |
| F088-05 | Finite monotonic five-second arithmetic; two-second connect/TLS/send, three-second read, cleanup reserve; shutdown/gate checks; supervisor start/wait/exit/result, group terminate/kill/wait/close including failures. | TP-006 substitute-tested. Python cannot preempt a blocking/untruthful backend; no hard deadline or native group-enforcement claim. |
| F088-06 | Registered-invented-only atomic no-overwrite bundle, private POSIX owner/mode checks, directory-relative no-follow/exclusive operations, 0600 file, fsync, hard-link publish, own-inode cleanup, bounded integrity readback and retained SHA-256. Request/peer/TLS/UTC/clock/commit/session/validation provenance. | TP-007 implemented for invented literals. Windows denies without verified DACL backend; POSIX CI tests use temporary storage. SHA is integrity relative to a retained digest, not authenticity. |
| F088-07 | Invented composition integrates request, broker/pin, TLS policy, streaming, supervisor substitute and quarantine bundle. Native numeric TCP/TLS chain separately implemented. No caller URL/context/factory/authority accepted by fixture entry. | TP-008/009 code-only integration. Native broker/OS worker/authentic quarantine orchestration remains disabled; no public execution bypass. |
| F088-08 | Import/reload guards for socket/DNS/TLS/process/file-open; public denial and hostile authority; integrated prohibited-execution guards; attempted gate grants and shutdown before broker. | TP-008/009 implemented. Python private helpers and monkeypatching are not an OS boundary. |
| F088-09 | Companion dependency inventory, static source assessment, toolchain metadata and residual findings register. | TP-010 implemented static assessment; no vulnerability-feed scan or independent review. |
| F088-10 | 73 new methods; all 598 existing methods retained. Fragmentation, cumulative caps, retry exhaustion, malformed input, certificate/downgrade/peer, worker cleanup failures, atomic publication, integrity, no-overwrite, platform denial, shutdown and gate tests. | Adversarial coverage expanded; no operational verification inferred. |

## Validation

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s tests -p 'test_btc088*.py' -v
python -m unittest discover -s tests -v
git diff --check
git diff --name-only 73de167b1bf867b0329059e8ea59617cde1e53b4
```

| Windows run | Discovered | Result |
|---|---:|---|
| Unmodified starting head | 598 | 29 failures, 17 errors, 16 existing skips; 536 successful |
| BTC-088 files after implementation | 81 | All pass: 8 preserved + 73 added |
| Complete suite after implementation | 671 | Same 29 failures, 17 errors, 16 skips; 609 successful |

All 46 failure/error identifiers match the unmodified Windows baseline exactly.
Inherited POSIX directory-fd/filesystem/process assumptions fail on Windows;
example: offline_fixture_verifier._safe_read cannot os.open its input directory,
raising INPUT_SYMLINK_OR_SPECIAL and cascading into rejection-code assertions.
These modules are outside the allowlist. No old test deleted, weakened or skipped.
New platform-conditional tests assert Windows denial (not skips) and exercise
persistence on POSIX CI. Compilation and diff whitespace checks pass.
Exact-head Linux CI evidence is recorded separately in the completion report.

Transcripts outside this repository: btc088-baseline-tests.log,
btc088a-targeted-tests.log, btc088a-full-tests.log in the task outputs directory.
Local CPython 3.12.16 / OpenSSL 3.5.9 metadata only; no TLS execution.

## Individual acceptance dispositions

The request references AT088-01 through AT088-15 without defining each item.
No definitions found in this checkout, BTC-087, PR #79 body/comments/reviews.
Prior documentation merely referenced numbers. Do not invent normative meanings.

| Item | Disposition |
|---|---|
| AT088-01 | Unverified: exact definition unavailable. |
| AT088-02 | Unverified: exact definition unavailable. |
| AT088-03 | Unverified: exact definition unavailable. |
| AT088-04 | Unverified: exact definition unavailable. |
| AT088-05 | Unverified: exact definition unavailable. |
| AT088-06 | Unverified: exact definition unavailable. |
| AT088-07 | Unverified: exact definition unavailable. |
| AT088-08 | Unverified: exact definition unavailable. |
| AT088-09 | Unverified: exact definition unavailable; explicit gate-negative tests added. |
| AT088-10 | Unverified: exact definition unavailable. |
| AT088-11 | Unverified: exact definition unavailable; previously noted import-side-effect test added. |
| AT088-12 | Unverified: exact definition unavailable. |
| AT088-13 | Unverified: exact definition unavailable. |
| AT088-14 | Unverified: exact definition unavailable. |
| AT088-15 | Unverified: exact definition unavailable. |

Next corrective action: recover frozen acceptance definitions, reconcile all
fifteen against exact-head evidence, and obtain independent code review. Native
OS/broker/deadline/ACL measurement or any actual transport needs a separately
authorized stage. This implementation grants none.

## Preserved boundaries

Inherited _check_gate checks its exact key set, program/decision and authorization
booleans; descriptive baseline fields are not all authenticated by that function.
Tests cover checked grants without changing the existing gate. Frozen historical
governance metadata is not rewritten to claim new operational verification.

No sockets, DNS, TLS, local/external transport, Binance requests, authentic market
data, secrets/account access, backtesting, paper/live trading, orders, Docker,
deployment or spending occurred. GitHub publication and existing offline CI are
the separately permitted repository operations. Existing spot-only/no-leverage/
no-futures, daily loss 2%, exposure 30%, first 20 live approvals, withdrawals
disabled and fail-closed shutdown controls received no change or execution path.
Their preservation is not operational verification.
