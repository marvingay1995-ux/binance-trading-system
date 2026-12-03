"""Offline strict HTTP envelope parser, no stream or socket execution."""
from .r1_disabled_market_adapter import simulate_budget

def parse(raw):
    if type(raw) is not bytes or len(raw) > 16384:
        raise ValueError("envelope")
    head, sep, body = raw.partition(b"\r\n\r\n")
    if not sep or len(head)+4 > 8192 or not 0 < len(body) <= 8192:
        raise ValueError("size")
    lines = head.split(b"\r\n")
    if lines[0] != b"HTTP/1.1 200 OK":
        raise ValueError("status")
    headers = {}
    for line in lines[1:]:
        key, colon, value = line.partition(b": ")
        key = key.lower()
        if not colon or key in headers or key not in (b"content-type", b"content-length", b"content-encoding"):
            raise ValueError("header")
        headers[key] = value
    if (headers.get(b"content-type") != b"application/json"
            or headers.get(b"content-encoding", b"identity") != b"identity"
            or headers.get(b"content-length") != str(len(body)).encode("ascii")):
        raise ValueError("framing")
    return body

def budget(attempts, retry_delay_ms=0, cleanup_ms=0):
    return simulate_budget(attempts, retry_delay_ms=retry_delay_ms, cleanup_ms=cleanup_ms)

def transmit(*args, **kwargs):
    raise PermissionError("HTTP execution disabled")
