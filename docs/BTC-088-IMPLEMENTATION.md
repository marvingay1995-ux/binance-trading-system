# BTC-088A/B code-only implementation and acceptance evidence

## Scope and recommendation

Starting head: 73de167b1bf867b0329059e8ea59617cde1e53b4.
Main baseline: 432cc943bc8264380fe323b8814712cd2f911f48.
Existing branch feature/btc-088-restricted-transport and draft PR #79 only.
Exactly seven runtime, three test and two documentation files changed.

BTC-088B verified starting head: aa49b78eda1cb70b7a32b041dc293adccb60c7c5.
The owner recovered the original AT088 definitions in the BTC-088B authorization.
Only this document and BTC-088-DEPENDENCY-INVENTORY.md change in BTC-088B;
runtime, tests, dependencies, configuration and workflows remain unchanged.

Code-only acceptance: **NO-GO due to confirmed exceptional resource-cleanup
defects R088B-01/02**. The missing-definition blocker is resolved, not deferred.
Operational controls verified: **0/12**. Independent security review:
**incomplete**. Public resolve/connect/transmit/require_isolation/launch/persist/
execute still deny unconditionally, before inspecting caller authority arguments.
No existing authorization gate or risk limit changed.

## Findings and TP reconciliation

| Finding | Implementation and evidence | TP / limits |
|---|---|---|
| F088-01 | One-shot designated-broker interface, reject mixed/special/duplicate answers, immutable versioned expiring pin, numeric AF_INET/AF_INET6 connection, fixed port, peer checks before/after TLS. | TP-002 code implemented; no native broker installed or DNS executed. Socket constructors replaced with doubles. |
| F088-02 | PROTOCOL_TLS_CLIENT, CERT_REQUIRED, hostname checking, minimum TLS 1.2, default trust, fixed SNI, HTTP/1.1 ALPN, certificate/peer checks; trust/key-log environment overrides denied. TCP/TLS share two seconds. | TP-003 dormant implementation; no real context/handshake. Doubles test certificate errors, downgrade and peer changes. |
| F088-03 | Fixed request serialization; split-delimiter incremental parser; cumulative 8192-byte header/body caps; exact 200/JSON/identity/content-length/close framing; duplicates, compression, transfer encoding, trailers, truncation and extra bytes rejected. Two attempts maximum, exact transient timeout only, retained ledger/pin. | TP-001/005 policy/parser evidence passes. PARTIAL cleanup: _exchange_sequence stops closing remaining channels if an earlier close raises (R088B-01). No factory, redirect, proxy or DNS fallback. |
| F088-04 | Immutable isolation claim validates Linux unprivileged UID/group, empty environment, fixed resource limits and twelve required capability names. Valid claim explicitly reports enforcement false. | TP-004 fail-closed interface implemented; no native OS isolation/egress/cgroup backend or caller-claim authorization. |
| F088-05 | Finite monotonic five-second arithmetic; two-second connect/TLS/send, three-second read, cleanup reserve; shutdown/gate checks; supervisor start/wait/exit/result, group terminate/kill/wait/close including failures. | TP-006 substitute-tested. Python cannot preempt a blocking/untruthful backend; no hard deadline or native group-enforcement claim. |
| F088-06 | Registered-invented-only atomic no-overwrite bundle, private POSIX owner/mode checks, directory-relative no-follow/exclusive operations, 0600 file, fsync, hard-link publish, own-inode cleanup, bounded integrity readback and retained SHA-256. Request/peer/TLS/UTC/clock/commit/session/validation provenance. | TP-007 integrity/provenance evidence passes; PARTIAL failure cleanup: UUID failure after _root leaks the acquired directory descriptor (R088B-02). Windows denies without verified DACL backend; POSIX CI tests use temporary storage. SHA is integrity, not authenticity. |
| F088-07 | Invented composition integrates request, broker/pin, TLS policy, streaming, supervisor substitute and quarantine bundle. Native numeric TCP/TLS chain separately implemented. No caller URL/context/factory/authority accepted by fixture entry. | TP-008/009 code-only integration. Native broker/OS worker/authentic quarantine orchestration remains disabled; no public execution bypass. |
| F088-08 | Import/reload guards for socket/DNS/TLS/process/file-open; public denial and hostile authority; integrated prohibited-execution guards; attempted gate grants and shutdown before broker. | TP-008/009 implemented. Python private helpers and monkeypatching are not an OS boundary. |
| F088-09 | Companion dependency inventory, static source assessment, toolchain metadata and residual findings register. | TP-010 implemented static assessment; no vulnerability-feed scan or independent review. |
| F088-10 | 73 new methods; all 598 existing methods retained. Fragmentation, cumulative caps, retry exhaustion, malformed input, certificate/downgrade/peer, worker cleanup failures, atomic publication, integrity, no-overwrite, platform denial, shutdown and gate tests. | Coverage present but incomplete: the existing 671 tests do not cover R088B-01/02. BTC-088B reproductions are ad-hoc offline checks, not added unit tests. |

