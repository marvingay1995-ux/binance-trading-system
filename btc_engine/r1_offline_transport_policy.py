"""Pure offline policy simulation. No client, resolver, sockets or execution hooks."""
from ipaddress import ip_address
from dataclasses import dataclass

HOST = "api.binance.com"
PATH = "/api/v3/klines"
MAX_BYTES = 8192
MAX_ATTEMPTS = 2
CONNECT_MS = 2000
READ_MS = 3000
TOTAL_MS = 5000


@dataclass(frozen=True)
class RequestSpec:
    method: str
    scheme: str
    host: str
    port: int
    path: str
    query: tuple


def build_request(interval):
    """Return inert metadata, not a network-capable request."""
    if type(interval) is not str or interval not in ("1h", "4h"):
        raise ValueError("INTERVAL_DENIED")
    return RequestSpec("GET", "https", HOST, 443, PATH,
                       (("symbol", "BTCUSDT"), ("interval", interval), ("limit", "3")))


def validate_request(spec):
    if type(spec) is not RequestSpec:
        raise PermissionError("REQUEST_DENIED")
    if any(type(v) is not str for v in (spec.method, spec.scheme, spec.host, spec.path)):
        raise PermissionError("REQUEST_DENIED")
    if type(spec.port) is not int or type(spec.query) is not tuple:
        raise PermissionError("REQUEST_DENIED")
    if any(type(pair) is not tuple or len(pair) != 2 or
           any(type(v) is not str for v in pair) for pair in spec.query):
        raise PermissionError("REQUEST_DENIED")
    if spec not in (build_request("1h"), build_request("4h")):
        raise PermissionError("REQUEST_DENIED")


def _address(value):
    if type(value) is not str or len(value) > 45 or "%" in value:
        raise PermissionError("ADDRESS_DENIED")
    try:
        addr = ip_address(value)
    except ValueError:
        raise PermissionError("ADDRESS_DENIED") from None
    if (not addr.is_global or addr.is_multicast or addr.is_reserved
            or addr.is_loopback or addr.is_link_local or addr.is_unspecified
            or getattr(addr, "ipv4_mapped", None) is not None
            or getattr(addr, "sixtofour", None) is not None
            or getattr(addr, "teredo", None) is not None):
        raise PermissionError("ADDRESS_DENIED")
    return addr


def simulate_transport(spec, *, answers, peer, tls_verified, tls_hostname,
                       status, redirected, content_type, encoding, byte_count,
                       connect_ms, read_ms, attempt, total_ms, shutdown):
    """Check invented metadata only; success never grants network permission."""
    if shutdown is not False:
        raise PermissionError("SHUTDOWN")
    validate_request(spec)
    if type(answers) is not tuple or not 1 <= len(answers) <= 8:
        raise PermissionError("DNS_DENIED")
    resolved = tuple(_address(a) for a in answers)
    if _address(peer) not in resolved:
        raise PermissionError("PEER_MISMATCH")
    if tls_verified is not True or type(tls_hostname) is not str or tls_hostname != HOST:
        raise PermissionError("TLS_DENIED")
    if redirected is not False or type(status) is not int or status != 200:
        raise PermissionError("STATUS_OR_REDIRECT_DENIED")
    if (type(content_type) is not str or content_type != "application/json"
            or type(encoding) is not str or encoding != "identity"):
        raise PermissionError("CONTENT_DENIED")
    for value, lower, upper in (
        (byte_count, 1, MAX_BYTES), (connect_ms, 0, CONNECT_MS),
        (read_ms, 0, READ_MS), (attempt, 1, MAX_ATTEMPTS),
        (total_ms, 0, TOTAL_MS),
    ):
        if type(value) is not int or not lower <= value <= upper:
            raise PermissionError("RESOURCE_LIMIT")
    if connect_ms + read_ms > total_ms:
        raise PermissionError("RESOURCE_LIMIT")
    return {"synthetic_policy_passed": True, "network_authorized": False,
            "authentic_data_authorized": False, "order_authorized": False}


def execute_transport(*args, **kwargs):
    """No execution path, even if simulated policy passes."""
    raise PermissionError("BTC079_EXTERNAL_TRANSPORT_NO_GO")
