# BTC-080 — Integrated offline execution boundary

Verified main baseline 2640a6686d223305b3e6c9c99cf7697e2da56064, run 46982657955, 540 tests passed in 6.375s.

New integrated sequence checks request metadata, simulated transport, cumulative budgets, pinned final bytes, existing exact Decimal parser and existing authorization decision. Retry timeout is an invented empty-body event with otherwise valid metadata. No arbitrary response admission. Fixed worker uses spawn, one-way local pipe, 64-byte digest result, five-second join and one-second kill cleanup. Parent independently computes expected report. No caller payload or callback crosses worker boundary. Ten regression methods added.

This is process separation, not OS sandboxing. Worker startup, IPC framing and cleanup are not hard real-time guarantees. No OS egress, filesystem, credential or resource isolation is established. The parent also parses fixed fixtures. No persistent retry state, actual TLS/DNS, real streaming limits or independent review. Authorization check relies on existing decision function; future review should pin required key schema. No actual network requests, authentic data, credentials, backtesting, paper/live orders, Docker, deployment or spending. Existing gates unchanged. Draft pending CI and review.