## Validation

### TP-001 through TP-010 disposition

| TP | Code-only reconciliation | Evidence / operational boundary |
|---|---|---|
| TP-001 | Fixed scope implemented. | C.build/fixed_spec/serialize and inherited request; AT088-02. No production destination override. |
| TP-002 | Resolver/pin/peer policy implemented with substitutes. | R.validate_answers/RestrictedResolver.lookup/ResolutionPin.validate/verify_peer; AT088-03/04. Designated native broker absent. |
| TP-003 | Dormant verification/context/SNI policy implemented. | T.validate_policy/_build_context/_wrap_verified/_connect_pinned; AT088-05. No real trust-store or TLS verification executed. |
| TP-004 | Fail-closed interface only; native enforcement unavailable. | S.validate_capabilities/require_isolation/launch; AT088-08. Declared capabilities do not prove OS filesystem/CPU/memory/process/egress/secret isolation. |
| TP-005 | Streaming/framing/cumulative caps and retry policy implemented; exceptional closure incomplete. | H.IncrementalResponse/_exchange/_exchange_sequence, C.ByteBudget/retry_allowed; AT088-06/07; R088B-01. |
| TP-006 | Offline deadline/lifecycle model implemented, not a hard-deadline guarantee. | C.Deadline, S._supervise/_cleanup; LP.test_worker_success_closes, test_stuck_group_escalates, test_terminate_exception_still_kills, test_unkillable_group_rejected and AT088-07/09 (C0/C1). Cleanup resource gaps R088B-01/02 remain. |
| TP-007 | Invented validation/integrity/provenance implemented; exceptional acquisition cleanup incomplete. | Q.report/_bundle/_persist_invented/_verify_invented and inherited review_invented/_validate_structure; AT088-10; C.failure_record with CA.test_sanitized_failure_metadata. R088B-02 and Windows ACL restriction open. Authentic admission/ingestion disabled. |
| TP-008 | Existing authority and shutdown boundaries preserved. | G._check_gate, S._check, X.execute/review_fixture; AT088-09/12/15. Future commit/config/scope/expiry/single-use authorization is not installed or granted; its absence cannot be bypassed through a caller claim. |
| TP-009 | Invented-only harness and fixed production scope retained. | D.test_imports_have_no_execution_side_effects, test_integrated_review_has_no_transport_or_process_execution, test_no_factory_or_destination_override; AT088-02/11. No local endpoint or test trust root executed. |
| TP-010 | Inventory/static review documented; external-stage vulnerability gate unresolved. | AT088-14 and companion residual register. No current vulnerability-feed scan or independent review; no high/critical-clearance claim. |

