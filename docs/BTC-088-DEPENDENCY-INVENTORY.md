# BTC-088A/B/C dependency inventory and static assessment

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
| Tests | unittest/mock, importlib, tempfile, pathlib, os, types.SimpleNamespace; socket/ssl/process modules for guards/doubles only. |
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
| R088A-01 | RESOLVED by BTC-088B | Owner recovered all fifteen definitions; C crosswalk records all fifteen offline properties PASS, with operational limitations retained. This does not grant operation or independent security approval. |
| R088A-02 | Platform blocker, fail closed | No native broker or attested isolation/egress/resource/secret-stripping backend. launch/require_isolation always deny. |
| R088A-03 | Windows blocker, fail closed | Standard-library implementation has no verified restrictive DACL/directory-handle backend. Persistence denies before opening root. |
| R088A-04 | Operational blocker | Python cannot preempt stalled native/backend IO; no measured hard deadline/group cleanup guarantee. |
| R088A-05 | Regression evidence limitation | Windows baseline has 29 failures/17 errors/16 skips outside allowlist. Compare exact failure set and verify exact-head Linux CI; Windows remediation requires expanded scope. |
| R088A-06 | Review blocker | Independent security review and current vulnerability evidence incomplete. |
| R088A-07 | Deliberate restriction | Only invented in-process composition enabled. Native authentic end-to-end broker/isolated worker/quarantine orchestration disabled. |
| R088A-08 | Integrity limitation | Owner/kernel compromise defeats private files/checksum. Commit/session labels syntax-checked, not cryptographic revision attestation. |
| R088A-09 | OS failure limitation | fsync/unlink/close errors propagate; failed/unresponsive filesystems can retain partial/published artifacts. Own-inode cleanup is best effort, not an OS-failure durability guarantee. |
| R088B-01 | RESOLVED in C, code-only | HTTP IO and close ownership separated. Every accepted channel receives one close attempt even after BaseException; primary failure/evidence retained, timeout cleanup failure prevents retry, successful IO cannot hide failed cleanup. EC close/no-retry/sanitization regressions and explicit control-flow review support resolution, not merely green CI. Native close guarantees unverified. |
| R088B-02 | RESOLVED in C, code-only | Directory ownership immediately protected by outer finally across UUID/name/setup/publication. Exact-once close assertions cover faults and success; atomic no-overwrite/inode-safe block retained. Windows still denies. No unsafe retry after OS close error. |

## BTC-088C remediation evidence and residual limits

Required starting head f256e3a9ade43d4243832e70b9a19cd313d49e1a verified locally
and on existing draft PR #79. Baseline Linux run 47056257151 / job 144080266200:
671 pass. Only the five C-authorized files change; no dependency, configuration,
workflow, existing gate or risk-limit change. Original 671 test methods retained;
19 new methods produce 690 total, including 100 BTC-088 target methods passing
on Windows. Exact-head Linux C2 evidence is verified after publication and
returned with the final SHA/run/job IDs in the completion report.

F088-03 exceptional HTTP cleanup and F088-06 early descriptor ownership are
remediated by inspected control-flow changes. F088-10 now has both missing
negative regressions plus positive/exact-once/no-retry/evidence tests. AT088-07
is PASS for offline resource policy and cleanup. Full method/evidence crosswalk
is in BTC-088-IMPLEMENTATION.md.

HTTP cleanup retains only at most two fixed index/code records, never secondary
exception text/objects. Primary failures retain identity where possible, otherwise
explicit cause; timeout plus cleanup failure becomes non-retryable. A successful
close API acknowledgment is not independent proof of native resource release.
Blocking/untruthful backends and OS close/fsync/unlink failures remain R088A-04/09;
cleanup cannot preempt them or promise physical closure/durability. Descriptor
close is attempted once to avoid unsafe reuse after an uncertain failure.

Native Linux isolation, broker implementation, hard-deadline uncertainty, Windows
ACL restrictions, the inherited Windows baseline failures, vulnerability evidence
and independent security review remain open. No critical/high-clearance or
operational-security claim is made. All public external entry points still deny;
no runtime authority/trading limits changed or prohibited operation executed.

Operational controls verified: 0/12. Independent security review: incomplete.
Code-only recommendation: GO for the two C remediations conditional on verified
exact-head 690-test Linux CI, not operational approval. Native/external execution
remains NO-GO and requires separately authorized work and review.
