"""Pure request contract; no execution authority."""
from .r1_disabled_market_adapter import request

def build(interval, now_ms, uncertainty_ms=0):
    return request(interval, now_ms, uncertainty_ms)
