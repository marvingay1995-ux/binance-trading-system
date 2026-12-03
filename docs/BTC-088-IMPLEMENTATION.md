# BTC-088A/B/C/E code-only implementation and acceptance evidence

## Scope and recommendation

Starting head: 73de167b1bf867b0329059e8ea59617cde1e53b4.
Main baseline: 432cc943bc8264380fe323b8814712cd2f911f48.
Existing branch feature/btc-088-restricted-transport and draft PR #79 only.
Exactly seven runtime, three test and two documentation files changed.

BTC-088B verified starting head: aa49b78eda1cb70b7a32b041dc293adccb60c7c5.
The owner recovered the original AT088 definitions in the BTC-088B authorization.
Only this document and BTC-088-DEPENDENCY-INVENTORY.md change in BTC-088B;
runtime, tests, dependencies, configuration and workflows remain unchanged.

BTC-088C verified starting head: f256e3a9ade43d4243832e70b9a19cd313d49e1a.
C changes only r1_transport_http.py, r1_transport_quarantine.py,
test_btc088_transport_boundaries.py and these two documents. All 671 prior test
methods are preserved; 19 new methods bring the total to 690.

BTC-088E verified starting head: 15fdbb848f50afcd063befde591bad291d83aba9.
D's read-only review found D088-01: symbol equality could accept a string subclass
whose conversion emitted ETHUSDT. E changes only r1_transport_contract.py,
test_btc088_transport_contract.py and these two documents. All 690 existing
methods are retained; 20 new methods produce 710 total.

Code-only recommendation: **GO for E canonical validation/serialization remediation,
conditional on exact-head 710-test Linux CI verification in the completion report**.
This is neither merge authorization, independent security approval nor operational
GO. D088-01 is resolved by the control-flow/evidence below. R088B-01/02 remain
resolved and their implementations/tests are unchanged. Definitions are recovered.
Operational controls verified: **0/12**. Independent security review:
**incomplete**. Public resolve/connect/transmit/require_isolation/launch/persist/
execute still deny unconditionally, before inspecting caller authority arguments.
No existing authorization gate or risk limit changed.

## Findings and TP reconciliation

| Finding | Implementation and evidence | TP / limits |
|---|---|---|
| F088-01 | One-shot designated-broker interface, reject mixed/special/duplicate answers, immutable versioned expiring pin, numeric AF_INET/AF_INET6 connection, fixed port, peer checks before/after TLS. | TP-002 code implemented; no native broker installed or DNS executed. Socket constructors replaced with doubles. |
| F088-02 | PROTOCOL_TLS_CLIENT, CERT_REQUIRED, hostname checking, minimum TLS 1.2, default trust, fixed SNI, HTTP/1.1 ALPN, certificate/peer checks; trust/key-log environment overrides denied. TCP/TLS share two seconds. | TP-003 dormant implementation; no real context/handshake. Doubles test certificate errors, downgrade and peer changes. |
| F088-03 | E closes D088-01: exact primitive graph validation before equality/conversion, fresh canonical query and fixed serialization. Existing parser, cumulative caps, timeout-only retry and C cleanup remain unchanged. | TP-001/005 code-only evidence supported by CQ regressions below; no native transport claim. |
| F088-04 | Immutable isolation claim validates Linux unprivileged UID/group, empty environment, fixed resource limits and twelve required capability names. Valid claim explicitly reports enforcement false. | TP-004 fail-closed interface implemented; no native OS isolation/egress/cgroup backend or caller-claim authorization. |
| F088-05 | Finite monotonic five-second arithmetic; two-second connect/TLS/send, three-second read, cleanup reserve; shutdown/gate checks; supervisor start/wait/exit/result, group terminate/kill/wait/close including failures. | TP-006 substitute-tested. Python cannot preempt a blocking/untruthful backend; no hard deadline or native group-enforcement claim. |
| F088-06 | Atomic invented no-overwrite quarantine, private permissions, integrity and provenance retained. C immediately protects the acquired directory with finally before UUID/name/setup work. Existing publication and inode-safe cleanup operations are unchanged. | R088B-02 resolved by ownership inspection and EC assertions below. Windows still fails closed; SHA is integrity, not authenticity. |
| F088-07 | Invented composition integrates request, broker/pin, TLS policy, streaming, supervisor substitute and quarantine bundle. Native numeric TCP/TLS chain separately implemented. No caller URL/context/factory/authority accepted by fixture entry. | TP-008/009 code-only integration. Native broker/OS worker/authentic quarantine orchestration remains disabled; no public execution bypass. |
| F088-08 | Import/reload guards for socket/DNS/TLS/process/file-open; public denial and hostile authority; integrated prohibited-execution guards; attempted gate grants and shutdown before broker. | TP-008/009 implemented. Python private helpers and monkeypatching are not an OS boundary. |
| F088-09 | Companion dependency inventory, static source assessment, toolchain metadata and residual findings register. | TP-010 implemented static assessment; no vulnerability-feed scan or independent review. |
| F088-10 | All 690 methods preserved; 20 canonical request regressions added (710 total). Includes hostile symbol/key/interval/numeric/container/metaclass inputs and exact output for both intervals; 19 C cleanup methods retained. | D088-01 coverage gap closed; no assertion of exhaustive faults or operational security. |

