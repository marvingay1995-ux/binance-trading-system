# BTC-082 — Security governance and independent review resolution

## Baseline and scope
Main b8dee0c6e2096dc85407fc68c0538611d190cced; push CI 46985820963, job 143839105842: 563 tests passed in 3.449s. BTC-081 evidence register remains authoritative for unresolved technical findings. Owner operates alone; no independent reviewer is assigned. No budget or spending authorized. This document evaluates alternatives only; it neither amends governance nor grants permissions.

## Alternatives
| Option | Benefit | Limitation | Current disposition |
|---|---|---|---|
| Qualified independent volunteer | Can satisfy independent review if competent and conflict-free | Availability and quality uncertain | Preferred first attempt; no engagement authorized |
| Paid independent reviewer | Defined scope and accountability | Cost and procurement | Deferred; no spending |
| AI-assisted and automated analysis | Repeatable evidence, low marginal cost | Not independent human approval; incomplete coverage | Supplement only |
| Formal solo-operator amendment | May permit a narrowly scoped future risk decision | Removes independent assurance; owner bears residual risk | Proposal only; separate explicit owner decision required |

Recommendation: retain the current gate while seeking a qualified volunteer. If unavailable, present a separately reviewed, narrowly bounded amendment proposal; do not mark independent review complete when it is not. No alternative is selected or approved by this PR.

## Compensating controls proposed for a future amendment
| Control | Required evidence before any future execution decision |
|---|---|
| Scope isolation | Fixed BTCUSDT 1h/4h public GET only, no credentials, orders or arbitrary URLs; reviewed exact commit |
| Egress and transport | Actual DNS/peer binding, TLS verification, redirect denial, public IP policy, bounded streaming and retry budgets; adversarial tests |
| Process isolation | OS-enforced least privilege, no secrets, restricted filesystem and egress, measured resource limits and kill tests |
| Data integrity | Provenance, exact Decimal, timestamp and closed-candle checks, rejection of malformed/stale data |
| Change control | Isolated PR, reproducible tests, dependency inventory and vulnerability/static analysis, exact-head and post-merge CI |
| Operational control | Default deny, explicit per-stage approval, bounded session, shutdown test, audit log and rollback |
| Residual risk | Written owner acceptance identifying unmitigated findings and lack of independent assurance |

These are proposed requirements, not verified controls. Existing BTC-081 findings remain open where actual evidence is absent. AI review, CI and owner self-review are not independent certification.

## Independent review acceptance
Reviewer must be competent in Python, network security and process isolation, independent of implementation and disclose conflicts. Record identity with consent, reviewed commit, scope, methods, findings, severity, evidence, limitations and disposition. Critical/high findings must be resolved and retested before approval; unresolved lower findings require documented disposition. A review report does not itself authorize implementation or execution. No reviewer contacted or assigned here.

## Owner decision template (unsigned, non-operative)
Choose A retain existing gate and seek reviewer; B defer project at offline boundary; C request a separate governance amendment proposal for public read-only data only. Record rationale, residual risks, scope, expiry/review trigger, evidence and exact commit. C is not approval of an amendment. No automatic permission transition; any later amendment and any implementation/execution authorization must be separate explicit decisions. Never falsify independent-review status.

## Decision
GO for offline documentation and regression evidence only. NO-GO for external adapter implementation, authentic market data, Binance requests, credentials, H01 backtesting, paper/live trading, orders, withdrawals, Docker, deployment or spending. Existing spot-only, BTCUSDT 1h/4h, daily loss 2%, exposure 30%, first 20 live trades approval and fail-closed shutdown remain unchanged future constraints. No runtime gate changes.
