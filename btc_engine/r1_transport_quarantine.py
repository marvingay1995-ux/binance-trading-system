"""Invented in-memory evidence only; no filesystem writes."""
from .r1_disabled_market_adapter import review_invented

def report(interval, now_ms, raw, attempts, *, shutdown, uncertainty_ms=0):
    evidence = review_invented(interval, now_ms, raw, attempts,
                               shutdown=shutdown, uncertainty_ms=uncertainty_ms)
    return dict(evidence, provenance="registered-invented-fixture",
                persisted=False, operationally_verified=False)

def persist(*args, **kwargs):
    raise PermissionError("quarantine persistence disabled")