Source/test aliases and C0/C1 are defined below. This table reconciles scope;
it does not promote any TP to operationally verified status.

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
Verified BTC-088A Linux baseline C0: [run 47050433272](https://github.com/marvingay1995-ux/binance-trading-system/actions/runs/47050433272),
job 144060735553, exact head aa49b78eda1cb70b7a32b041dc293adccb60c7c5:
671 tests in 1.819s, OK, no skips/errors. BTC-088B exact-new-head CI (C1)
is verified after documentation publication and identified in the completion
report. A commit cannot embed its own final hash; C0 is historical evidence,
not a claim that the subsequent documentation commit already passed CI.

Transcripts outside this repository: btc088-baseline-tests.log,
btc088a-targeted-tests.log, btc088a-full-tests.log in the task outputs directory.
Local CPython 3.12.16 / OpenSSL 3.5.9 metadata only; no TLS execution.

## Recovered owner acceptance definitions and exact evidence

Source of definitions: the owner's BTC-088B Acceptance Evidence Reconciliation
instruction, explicitly recovered from the original BTC-088 contract. This
supersedes the earlier unavailable-definition dispositions. PASS below means
only the stated offline code/documentation property. PARTIAL is not a pass.

Source aliases (all paths repository relative): C = btc_engine/r1_transport_contract.py;
R = btc_engine/r1_transport_resolver.py; T = btc_engine/r1_transport_tls.py;
H = btc_engine/r1_transport_http.py; S = btc_engine/r1_transport_supervisor.py;
Q = btc_engine/r1_transport_quarantine.py; X = btc_engine/r1_restricted_transport.py;
G = btc_engine/r1_integrated_offline_boundary.py.

Exact test class aliases: CA = tests/test_btc088_transport_contract.py::BTC088ContractAdversarial;
BC = that file's BTC088Contract; B = tests/test_btc088_transport_boundaries.py::BTC088Boundaries;
SA = that file's BTC088StreamAdversarial; LP = that file's BTC088LifecycleAndPersistence;
D = tests/test_btc088_execution_denial.py::BTC088Denial.
Every named test below is present and passes in C0's job log; C1 must retain the
same 671 tests. Static Git/documentation checks are identified separately and
are not falsely attributed to a unit test or to CI.

| AT | Recovered requirement | Disposition and exact source | Exact test / other evidence |
|---|---|---|---|
| AT088-01 | Preserve all 590 original baseline tests and all subsequent regression tests. | PASS. No runtime function applies; original test-method AST preservation checked against main 432cc943bc8264380fe323b8814712cd2f911f48, plus no test-file changes in B. | AST check found all 590 original methods unchanged. A preserved the eight BTC-088 precursor methods (598) and added 73 (671). C0: all 671 pass. B adds/removes/edits zero tests; C1 verifies 671. |
| AT088-02 | Fixed request parameters cannot be overridden. | PASS. C.build/fixed_spec/serialize, inherited r1_disabled_market_adapter.request, X.review_fixture. | CA.test_fixed_serialization, test_request_scope_mutations, test_query_mutations; D.test_no_factory_or_destination_override (C0/C1). Only legitimate selected interval and bounded clock inputs vary. |
| AT088-03 | Reject invalid and mixed DNS answers using offline substitutes. | PASS. R.vetted/validate_answers/RestrictedResolver.lookup/ResolutionPin.validate. | CA.test_all_mixed_answers_rejected, test_answer_cardinality_duplicates, test_single_resolution_no_rebinding, test_pin_expiry_and_policy (C0/C1). No actual DNS request. |
| AT088-04 | Reject simulated peer mismatches. | PASS. R.pin/verify_peer/_connect_numeric; T._wrap_verified. | BC.test_peer; CA.test_connect_peer_mismatch_closes, test_tls_rebinding_closes (C0/C1). Socket/TLS objects are doubles. |
| AT088-05 | Reject insecure TLS configurations. | PASS for offline policy. T.validate_policy/_build_context/_wrap_verified/_connect_pinned. | BC.test_tls; CA.test_context_configuration_without_tls, test_trust_override_denied_before_context, test_invalid_certificate_closes, test_negotiated_downgrade_closes, test_handshake_sni_and_peer (C0/C1). Actual trust/chain behavior unverified. |
| AT088-06 | Reject malformed HTTP framing. | PASS. H.IncrementalResponse._feed/_parse_headers/finish, H.parse. | B.test_framing; SA.test_duplicate_case_and_ambiguous_lengths, test_framing_alternatives_rejected, test_unacceptable_status_never_retryable, test_incomplete_headers, test_every_fragment_boundary (C0/C1). |
| AT088-07 | Enforce cumulative resource limits offline. | PARTIAL. C.ByteBudget.begin_attempt/add/_validate, Deadline.begin/remaining, retry_allowed; H._exchange/_exchange_sequence; S._supervise/_cleanup. Byte/attempt/deadline policy tests pass, but exceptional channel/descriptor cleanup has confirmed gaps R088B-01/02. | CA.test_ledger_caps, test_ledger_types, test_retry_classification, test_retry_expiry, test_deadline_boundaries, test_deadline_clock_corruption; SA.test_cumulative_headers_across_attempts, test_cumulative_body_across_attempts, test_timeout_preserves_ledger, test_second_timeout_is_terminal; LP.test_stuck_group_escalates, test_unkillable_group_rejected (C0/C1). Additional offline fault injections below demonstrate resource cleanup defects, so no blanket resource pass. |
| AT088-08 | Deny execution when isolation evidence is missing. | PASS. S.require_isolation/launch always deny; validate_capabilities never grants authority, even for a structurally valid claim. | D.test_all_execution_denied; LP.test_claim_is_not_authority, test_all_missing_capabilities, test_platform_privilege_environment_limits (C0/C1). No Linux OS enforcement claim. |
| AT088-09 | Shutdown and authorization failures prevent execution. | PASS within the public/invented interface. S._check/_supervise; inherited G._check_gate and r1_disabled_market_adapter._check_shutdown; X.review_fixture/execute. | D.test_integrated_shutdown_before_any_broker, test_changed_gate_rejected_before_any_broker; LP.test_shutdown_before_start, test_shutdown_after_start_cleanup; SA.test_check_failure_closes_channel (C0/C1). Cooperative checks are not hard preemption. |
| AT088-10 | Verify invented quarantine integrity and provenance. | PASS for stated integrity/provenance. Q.report/_bundle/_persist_invented/_read_at/_verify_invented; X.review_fixture. Failure cleanup remains separately defective (R088B-02). | LP.test_complete_invented_provenance, test_atomic_quarantine_or_platform_denial, test_quarantine_integrity_rejects_wrong_digest, test_quarantine_post_publish_failure_cleanup, test_quarantine_rejects_nonregistered_data_before_io, test_invented_integrated_session (C0/C1). POSIX CI exercises persistence; Windows asserts denial. SHA and invented metadata do not attest authentic data. |
| AT088-11 | No prohibited network side effects during imports or tests. | PASS for reviewed offline harness. Seven transport modules have no top-level transport calls; X.review_fixture uses _InventedBroker/_InventedChannel/_InventedWorker. | D.test_imports_have_no_execution_side_effects and test_integrated_review_has_no_transport_or_process_execution guard socket/DNS/TLS/process constructors. CA.test_numeric_connect_no_resolve, test_combined_numeric_and_tls_without_native_io, test_context_configuration_without_tls use doubles (C0/C1). Not an OS-wide egress attestation or proof about arbitrary future tests. |
| AT088-12 | External execution remains unconditionally denied. | PASS. R.resolve, T.connect, H.transmit, S.require_isolation/launch, Q.persist, X.execute directly raise PermissionError. | D.test_all_execution_denied, test_denial_never_reads_hostile_authority, test_no_factory_or_destination_override (C0/C1). Python private implementation helpers are not an OS sandbox. |
| AT088-13 | Only the twelve originally approved files are changed relative to main. | PASS. No source function/unit test applies: exact Git name-set comparison against main 432cc943bc8264380fe323b8814712cd2f911f48. | Seven transport runtime modules, three test_btc088 files and these two documents are the exact twelve-file diff. BTC-088B itself changes only these two documents. C0/C1 test results do not by themselves prove scope. |
| AT088-14 | Dependency inventory and security findings register are documented. | PASS. docs/BTC-088-DEPENDENCY-INVENTORY.md inventory/static assessment and R088A/R088B register; this crosswalk. | Direct documentation review; no applicable runtime function or unit assertion. C0/C1 validate unchanged code only. No claim of a current vulnerability scan. |
| AT088-15 | Existing runtime authorization gates remain unchanged. | PASS. G._check_gate, r1_offline_http_response.security_decision, r1_disabled_market_adapter._check_shutdown and other pre-existing gate files are outside the twelve-file diff. | Git content identity against main, and no runtime change in B. D.test_changed_gate_rejected_before_any_broker, test_denial_never_reads_hostile_authority exercise behavior (C0/C1). Unchanged does not mean independently security-approved. |

## BTC-088B newly confirmed defects (no runtime/test edits authorized)

R088B-01: H._exchange_sequence, lines 147-169, closes channels in a plain
finally-loop. If the first close raises, the second is never attempted and the
cleanup error masks the original failure. Offline reproduction used two ordinary
Python objects, a check callback raising invented cancellation, a first close
raising OSError, and a second close recording a call. Observed calls: only
['first']; expected both. No socket/channel/OS resource was opened. Existing
tests cover successful closes but not close-failure continuation.

R088B-02: Q._persist_invented, lines 95-102, acquires the directory via _root,
then calls uuid.uuid4 before entering try/finally. If UUID generation raises,
the directory descriptor is not closed. Offline reproduction replaced _root
with fake integer 123, uuid.uuid4 with an invented OSError, and os.close with a
recording mock. Observed close calls: zero. No actual descriptor or filesystem
write was used. Windows normally denies earlier; the latent POSIX path is affected.

These are deterministic code-path defects, not measurements of native behavior.
No runtime or test fix was made. Suggested next corrective action: a separately
authorized code/test change that (1) attempts every owned close even if one fails,
retains useful failure evidence, and (2) immediately protects an acquired directory
descriptor with finally, including UUID/setup failures; add both negative tests,
then rerun all 671 plus added regressions and repeat acceptance reconciliation.

The missing acceptance-definition blocker is resolved. The new cleanup blockers,
full Windows baseline failures and independent review remain open. Any native
OS/broker/deadline/ACL measurement or actual transport needs separate authority.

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
