# BTC-077 — Solo-operator remediation

Scope: owner approved offline remediation only. No external JSON, Binance requests, credentials, backtesting, paper/testnet/live orders, deployment, Docker or spending.

- F076-01: pin verification at a dedicated restricted parser entry used by both runtime gateways; structural utility remains untrusted for invented negative tests. BTC-077A corrects the layer conflation responsible for 19 CI errors. No external admission.
- F076-02: deferred; no transport implementation authorized. Future separately approved design must cover TLS verification, destination allowlisting, DNS/SSRF, redirects, bounded bodies and decompression, timeouts, retries and rate limits.
- F076-03: exact Decimal validation of bounded ASCII fixed-point strings replaces float validation. Fixed synthetic clock retained intentionally; authentic candle finality remains unresolved.
- F076-04: residual same-process arbitrary code execution risk remains. Pins are not isolation. Future isolation design needs separate review.
- F076-05: BTC-076 merge ff6142efd7217517f97d8bb1280c4298577575d9 push workflow 45422582072 and tests job 138545816682 returned success. This verifies that baseline, not BTC-077 or every historical merge.
- F076-06: solo operator may implement, run tests and record evidence; cannot self-certify independence. AI-assisted review is not independent sign-off. Existing independent-review and separate owner authorization gates remain unchanged. Any alternative governance policy requires explicit owner decision and must not be represented as independent review.

Merge only after required CI and regression review. No claim of completed independent review, profitability or external-data readiness. NO GO remains.
