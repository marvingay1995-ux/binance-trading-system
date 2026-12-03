# BTC-088A/B dependency inventory and static assessment

No new third-party dependency, manifest or workflow. Standard-library inventory:

| Component | Dependencies and purpose |
|---|---|
| Contract | dataclasses, math, re, urllib.parse: fixed serialization, limits, deadlines. |
| Resolver | dataclasses, math, ipaddress, socket; existing public_address. Native constructor dormant, tests replace it. |
| TLS | hashlib, os, ssl: internal context, trust override rejection, fixed SNI and certificate digest. All context/handshake operations doubled in tests. No API credential variable read. |
| HTTP | re; existing simulate_budget: bounded parser, byte-channel IO and retry coordinator. No proxy/redirect transport library. |
| Supervisor | dataclasses; existing gate/shutdown helpers: lifecycle protocol only, no native backend. |
| Quarantine | base64, hashlib, json, os, stat, uuid; existing invented validator: restricted POSIX temporary evidence, Windows denial. |
| Composition | hashlib, json and transport modules: invented broker/channel/worker only. |
| Transitive helpers | threading.Event, decimal.Decimal, JSON/schema/gate modules; unchanged. |
| Tests | unittest/mock, importlib, tempfile, pathlib, os; socket/ssl/process modules for guards/doubles only. |
| Existing CI | GitHub Actions checkout/setup-python, Python 3.12, unittest on ubuntu-latest; unchanged. |

Local toolchain metadata: CPython 3.12.16, MSC v.1944 AMD64;
OpenSSL 3.5.9 29 Sep 2026 (version string only). Existing CI uses moving runtime/OS
versions; no future runner/toolchain supply-chain attestation is implied.

## Static source review

Reviewed endpoint/authority injection, implicit DNS, proxy/redirect fallback,
mixed/special answers, pin expiry/rebinding, certificate verification disablement,
trust/key-log environment overrides, framing ambiguity, excessive allocation,
retry amplification, deadline resets, shutdown checks, exception/raw logging,
filesystem traversal/symlinks/overwrite, partial publication and provenance.

Fixed strings/types restrict request scope. Dial uses a vetted numeric literal;
getaddrinfo is not used. TLS context is internal with fixed SNI/system trust.
Stream buffers/counters bound allocation across retries. failure_record never
formats rejected exceptions. Directory descriptors, no-follow/exclusive creation,
owner/mode checks, fsync and no-overwrite publication protect invented quarantine;
cleanup touches only the invocation's inode. Retained checksums detect changes,
not malicious-owner or exchange authenticity. Only registered invented bytes
can enter fixture admission/persistence. Native IO helpers are implementation
details, not an authority API or a Python sandbox.

This is static review plus offline tests, not a vulnerability-feed scan,
penetration test, trust-store audit or independent review. No claim of zero
high/critical vulnerabilities in CPython, OpenSSL or GitHub Actions. A future
external stage needs current dependency/runtime/trust-store vulnerability evidence.

## Residual register

| ID | State | Limitation / corrective action |
|---|---|---|
| R088A-01 | RESOLVED by BTC-088B | Owner supplied all fifteen original acceptance definitions. Exact function/test/Git/CI crosswalk in BTC-088-IMPLEMENTATION.md replaces every unavailable-definition disposition; 14 PASS, AT088-07 PARTIAL. Resolution does not close newly found code defects or authorize operation. |
| R088A-02 | Platform blocker, fail closed | No native broker or attested isolation/egress/resource/secret-stripping backend. launch/require_isolation always deny. |
| R088A-03 | Windows blocker, fail closed | Standard-library implementation has no verified restrictive DACL/directory-handle backend. Persistence denies before opening root. |
| R088A-04 | Operational blocker | Python cannot preempt stalled native/backend IO; no measured hard deadline/group cleanup guarantee. |
| R088A-05 | Regression evidence limitation | Windows baseline has 29 failures/17 errors/16 skips outside allowlist. Compare exact failure set and verify exact-head Linux CI; Windows remediation requires expanded scope. |
| R088A-06 | Review blocker | Independent security review and current vulnerability evidence incomplete. |
| R088A-07 | Deliberate restriction | Only invented in-process composition enabled. Native authentic end-to-end broker/isolated worker/quarantine orchestration disabled. |
| R088A-08 | Integrity limitation | Owner/kernel compromise defeats private files/checksum. Commit/session labels syntax-checked, not cryptographic revision attestation. |
| R088A-09 | OS failure limitation | fsync/unlink/close errors propagate; failed/unresponsive filesystems can retain partial/published artifacts. Own-inode cleanup is best effort, not an OS-failure durability guarantee. |
| R088B-01 | Medium code defect / OPEN; code-only acceptance blocker | r1_transport_http._exchange_sequence finally-loop aborts on first close exception, leaving later channels unclosed and masking original failure. Confirmed with offline recording objects (only first close called). Separate authorized remediation must attempt all closes despite errors and add a negative regression. No runtime/test changes in B. |
| R088B-02 | Medium code defect / OPEN; code-only acceptance blocker | r1_transport_quarantine._persist_invented acquires _root before UUID generation and before try/finally. UUID exception leaks the directory descriptor. Confirmed with fake descriptor/UUID exception/close mock (zero close calls), no native IO. Separate authorized remediation must protect ownership immediately and add fault-injection regression. No runtime/test changes in B. |

## BTC-088B reconciliation status

Verified starting head aa49b78eda1cb70b7a32b041dc293adccb60c7c5; Linux baseline
671 passing tests, run 47050433272, job 144060735553. B changes only the two
authorized documentation files; no new dependency, runtime/test/configuration/
workflow change, data collection or operational test. The final exact-head
671-test CI run/job are verified after publication and returned in the completion
report; baseline evidence must not be substituted for final-head CI.

The two new findings are concrete exceptional cleanup paths, distinct from
R088A-09's unavoidable OS-failure/durability limitation. No resource was actually
opened in the B fault-injection checks. Existing 671 unit tests pass without
covering these two failures; green CI is not proof of their absence. AT088-07
therefore remains PARTIAL despite passing byte/attempt/deadline tests.

F088-03 and F088-06 remain partial for exceptional cleanup; F088-10 has these
negative coverage gaps. Other code-only findings/TP mappings retain their
documented limits. Native Linux isolation, resolver broker, hard deadlines,
Windows ACL restrictions, the full Windows baseline failures and the lack of a
current vulnerability scan/independent review are preserved, not waived.

Operational controls verified: 0/12. Independent review incomplete.
Code-only acceptance: NO-GO due to R088B-01/02; recovered acceptance definitions
are fully reconciled, not missing. Independent review remains incomplete.
