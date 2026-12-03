"""Dormant broker resolution and numeric-only dialling; public resolve stays denied."""
from dataclasses import dataclass
import math
import socket
from .r1_transport_contract import PolicyError, TransientTimeout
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


ADDRESS_POLICY_VERSION = "BTC088A-global-special-use-v1"


def validate_answers(answers):
    if type(answers) is not tuple or not 1 <= len(answers) <= 8:
        raise PolicyError("DNS_ANSWER_COUNT")
    try:
        vetted_answers = tuple(vetted(answer) for answer in answers)
    except (TypeError, ValueError) as exc:
        raise PolicyError("DNS_NON_GLOBAL_OR_SPECIAL") from exc
    if len(set(vetted_answers)) != len(vetted_answers):
        raise PolicyError("DNS_DUPLICATE")
    return vetted_answers


@dataclass(frozen=True)
class ResolutionPin:
    answers: tuple
    expires: float
    policy_version: str = ADDRESS_POLICY_VERSION

    def validate(self, clock):
        validate_answers(self.answers)
        now = clock()
        if (self.policy_version != ADDRESS_POLICY_VERSION or type(now) not in (int, float)
                or not math.isfinite(now) or type(self.expires) not in (int, float)
                or not math.isfinite(self.expires) or now >= self.expires):
            raise PolicyError("DNS_PIN_EXPIRED_OR_CHANGED")


class RestrictedResolver:
    """One fixed-host lookup through a supervisor-designated broker, never system DNS.

    Broker interface is an IO dependency, not authorization. No production broker is
    installed. Retry does not re-resolve; a session's immutable pin is reused.
    """
    def __init__(self):
        self._used = False

    def lookup(self, broker, deadline, clock):
        if self._used:
            raise PolicyError("DNS_REBINDING_LOOKUP_DENIED")
        self._used = True
        timeout = deadline.remaining(clock, cap=2.0, reserve=0.5)
        try:
            answers, expires = broker.lookup_fixed("data-api.binance.vision", 443, timeout)
        except TimeoutError as exc:
            raise TransientTimeout("DNS_TIMEOUT") from exc
        deadline.remaining(clock, reserve=0.5)
        pin = ResolutionPin(validate_answers(answers), expires)
        pin.validate(clock)
        if pin.expires > deadline.ends:
            pin = ResolutionPin(pin.answers, deadline.ends)
        return pin


def verify_peer(channel, selected, resolution, clock):
    resolution.validate(clock)
    if selected not in resolution.answers:
        raise PolicyError("DNS_UNPINNED_ADDRESS")
    peer = channel.getpeername()
    if (type(peer) is not tuple or len(peer) not in (2, 4)
            or type(peer[1]) is not int or peer[1] != 443):
        raise PolicyError("PEER_ENDPOINT")
    try:
        actual = vetted(peer[0])
    except (TypeError, ValueError) as exc:
        raise PolicyError("PEER_ADDRESS") from exc
    if actual != selected or (len(peer) == 4 and peer[3] != 0):
        raise PolicyError("PEER_PIN_MISMATCH")
    return actual


def _connect_numeric(resolution, deadline, clock):
    """Native implementation, dormant and never called in authorized offline tests.

    Only the first vetted literal is used; no fallback, proxy or re-resolution.
    Tests patch socket.socket with an offline substitute, not a local socket.
    """
    resolution.validate(clock)
    selected = resolution.answers[0]
    address = ip_address(selected)
    family = socket.AF_INET if address.version == 4 else socket.AF_INET6
    channel = socket.socket(family, socket.SOCK_STREAM, socket.IPPROTO_TCP)
    try:
        channel.settimeout(deadline.remaining(clock, cap=2.0, reserve=0.5))
        channel.connect((selected, 443) if address.version == 4 else (selected, 443, 0, 0))
        deadline.remaining(clock, reserve=0.5)
        verify_peer(channel, selected, resolution, clock)
        return channel
    except BaseException as exc:
        channel.close()
        if type(exc) is TimeoutError:
            raise TransientTimeout("CONNECT_TIMEOUT") from exc
        raise

def resolve(*args, **kwargs):
    raise PermissionError("resolver execution disabled")
