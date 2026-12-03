# BTC-087 — Actual Transport Implementation Authorization and Controlled Testing Plan

## Status and contract
Owner approved publication of this specification only. Baseline main b18d4157a6a5165f6e0505800f676bb41d444538; merged PR #77; push CI 47040281560 job 144026603163, 590 tests passed in 6.733s. Branch feature/btc-087-transport-authorization-plan, target main. Only allowed change: this document. No runtime, test, CI, dependency, configuration or gate edits. Review exact diff and successful 590-test PR CI before separate merge approval. No implementation, sockets, DNS, TLS, authentic data, credentials, trading, Docker, deployment or spending authorized. Repository publication and existing CI only.

## Future implementation contract (proposal, not permission)
TP-001 fixed HTTPS GET data-api.binance.vision:443 /api/v3/klines, BTCUSDT, exactly one selected 1h or 4h interval, limit 3, endTime previous closed UTC boundary minus 1 ms. Five-second finality grace plus bounded clock uncertainty; reject uncertain or stale clock. No caller-controlled URL, headers, proxy, redirect, fallback or credentials.
TP-002 controlled resolver/broker, reject all non-global and special-use answers including mixed sets, mapped addresses and scoped addresses; pin vetted peer, verify connected peer, prevent implicit re-resolution and rebinding. Maintain versioned address policy.
TP-003 verified trust chain, hostname and SNI, no downgrade or disabled verification. Local trust roots must never enter production trust configuration.
TP-004 Linux unprivileged worker, supervisor-controlled process group, OS-enforced filesystem, CPU, memory, process and egress limits; no inherited secrets, writable project tree or trading imports. Default deny egress, only designated resolver and approved peer/port for a separately authorized future external session. Fail closed if enforcement unavailable. No Docker. Platform and available privileges must be established before implementation.
TP-005 HTTP 200 JSON identity only; reject ambiguous framing, duplicate conflicting headers, compression, truncated or extra bytes. Stream bounded headers/body; 8192 bytes each cumulative across attempts. Two attempts maximum, retry transient timeout only within budget; no retry on policy failure, 403/418/429 or malformed response.
TP-006 supervisor monotonic deadline 5 seconds including DNS, retries and cleanup; connect <=2 seconds, read <=3 seconds, kill process group and verify cleanup. Do not claim hard deadline until measured, including stalled cleanup.
TP-007 separate authentic admission remains disabled; strict UTF-8 JSON, exact Decimal, 12-field schema, contiguous three closed candles, positive OHLC and nonnegative volumes, taker <= total, bounded integer timestamps/counts. Separate restricted atomic quarantine, raw SHA256 and provenance (request, peer, TLS, UTC receipt, clock evidence, commit, session ID, validation). Hash is integrity evidence, not attestation. No research ingestion. Bounded sanitized failure logs; no rejected raw persistence by default.
TP-008 existing gates unchanged; distinct future authorization record bound to exact commit, configuration, scope, expiry (max 30 days), single-use session and shutdown. Recheck before spawn and admission. Independent review status remains incomplete; operative governance amendment requires separate approval. Legacy cooperative shutdown is not hard interruption.
TP-009 isolated local adversarial harness, invented fixtures only; test-only destinations and trust roots structurally separate from production request builder. No arbitrary destination override in production. TP-010 reproducible dependency inventory, static and vulnerability assessment, no unresolved critical/high findings before external execution. No new paid services.

## Local testing boundary (future separate permission)
Stage A: code-only implementation, no socket creation or network execution; existing offline CI only. Stage B: separately authorized local harness in verified isolated Linux environment, loopback-only bind and connect, synthetic DNS responses via local test doubles or explicitly approved loopback resolver, local ephemeral test certificates, no external resolver, no external egress, no real hostname resolution or Binance contact. Explicitly bound local ports, process count, duration, filesystem scratch paths and cleanup. Verify deny-by-default egress before tests; if isolation cannot be established, stop. Test-only loopback exception must never be reachable from production execution. No authentic data, credentials, deployment, Docker or spending. Local harness evidence does not prove external service behavior. No actual local testing authorized by BTC-087.

## Twelve operational controls — all pending
| ID | Required evidence |
|---|---|
| TS-001 | Fixed request, reject arbitrary destination, method, query and interval |
| TS-002 | Mixed DNS answers, rebinding, peer mismatch, resolver timeout |
| TS-003 | Expired/untrusted/wrong-host certificate, downgrade rejection |
| TS-004 | IPv4/IPv6 special-use, mapped, scoped and non-global addresses |
| TS-005 | OS enforcement of egress, secrets, files, process, memory and CPU limits; escape negatives |
| TS-006 | Measured cumulative deadline, headers/body, partial reads, retry and cleanup stalls |
| TS-007 | Invented schema, exact Decimal, malformed JSON, OHLC/volume negatives |
| TS-008 | Clock uncertainty, UTC alignment, grace, stale/open/missing/duplicate candles |
| TS-009 | Atomic quarantine, provenance, integrity, research isolation |
| TS-010 | Missing/expired/replayed authorization, shutdown, crash, kill and rollback |
| TS-011 | Dependency inventory, static/vulnerability analysis, reproducible CI |
| TS-012 | Integrated adversarial local harness with verified external egress denial |

Each control requires exact commit/configuration, environment, test command, positive and negative results, logs and residual findings. Distinguish offline simulation, measured local evidence and external-session evidence. No simulated control counted as operationally verified. External-only evidence remains pending until separately authorized; do not require actual external access to approve a local-only stage.

## Exact future authorization sequence
1. Code-only implementation: owner must explicitly approve a named milestone, exact verified main SHA, allowed files, TP scope, disabled external entrypoints, invented tests, draft PR, zero spend; no sockets/DNS/TLS execution or gate changes. Approval of this document or merge is not that authorization.
2. Local execution: owner must separately approve exact implementation SHA/config, verified Linux isolation mechanism, loopback addresses/ports, test resolver/certificates, process/resource limits, maximum session duration, scratch paths and cleanup, TS subset, zero spend and explicit no external egress. Stop if any field or enforcement missing. No authorization inferred from CI.
3. Operative governance: separately approve exact amendment and implementation after evidence review; preserve truthful independent-review-incomplete status, record solo residual-risk acceptance, do not silently weaken existing gates. AI and CI are not independent review.
4. External session: separate explicit owner approval bound to exact reviewed commit/config, dedicated hostname, one selected interval, one single-use session, expiry <=30 days, all applicable pre-execution controls verified, residual external-only checks specified, rollback/shutdown and zero spend. No credentials, order execution or research admission. Stop on any missing evidence, unresolved critical/high finding, unexpected destination, policy violation or shutdown. Existing runtime gates must continue denying execution until separately authorized operative changes are verified.
5. Authentic research admission, H01 backtesting, paper trading and live spot each require separate approval; never inferred from read-only access. Existing spot-only, no leverage/futures, daily loss 2%, exposure 30%, first 20 live trades approval, withdrawals disabled and fail-closed limits unchanged.

## Acceptance
BTC-087 is documentation only. Independent review incomplete; operational controls 0/12 verified. Target OS capabilities, exact local harness ports and session duration are unresolved and must be specified before local authorization. No network, trading or spending permission granted.