## Validation

### TP-001 through TP-010 disposition

| TP | Code-only reconciliation | Evidence / operational boundary |
|---|---|---|
| TP-001 | Fixed canonical request scope hardened in E. | C.fixed_spec verifies exact tuple/str/int graph before comparisons, permitted keys/order/values and endTime bounds/alignment; returns new canonical containers. C.serialize encodes only canonical values. CQ regressions and AT088-02. Existing build grace/clock constraints retained. |
| TP-002 | Resolver/pin/peer policy implemented with substitutes. | R.validate_answers/RestrictedResolver.lookup/ResolutionPin.validate/verify_peer; AT088-03/04. Designated native broker absent. |
| TP-003 | Dormant verification/context/SNI policy implemented. | T.validate_policy/_build_context/_wrap_verified/_connect_pinned; AT088-05. No real trust-store or TLS verification executed. |
| TP-004 | Fail-closed interface only; native enforcement unavailable. | S.validate_capabilities/require_isolation/launch; AT088-08. Declared capabilities do not prove OS filesystem/CPU/memory/process/egress/secret isolation. |
| TP-005 | Parser/cumulative/retry/C cleanup unchanged; request serialization now consumes only validated canonical built-ins. | C.fixed_spec/serialize; unchanged H.IncrementalResponse/_exchange_open/_exchange/_exchange_sequence/_attempt_closes/_report_cleanup; C.ByteBudget/retry_allowed. Both approved wire outputs unchanged. |
| TP-006 | Offline deadline/lifecycle model retained, not a hard-deadline guarantee. | C.Deadline, S._supervise/_cleanup; retained LP lifecycle regressions and AT088-07/09. C closes R088B-01/02 code gaps, not OS timing uncertainty. |
| TP-007 | Invented validation/integrity/provenance retained; descriptor ownership protected throughout setup/publication. | Q.report/_bundle/_persist_invented/_verify_invented; inherited validators; AT088-10; C.failure_record and CA.test_sanitized_failure_metadata. Windows ACL blocker and disabled authentic admission unchanged. |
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
EC = tests/test_btc088_transport_boundaries.py::BTC088ExceptionalCleanup.
CQ = tests/test_btc088_transport_contract.py::BTC088CanonicalQuery.
The pre-C named tests pass in C0/C1; the 19 new EC methods are checked in C2.
C preserves all 671 existing methods and requires all 690 in C2. Static Git/documentation checks are identified separately and
are not falsely attributed to a unit test or to CI.

