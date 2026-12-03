"""Pure answer and peer validation; resolver execution deferred."""
from .r1_disabled_market_adapter import public_address
from ipaddress import ip_address, ip_network

def vetted(value):
    result = public_address(value)
    if any(ip_address(result) in ip_network(n) for n in
           ("192.31.196.0/24", "192.52.193.0/24", "192.175.48.0/24", "2620:4f:8000::/48")):
        raise ValueError("special purpose")
    return result

def pin(answers, peer):
    if type(answers) is not tuple or not 1 <= len(answers) <= 8:
        raise ValueError("answers")
    approved = tuple(vetted(x) for x in answers)
    actual = vetted(peer)
    if actual not in approved:
        raise ValueError("peer mismatch")
    return actual

def resolve(*args, **kwargs):
    raise PermissionError("resolver execution disabled")
