# BTC-085 — Public read-only market data adapter technical design
Status: design only. Baseline a5743363e137de1044aa6a35ebbaaee0bbe53907; push CI 46989218967 job 143851269876: 566 tests passed in 7.656s. BTC-084 permits planning only. No operative amendment, runtime changes or network access.

## Host decision
Binance Spot REST general information (https://developers.binance.com/en/docs/products/spot/rest-api) recommends data-api.binance.vision for public data. api.binance.com is the general REST origin, including authenticated endpoints. Prefer the dedicated public origin for a future separately approved design, reducing endpoint surface but not replacing client controls. No fallback, alternate origin, proxy, VPN or restriction circumvention. Existing simulated api.binance.com policy unchanged. Owner must explicitly approve hostname substitution; verify Spot kline contract and regional availability before execution. Documentation consulted only, no API requests.

## Request and session contract
One manually initiated session, one selected interval (1h or 4h), BTCUSDT, HTTPS port 443, GET /api/v3/klines, limit=3, UTC milliseconds. Derive endTime from trusted UTC clock to exclude current candle: floor(now/period)*period-1, with proposed 5s finality grace after boundary; reject uncertain clock or defer session near boundary. No caller-controlled URL, query, headers, credentials, redirects or arbitrary time range. At most two attempts total, 8192 cumulative body bytes including failed attempts, bounded headers (proposed 8192 bytes), 2s connect, 3s read, 5s total including DNS, retries and cleanup; no retry on policy violation, 403/418/429 or malformed data. Retry only transient timeout if remaining budget permits. One session cannot guarantee both intervals; separate approval for another session. Expiry proposed maximum 30 days or one session, whichever first; no approval currently exists.

## Architecture and trust boundaries
Default-deny supervisor validates exact commit, configuration, scope, expiry and single-use authorization before spawning worker; rechecks shutdown before admission. Future implementation must use distinct authorization state, never falsify independent review. Separate operative amendment required. Worker has no credentials, inherited secrets, writable project tree or trading imports. Proposed Linux unprivileged isolated worker with OS-enforced filesystem, process, memory, CPU and network restrictions; no Docker. Controlled resolver/broker resolves only approved hostname, rejects all non-global and special-use addresses including mapped IPv6 and site-local, pins vetted address to connection, verifies actual peer, TLS trust chain and hostname/SNI. No implicit re-resolution, proxy environment, redirect, connection reuse or downgrade. Egress firewall restricts approved peer and port; resolver access restricted to designated resolver. If platform cannot enforce isolation, deny execution. Supervisor owns monotonic deadline, kills worker/process group and confirms cleanup. No claim of hard deadline until measured. HTTP 200 JSON identity encoding only, strict framing, bounded streaming, reject ambiguous headers, truncated body, extra bytes and compression. No automatic retries outside budget.

## Admission and quarantine
Keep existing pinned invented-fixture path unchanged. Future authentic parser separate, default denied; validate exact Spot schema (12 fields), strict UTF-8 JSON, integer timestamps/trade counts, bounded decimal strings and exact Decimal, positive OHLC and valid high/low, nonnegative volumes, taker volumes bounded by totals, contiguous ordered unique UTC intervals, close=open+period-1, three expected closed candles ending at requested endTime. Reject stale, future, partial, missing, malformed or inconsistent rows; validate clock uncertainty and finality grace. Store only after all checks in separate quarantined directory with atomic write, restricted permissions, raw SHA256, request parameters, origin, peer, TLS verification outcome, UTC receipt, clock evidence, exact commit, session ID and validation result. Hash establishes integrity not exchange attestation. No ingestion into research engine or backtesting without separate approval. Failure logs bounded, no secrets, no raw rejected data persistence by default.

## Acceptance matrix (all pending)
| ID | Required evidence |
|---|---|
| TS-001 | Reject alternate host/path/method/parameters, credentials, redirects and proxy overrides; exact request contract |
| TS-002 | Controlled DNS rebinding, mixed answers, peer mismatch and resolver timeout tests |
| TS-003 | Local TLS harness rejects expired/untrusted/wrong-host certificates and downgrade |
| TS-004 | IPv4/IPv6 special-use, mapped, site-local and non-global address rejection |
| TS-005 | Actual OS enforcement: denied secret/file/process/egress access, resource exhaustion and worker escape attempts |
| TS-006 | Measured cumulative deadline, header/body limits, partial reads, retries and cleanup under stalls |
| TS-007 | Invented 12-field schema fixtures, precision, malformed JSON, volume and OHLC negatives |
| TS-008 | Clock skew, UTC alignment, boundary grace, stale/open/missing/duplicate candle negatives |
| TS-009 | Atomic quarantine, integrity mismatch, provenance and research-engine isolation tests |
| TS-010 | Missing/expired/replayed approval, shutdown, crash, kill and rollback fail closed |
| TS-011 | Exact commit dependency inventory, static/vulnerability analysis and reproducible CI; resolve critical/high findings |
| TS-012 | Adversarial integration tests in separately authorized local harness; no external calls |

## Proposed implementation authorization (unsigned)
Owner may separately authorize BTC-086 to implement a disabled adapter and invented-fixture tests on an isolated branch, with dedicated hostname design explicitly accepted or revised. No external requests, real data, credentials, deployment, Docker or spending. Local socket/TLS harness requires explicit bounded permission; no external egress. Existing gates remain unchanged unless separately approved operative governance amendment specifies exact gate changes. Before execution, verify all acceptance evidence, platform feasibility, remaining findings, exact commit, owner risk acceptance and distinct one-session execution approval. If controls cannot be met at zero cost, stop. No independent reviewer assigned; AI/CI are not independent certification. No automatic transition.

## Current decision
GO documentation only. NO-GO external adapter implementation, connectivity, authentic data, H01 backtesting, paper/live orders, withdrawals, credentials, Docker, deployment or spending. Existing spot-only, 2% daily loss, 30% exposure, first 20 live trades approval and fail-closed requirements preserved. All BTC-081 unresolved findings remain open.
