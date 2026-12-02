# BTC-083 — Formal solo-operator governance amendment proposal

Status: PROPOSED / UNSIGNED / NON-OPERATIVE. Owner selected Option C for evaluation only, not amendment approval. Verified baseline main 8517995fbb51a68c9f4d9f5144c4b8e32b49d2bd, push CI 46987203596, job 143844086383: 566 tests passed in 3.831s. BTC-081 findings and BTC-082 restrictions remain in force.

## Proposed amendment text (not adopted)
For a separately authorized public read-only BTCUSDT market-data project, the owner may consider replacing the prerequisite of independent human review with a distinct, documented solo-operator risk acceptance pathway. Independent review status must remain truthful and false until actually completed. The alternative pathway must never be represented as independent certification. All other existing gates remain mandatory. No permission arises from this proposal, its merge, or even a future governance approval alone. A later separately authorized implementation must explicitly define any gate changes, and execution must require another separate approval after verification. No extension to trading, account access or other projects.

## Proposed scope and limits
Fixed HTTPS GET api.binance.com:443 /api/v3/klines, BTCUSDT spot, 1h/4h only. No credentials, arbitrary URLs, redirects, orders, account access, leverage, withdrawals, deployment, continuous operation or spending. Initial future execution proposal: one manually initiated session, at most two HTTP attempts total, no more than 3 candles per response, 8192 response bytes, 2s connect/3s read and 5s cumulative deadline. These conservative proposed limits require separate technical review and owner approval; no network execution is authorized here.

## Stage gates
1. Proposal review: verify documentation and offline CI only.
2. Separate owner decision: accept/reject/revise exact proposal commit, rationale, residual risks and expiry. No runtime permission.
3. Separate implementation authorization: define exact changes and offline-only testing; existing gates stay closed until explicitly amended in a separately reviewed change.
4. Evidence review: actual transport, DNS/peer binding, TLS, public address exclusions, streaming limits, deadlines, retry limits, OS-enforced isolation, no secrets, data provenance/finality, shutdown, rollback, dependency and static analysis, adversarial tests and exact-commit CI. Resolve critical/high findings; document remaining findings. Local controlled testing requires its own approved scope.
5. Separate execution decision: exact verified commit, approved bounded session and limits, audit destination, stop conditions and expiry. No automatic transition or implied permission.
6. Review session evidence offline. No subsequent collection, backtesting, paper or live trading without separate authorization.

## Residual risks and revocation
Solo review lacks independent challenge and may miss design flaws, malicious dependencies, environment misconfiguration or model-generated errors. CI does not prove actual security. BTC-081 unresolved findings remain open. Any future approval must expire after one session or 30 days from approval, whichever comes first (proposed maximum), and be revoked on code/configuration change, unexpected network behavior, failed validation, resource overrun, unresolved critical/high finding or shutdown request. Fail closed, preserve non-secret audit evidence and require new approval. No secrets or sensitive account data in logs.

## Owner decision record — unsigned
Decision: pending. Options: approve proposal for separate implementation planning only / reject / revise. Record exact proposal commit, owner rationale, accepted residual risks, scope, expiry, evidence and explicit exclusions. No independent reviewer assigned. No approval inferred from selection of Option C or merging this document.

## Current operative decision
Offline invented fixtures only. No change to runtime code or authorization gates. No external adapter implementation, Binance requests, authentic data, credentials, H01 backtesting, paper/live trading, orders, withdrawals, Docker, deployment or spending. Future spot-only constraints remain 2% daily loss, 30% exposure, first 20 live trades manually approved, fail-closed shutdown. This proposal grants zero capital exposure and zero external permissions.
