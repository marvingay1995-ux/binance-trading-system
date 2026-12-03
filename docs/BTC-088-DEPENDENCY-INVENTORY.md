# BTC-088A dependency inventory and static assessment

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
| R088A-01 | Acceptance blocker | Exact AT088 definitions unavailable; recover and reconcile all fifteen. |
| R088A-02 | Platform blocker, fail closed | No native broker or attested isolation/egress/resource/secret-stripping backend. launch/require_isolation always deny. |
| R088A-03 | Windows blocker, fail closed | Standard-library implementation has no verified restrictive DACL/directory-handle backend. Persistence denies before opening root. |
| R088A-04 | Operational blocker | Python cannot preempt stalled native/backend IO; no measured hard deadline/group cleanup guarantee. |
| R088A-05 | Regression evidence limitation | Windows baseline has 29 failures/17 errors/16 skips outside allowlist. Compare exact failure set and verify exact-head Linux CI; Windows remediation requires expanded scope. |
| R088A-06 | Review blocker | Independent security review and current vulnerability evidence incomplete. |
| R088A-07 | Deliberate restriction | Only invented in-process composition enabled. Native authentic end-to-end broker/isolated worker/quarantine orchestration disabled. |
| R088A-08 | Integrity limitation | Owner/kernel compromise defeats private files/checksum. Commit/session labels syntax-checked, not cryptographic revision attestation. |
| R088A-09 | OS failure limitation | fsync/unlink/close errors propagate; failed/unresponsive filesystems can retain partial/published artifacts. Own-inode cleanup is best effort, not an OS-failure durability guarantee. |

Operational controls verified: 0/12. Independent review incomplete.
Code-only acceptance: NO-GO pending exact acceptance evidence and independent review.
