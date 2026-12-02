# BTC-078 — Remediation validation and solo-operator security gate review

Baseline: main merge 6c0c06e2cbe3de4b02544e80576b9c9551be67c3, PR #68. Push workflow 46978342419, job 143812083192: 518 tests, 2.666 seconds, OK. PR-head workflow 46977792400 also passed 518 tests. These are verified baseline results, not BTC-078 CI.

## Findings disposition
- F076-01: mitigated at both examined runtime gateways by pinned admission; private structural utility remains deliberately untrusted. Added regression checks that rejected bytes never reach structural parsing and both gateways invoke the pinned entry. Not a full repository-wide call-site audit.
- F076-02: outstanding. No transport implemented or authorized.
- F076-03: exact decimal comparison mitigated for synthetic data; added sub-float-resolution OHLC regression. Fixed synthetic clock intentionally retained and override denial tested. Authentic timestamp/finality remains unresolved.
- F076-04: outstanding. Same-process arbitrary code execution and monkeypatching are outside the protection offered by hashes; no isolation claim.
- F076-05: exact BTC-077 merge push CI verified above.
- F076-06: independent reviewer remains unassigned. Owner and AI-assisted checks do not constitute independent approval.

## Solo-operator workflow
Pin source SHA, record scope, review changes, execute offline negative controls and full CI, record exact head and merge CI evidence, reconcile residual risks. Owner may accept offline changes; cannot self-certify independent review. Do not alter the existing independent-review gate without a separately explicit governance decision. No real-data permission follows from any governance change alone.

## Future read-only adapter acceptance requirements (design constraints only)
Separate explicit owner authorization and existing independent-review gate before external-data work. Fixed approved HTTPS origin and GET-only endpoint, BTCUSDT 1h/4h only, no arbitrary URL or redirect, no credentials or order methods. Verify TLS and hostname, control DNS and resolved destinations against private/link-local/loopback addresses and rebinding, bound connection/read time, response bytes and decompression, enforce status/content-type, bounded retries and rate limits, fail closed on malformed data, stale or incomplete candles, and record provenance. Exact decimal and exchange timestamp/finality design requires review. Define process isolation and least privilege before any authentic ingestion. No network client or external requests introduced here.

## Decision
GO for offline invented-fixture regression tests only. NO GO for external JSON, genuine Binance data, network access, credentials, H01/backtesting, paper/testnet/live orders, Docker, deployment and spending. BTC-078 is not independent sign-off. Merge only after full CI and review of the added negative controls.