| AT | Recovered requirement | Disposition and exact source | Exact test / other evidence |
|---|---|---|---|
| AT088-01 | Preserve all 590 original baseline tests and all subsequent regression tests. | PASS. No runtime function applies; original test-method AST preservation checked against main 432cc943bc8264380fe323b8814712cd2f911f48, plus no test-file changes in B. | AST check found all 590 original methods unchanged. A preserved the eight BTC-088 precursor methods (598) and added 73 (671). C0: all 671 pass. B adds/removes/edits zero tests; C1 verifies 671. |
| AT088-02 | Fixed request parameters cannot be overridden. | PASS after E remediation of D088-01. C.fixed_spec checks the entire exact built-in graph before literal equality, arithmetic or encoding; C.serialize uses fresh canonical key/value containers. Existing builder and disabled external boundary unchanged. | Retained CA request/query tests and D destination-override denial; CQ tests below reproduce/reject crafted subclasses, equality/conversion hooks, invalid keys/order/structures and verify exact canonical output. Baseline C2=690; final E1 must execute all 710. |
| AT088-03 | Reject invalid and mixed DNS answers using offline substitutes. | PASS. R.vetted/validate_answers/RestrictedResolver.lookup/ResolutionPin.validate. | CA.test_all_mixed_answers_rejected, test_answer_cardinality_duplicates, test_single_resolution_no_rebinding, test_pin_expiry_and_policy (C0/C1). No actual DNS request. |
| AT088-04 | Reject simulated peer mismatches. | PASS. R.pin/verify_peer/_connect_numeric; T._wrap_verified. | BC.test_peer; CA.test_connect_peer_mismatch_closes, test_tls_rebinding_closes (C0/C1). Socket/TLS objects are doubles. |
| AT088-05 | Reject insecure TLS configurations. | PASS for offline policy. T.validate_policy/_build_context/_wrap_verified/_connect_pinned. | BC.test_tls; CA.test_context_configuration_without_tls, test_trust_override_denied_before_context, test_invalid_certificate_closes, test_negotiated_downgrade_closes, test_handshake_sni_and_peer (C0/C1). Actual trust/chain behavior unverified. |
| AT088-06 | Reject malformed HTTP framing. | PASS. H.IncrementalResponse._feed/_parse_headers/finish, H.parse. | B.test_framing; SA.test_duplicate_case_and_ambiguous_lengths, test_framing_alternatives_rejected, test_unacceptable_status_never_retryable, test_incomplete_headers, test_every_fragment_boundary (C0/C1). |
| AT088-07 | Enforce cumulative resource limits offline. | PASS for offline code. Existing byte/attempt/deadline controls retained; H._exchange_open separates request IO; _exchange/_exchange_sequence own cleanup using _attempt_closes/_report_cleanup; Q._persist_invented protects the directory immediately. | Retained CA ledger/deadline/retry, SA cumulative/retry and LP lifecycle tests plus all EC regressions below. Exact-head C2 must execute 690. No hard-deadline/native enforcement claim. |
| AT088-08 | Deny execution when isolation evidence is missing. | PASS. S.require_isolation/launch always deny; validate_capabilities never grants authority, even for a structurally valid claim. | D.test_all_execution_denied; LP.test_claim_is_not_authority, test_all_missing_capabilities, test_platform_privilege_environment_limits (C0/C1). No Linux OS enforcement claim. |
| AT088-09 | Shutdown and authorization failures prevent execution. | PASS within the public/invented interface. S._check/_supervise; inherited G._check_gate and r1_disabled_market_adapter._check_shutdown; X.review_fixture/execute. | D.test_integrated_shutdown_before_any_broker, test_changed_gate_rejected_before_any_broker; LP.test_shutdown_before_start, test_shutdown_after_start_cleanup; SA.test_check_failure_closes_channel (C0/C1). Cooperative checks are not hard preemption. |
| AT088-10 | Verify invented quarantine integrity and provenance. | PASS for invented integrity/provenance. Q.report/_bundle/_persist_invented/_read_at/_verify_invented; X.review_fixture. C corrects directory ownership while preserving atomic publication/inode checks. | Retained LP integrity/provenance/no-overwrite tests plus EC setup/ownership/pre-existing-byte regressions. POSIX CI exercises persistence; Windows asserts denial. No authenticity attestation. |
| AT088-11 | No prohibited network side effects during imports or tests. | PASS for reviewed offline harness. Seven transport modules have no top-level transport calls; X.review_fixture uses _InventedBroker/_InventedChannel/_InventedWorker. | D.test_imports_have_no_execution_side_effects and test_integrated_review_has_no_transport_or_process_execution guard socket/DNS/TLS/process constructors. CA.test_numeric_connect_no_resolve, test_combined_numeric_and_tls_without_native_io, test_context_configuration_without_tls use doubles (C0/C1). Not an OS-wide egress attestation or proof about arbitrary future tests. |
| AT088-12 | External execution remains unconditionally denied. | PASS. R.resolve, T.connect, H.transmit, S.require_isolation/launch, Q.persist, X.execute directly raise PermissionError. | D.test_all_execution_denied, test_denial_never_reads_hostile_authority, test_no_factory_or_destination_override (C0/C1). Python private implementation helpers are not an OS sandbox. |
| AT088-13 | Only the twelve originally approved files are changed relative to main. | PASS. No source function/unit test applies: exact Git name-set comparison against main 432cc943bc8264380fe323b8814712cd2f911f48. | Seven transport runtime modules, three test_btc088 files and these two documents are the exact twelve-file diff. BTC-088B itself changes only these two documents. C0/C1 test results do not by themselves prove scope. |
| AT088-14 | Dependency inventory and security findings register are documented. | PASS. docs/BTC-088-DEPENDENCY-INVENTORY.md inventory/static assessment and R088A/R088B register; this crosswalk. | Direct documentation review; no applicable runtime function or unit assertion. C0/C1 validate unchanged code only. No claim of a current vulnerability scan. |
| AT088-15 | Existing runtime authorization gates remain unchanged. | PASS. G._check_gate, r1_offline_http_response.security_decision, r1_disabled_market_adapter._check_shutdown and other pre-existing gate files are outside the twelve-file diff. | Git content identity against main, and no runtime change in B. D.test_changed_gate_rejected_before_any_broker, test_denial_never_reads_hostile_authority exercise behavior (C0/C1). Unchanged does not mean independently security-approved. |

