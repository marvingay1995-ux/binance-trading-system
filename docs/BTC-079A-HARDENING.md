# BTC-079A — Offline hardening

PR #70 baseline CI: 533 tests passed, run 46982129618. Added pure sequence validation for cumulative invented timing, attempt count and measured synthetic bytes. Only a timeout can precede a final success. Explicit conservative special-use exclusions supplement ipaddress. Security checks use fixed literals rather than mutable exported constants; arbitrary in-process code modification remains outside the threat boundary.

F079-01: cumulative sequence model added; no real scheduler or persistent retry state. F079-02: invented timing only, real monotonic deadline enforcement outstanding. F079-03/04: real TLS and connection-time DNS pinning outstanding. F079-05: synthetic byte lengths measured in sequence model; real streaming cap outstanding. F079-06: explicit exclusions added, not a complete egress policy. F079-07: process isolation outstanding. F079-08: exported constant mutation no longer changes fixed checks; not tamper-proof Python.

Sequence model is a separate offline utility, not integrated real transport or a replacement for the single-attempt metadata validator. No authentic payloads, network calls, credentials, backtesting, orders, deployment or spending authorized. Execution remains unconditionally denied. Independent review remains outstanding. Full CI required before merge.
