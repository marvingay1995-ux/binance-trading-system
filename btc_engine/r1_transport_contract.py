"""Fixed request and shared limits. None of these helpers grants execution authority."""
from dataclasses import dataclass
import math
import re
from urllib.parse import urlencode
from .r1_disabled_market_adapter import request

def build(interval, now_ms, uncertainty_ms=0):
    return request(interval, now_ms, uncertainty_ms)


class PolicyError(ValueError):
    """Non-retryable policy failure; messages never contain rejected input."""


class DeadlineExpired(TimeoutError):
    pass


class TransientTimeout(TimeoutError):
    """Only a bounded transport timeout is eligible for one retry."""


def fixed_spec(spec):
    if type(spec) is not tuple or len(spec) != 5 or spec[:4] != (
            "GET", "data-api.binance.vision", 443, "/api/v3/klines"):
        raise PolicyError("REQUEST_SCOPE")
    if tuple(type(x) for x in spec[:4]) != (str, str, int, str):
        raise PolicyError("REQUEST_TYPES")
    query = spec[4]
    if (type(query) is not tuple or len(query) != 4
            or any(type(pair) is not tuple or len(pair) != 2 for pair in query)
            or tuple(pair[0] for pair in query) != ("symbol", "interval", "limit", "endTime")
            or query[0] != ("symbol", "BTCUSDT") or query[1][1] not in ("1h", "4h")
            or type(query[1][1]) is not str or type(query[2][1]) is not int or query[2][1] != 3
            or type(query[3][1]) is not int):
        raise PolicyError("REQUEST_QUERY")
    period = 3600000 if query[1][1] == "1h" else 14400000
    if not 3 * period - 1 <= query[3][1] <= 253402300799999 or (query[3][1] + 1) % period:
        raise PolicyError("REQUEST_TIME")
    return spec


def serialize(spec):
    fixed_spec(spec)
    target = "/api/v3/klines?" + urlencode(spec[4])
    return ("GET " + target + " HTTP/1.1\r\nHost: data-api.binance.vision\r\n"
            "Accept: application/json\r\nAccept-Encoding: identity\r\n"
            "Connection: close\r\n\r\n").encode("ascii")


def identifier(value, kind="session"):
    pattern = r"[0-9a-f]{32}" if kind == "session" else r"[0-9a-f]{40}"
    if type(value) is not str or re.fullmatch(pattern, value) is None:
        raise PolicyError("IDENTIFIER")
    return value


@dataclass(frozen=True)
class Deadline:
    started: float
    ends: float

    @classmethod
    def begin(cls, clock):
        value = clock()
        if type(value) not in (int, float) or not math.isfinite(value):
            raise PolicyError("MONOTONIC_CLOCK")
        return cls(value, value + 5.0)

    def remaining(self, clock, cap=None, reserve=0.0):
        now = clock()
        if (any(type(x) not in (int, float) or not math.isfinite(x)
                for x in (now, self.started, self.ends, reserve))
                or not 0 < self.ends - self.started <= 5 or now < self.started
                or not 0 <= reserve <= 5 or (cap is not None and (
                    type(cap) not in (int, float) or not math.isfinite(cap) or not 0 < cap <= 5))):
            raise PolicyError("MONOTONIC_CLOCK")
        remaining = self.ends - now - reserve
        if remaining <= 0:
            raise DeadlineExpired("DEADLINE")
        return min(remaining, cap) if cap is not None else remaining


@dataclass
class ByteBudget:
    headers: int = 0
    body: int = 0
    attempts: int = 0

    def __post_init__(self):
        self._validate()

    def _validate(self):
        if (any(type(x) is not int or x < 0 for x in (self.headers, self.body, self.attempts))
                or self.headers > 8192 or self.body > 8192 or self.attempts > 2):
            raise PolicyError("BYTE_BUDGET_STATE")

    def begin_attempt(self):
        self._validate()
        if type(self.attempts) is not int or not 0 <= self.attempts < 2:
            raise PolicyError("ATTEMPT_LIMIT")
        self.attempts += 1

    def add(self, headers=0, body=0):
        self._validate()
        if any(type(x) is not int or x < 0 for x in (headers, body)):
            raise PolicyError("BYTE_ACCOUNTING")
        self.headers += headers
        self.body += body
        if self.headers > 8192 or self.body > 8192:
            raise PolicyError("CUMULATIVE_BYTES")


def retry_allowed(error, budget, deadline, clock):
    budget._validate()
    if type(error) is not TransientTimeout or budget.attempts != 1:
        return False
    try:
        deadline.remaining(clock, reserve=0.5)
    except (DeadlineExpired, PolicyError):
        return False
    return budget.headers < 8192 and budget.body < 8192


def failure_record(error):
    """Bounded metadata only: never stringify exception arguments or response data."""
    code = {DeadlineExpired:"DEADLINE", TransientTimeout:"TRANSIENT_TIMEOUT",
            PolicyError:"POLICY_REJECTED", PermissionError:"EXECUTION_DENIED"}.get(type(error),"INTERNAL_FAILURE")
    return {"code":code, "raw_retained":False, "execution_authorized":False}