## BTC-088C control-flow review and fault-injection evidence

The B defects and reproductions remain in history at required starting commit
f256e3a9ade43d4243832e70b9a19cd313d49e1a. B observed first-close failure skipping
later channels, and UUID failure bypassing directory close. C changes those
actual paths, not merely their documented disposition.

R088B-01: _exchange_open performs bounded IO without closing. _exchange owns its
single channel; _exchange_sequence owns its validated tuple of one/two channels.
_attempt_closes catches BaseException per entry and continues all close attempts,
without request/factory/retry calls. At most two fixed (index, code) records are
retained: CLOSE_FAILED/CLOSE_UNCONFIRMED. Secondary exceptions are never formatted
or retained. None acknowledges the close API contract only, not native closure.

A timed-out attempt is closed before retry consideration. Failed close aborts
retry while outer finally still attempts unused channels. The ownership cursor
tracks attempted closes so none repeats. _report_cleanup preserves the primary
exception identity/traceback with cleanup_failures where possible. A retry-eligible
TransientTimeout, or an exception unable to accept evidence, is retained as cause
of a non-retryable PolicyError. Any cleanup failure after successful IO raises
instead of returning the response. Thus no cleanup error can start another request.

R088B-02: _persist_invented enters outer try immediately after _root. UUID,
temporary/final filename preparation, bookkeeping and existing publication/cleanup
all run inside that guard. The single outer finally closes the owned directory
once. Preparation failures cannot stat/unlink any path. Existing exclusive create,
fsync, hard-link no-overwrite, readback and own-inode cleanup operations are
preserved. Failed descriptor close propagates without an unsafe retry of a
potentially reused descriptor; an attempt is not a guarantee against OS failure.

Nineteen EC regression methods (offline, all required in C2):

