# BTC-084 — Formal Owner Governance Decision

## Evidence and status
Owner approval supplied explicitly in conversation on 2026-12-02: "I approve the exact BTC-084 Formal Owner Governance Decision presented above. Verify post-merge main CI against commit 85a7fc7e874e1a6eaf4bc61d9efb82b15e52926d. If all 566 tests pass, record my decision in an isolated BTC-084 draft PR. Preserve all runtime authorization gates and existing restrictions."

Verified main 85a7fc7e874e1a6eaf4bc61d9efb82b15e52926d; push CI 46987942404, job 143846721164: 566 tests passed in 3.290s. Approval is conversation-supplied owner evidence, not a cryptographic signature or independent review.

## Exact approved decision

I approve the BTC-083 solo-operator governance amendment proposal, commit `335fd7174b2ee678eafb6b5b4e8a0124baa25456`, as the basis for separate implementation planning only.

I acknowledge the absence of independent security review and the residual risks associated with solo-operator development and AI-assisted security analysis.

I accept the proposed compensating security requirements for future public read-only BTCUSDT spot market-data access, limited to 1h and 4h timeframes.

Independent security review status must remain truthful and incomplete.

This decision does not authorize runtime gate changes, external connectivity, Binance requests, authentic data ingestion, API credentials, backtesting, paper trading, live trading, withdrawals, Docker, deployment or spending.

Any implementation or execution must receive separate explicit authorization following the required security verification.

All existing trading risk limits and fail-closed requirements remain unchanged.

## Interpretation and next gate
GO for planning only; NO-GO for operative governance amendment, runtime changes, external adapter implementation or execution. BTC-083 session limits and expiry remain proposed, not operational approvals. No execution approval exists to start an expiry clock. Any later operative amendment must be explicitly authorized and separately reviewed; independent review must never be falsely marked complete. BTC-081 technical findings remain open where evidence is absent. A future technical design may be proposed without implementing or activating transport; separate explicit approval is required before implementation. No automatic authorization transition from this record or its merge.

Existing spot-only BTCUSDT 1h/4h, maximum daily loss 2%, maximum exposure 30%, first 20 live trades manual approval, withdrawals disabled and fail-closed shutdown remain unchanged future constraints. Invented registered fixtures only. No spending or deployment.