| Method | Required assertions |
|---|---|
| test_first_close_failure_still_closes_unused_channel | Both close counts one, unused send zero, attempt count one, fixed evidence. |
| test_subsequent_close_failure_discards_success | Later close failure raises instead of returning successful response. |
| test_primary_failure_preserved_with_bounded_secondary_evidence | Primary identity retained, both closes attempted, hostile secondary __str__ unused, evidence bounded. |
| test_success_closes_every_owned_channel_once | Successful result, exactly one close each. |
| test_timeout_close_failure_prevents_retry | Primary timeout retained as cause of non-retryable failure, unused send zero. |
| test_retry_closes_failed_attempt_before_next_send | Clean release precedes second send; two attempts, one close each. |
| test_both_close_failures_after_timeout_are_retained | Both fixed evidence records; unused send zero. |
| test_non_acknowledged_close_fails_closed | Non-None close result rejected as unconfirmed. |
| test_base_exception_during_close_does_not_skip_remaining | Simulated KeyboardInterrupt cannot skip remaining closes. |
| test_primary_without_evidence_attribute_preserved_as_cause | Read-only exception retained as cause, fixed evidence on wrapper. |
| test_standalone_exchange_preserves_primary_cleanup_failure | Single-channel primary identity and one close. |
| test_uuid_failure_closes_directory_once_without_file_io | Fake descriptor closed once; no file create/stat/unlink; original error retained. |
| test_filename_preparation_failure_closes_directory_once | Concatenation fault closes descriptor once; no file IO/deletion. |
| test_uuid_attribute_failure_closes_directory_once | UUID hex attribute failure protected. |
| test_later_setup_failure_closes_directory_without_deletion | Exclusive-open fault closes directory once without deletion. |
| test_success_closes_file_and_directory_once | Fake success closes file then directory once each. |
| test_directory_close_failure_is_not_retried | Uncertain descriptor close attempted once, error propagated. |
| test_root_rejection_has_no_owned_descriptor_to_close | No close after failed acquisition. |
| test_preexisting_evidence_bytes_survive_no_overwrite | Invented existing bytes unchanged; POSIX no-overwrite/Windows denial. |

### C validation and remaining limits

C baseline C1: [run 47056257151](https://github.com/marvingay1995-ux/binance-trading-system/actions/runs/47056257151),
job 144080266200, exact head f256e3a9ade43d4243832e70b9a19cd313d49e1a:
671 Linux tests pass. C targeted Windows: 100 pass (81 retained + 19 new), no
skips/errors. C2 is the full Linux offline suite at the published C head; its
exact SHA, run/job IDs and 690-test result are verified after publication and
returned in the completion report. No Linux-local environment is asserted;
existing ubuntu-latest CI executes that suite.

Static preservation checks found all 671 previous test-method ASTs unchanged.
The quarantine publication body, inode-safe exception handler and directory-close
statement match their prior ASTs; only the ownership guard now encloses setup.
Regression-sensitivity checks ran the first-close and UUID tests against the
preserved old modules in memory: both detect the original bugs. No repository
file was reverted and no native resource was used in those checks. Compilation
and exact five-file diff checks pass.

The historical full Windows failures remain unchanged evidence, not a claim of
a fresh complete C Windows pass. Native Linux isolation, broker enforcement,
hard deadlines, Windows ACL persistence, vulnerability evidence and independent
review remain open. None is promoted by offline cleanup results. All actual
socket/DNS/TLS constructor calls remain substituted; only invented data is used.

## BTC-088E canonical request remediation

### D088-01 disposition and inspected control flow

Resolved, code-only. The reported comparison-equal BTCUSDT subclass that renders
ETHUSDT is rejected before __eq__/__str__ can run. Type identity uses `is`, not
equality between type objects, so crafted metaclass equality is not invoked.

fixed_spec first requires exact tuple containers and lengths, then exact outer
str/str/int/str leaves, every exact str query key, and exact str/str/int/int query
values. No literal comparison, membership test, arithmetic or conversion happens
until the full primitive graph passes. Thus string/integer/tuple subclasses,
bools in numeric slots and arbitrary objects cannot impersonate approved values.

Only then are method/hostname/port/path, four ordered unique keys, BTCUSDT,
1h/4h, limit 3 and existing endTime bounds/closed-boundary alignment validated.
Malformed inputs raise fixed PolicyError codes without echoing rejected values.
No object coercion is used to make invalid input acceptable. Oversized built-in
integers fail the upper bound before modulo/decimal-string formatting.

The validator returns new canonical request/query tuples using literal fixed
names/symbol/limit, canonical interval literals and the validated exact int time.
serialize encodes that result rather than the input tuple. Method/path/host and
identity/close headers remain fixed; exact valid wire bytes are preserved for
both intervals. Existing build() still enforces selected interval, integer clock,
finality grace and uncertainty constraints. This does not verify actual UTC
freshness or grant execution authority; native clock evidence remains deferred.

### New regression evidence

CQ contains 20 added methods, with multi-position subtests:

| Method | Boundary verified |
|---|---|
| test_reported_symbol_subclass_rejected_without_conversion | Original D088-01 exploit rejected; no conversion hook. |
| test_equality_spoofing_query_keys_never_compared | All four custom key positions rejected; no equality/conversion hooks. |
| test_query_key_string_subclasses_rejected | Every key requires exact str, despite comparison-equal subclass. |
| test_crafted_interval_values_rejected_without_hooks | Spoofed interval subclasses/objects rejected before membership comparison. |
| test_outer_string_subclasses_rejected_before_comparison | Method/hostname/path subclasses rejected without hooks. |
| test_integer_subclasses_rejected_without_conversion | Port/limit/endTime subclasses rejected without equality/coercion. |
| test_boolean_substitutions_rejected_in_numeric_fields | Both bool values rejected in every numeric slot. |
| test_hostile_objects_rejected_in_every_leaf | No __str__/__repr__/__eq__/__int__/__index__/container hooks. |
| test_custom_metaclass_equality_never_invoked | Exact type identity rejects before instance or metaclass comparison. |
| test_tuple_subclasses_rejected_without_container_hooks | Outer/query/pair subclasses rejected before length/index/iteration hooks. |
| test_hostile_container_like_objects_not_inspected | Arbitrary shape-like objects not inspected/coerced. |
| test_malformed_outer_and_query_tuple_structures | Wrong tuple lengths, lists, None, malformed pairs rejected. |
| test_invalid_order_duplicate_and_unknown_keys_rejected | Parameter names/order/uniqueness enforced. |
| test_wrong_builtin_values_and_types_rejected | Ordinary wrong scope, symbol, interval, float/string/bytes substitutions rejected. |
| test_closed_candle_end_time_bounds_and_alignment | Both interval boundary minima/maxima; wrong/huge/out-of-range times rejected. |
| test_sanitized_errors_do_not_encode_or_echo_rejected_input | Fixed error codes, no cause/context/raw input; encoder not called for invalid values. |
| test_canonical_output_exact_for_both_intervals | Exact full 1h/4h HTTP request bytes. |
| test_validated_canonical_containers_are_fresh_and_exact_builtins | Canonical tuple identity separation and primitive types. |
| test_encoder_receives_canonical_values_not_input_query | Encoder receives canonical query, not input container. |
| test_existing_builder_input_type_constraints_preserved | Builder continues rejecting subclass/bool clock and interval inputs. |

Targeted Windows run: 120 tests PASS, no errors/skips (100 retained + 20 added).
Preservation check: all original methods in the changed test file have identical
ASTs and no other existing test file changes; all 690 prior methods retained.
Source compilation and diff whitespace checks pass. Four selected new methods
(reported symbol, spoofed keys, interval and metaclass cases) were run against
an in-memory copy of the original contract: all four detect the original behavior
(eight failing method/subtest records). No source files were reverted and no
native resource, credential or market data was used in those checks.

E baseline C2: [run 47058434669](https://github.com/marvingay1995-ux/binance-trading-system/actions/runs/47058434669),
job 144087589807 at 15fdbb848f50afcd063befde591bad291d83aba9: 690 Linux tests PASS.
E1 is the full existing Linux offline CI at the final E head; exact SHA/run/job
and 710-test result are verified after publication and returned in the completion
report. Baseline CI is not substituted for final-head verification. Historical
full Windows failures remain documented above; the targeted pass does not imply
a complete Windows pass. Only the four E-authorized files change; the overall
PR still contains exactly the original twelve additions relative to main.

Native Linux isolation/broker enforcement, hard deadlines, Windows ACL support,
vulnerability evidence and independent review remain open. They are not newly
claimed operational controls. No merge, readiness transition or gate change is
authorized by this remediation or its CI results.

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
