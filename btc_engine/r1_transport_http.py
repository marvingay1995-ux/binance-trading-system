"""Incremental bounded HTTP/1.1 identity parser and dormant channel IO."""
import re
from .r1_disabled_market_adapter import simulate_budget
from .r1_transport_contract import ByteBudget, PolicyError, TransientTimeout, serialize, retry_allowed

def parse(raw):
    parser = IncrementalResponse(ByteBudget())
    parser.feed(raw)
    return parser.finish()

def budget(attempts, retry_delay_ms=0, cleanup_ms=0):
    return simulate_budget(attempts, retry_delay_ms=retry_delay_ms, cleanup_ms=cleanup_ms)

def transmit(*args, **kwargs):
    raise PermissionError("HTTP execution disabled")


class IncrementalResponse:
    def __init__(self, accounting):
        if type(accounting) is not ByteBudget:
            raise PolicyError("BYTE_BUDGET")
        self.accounting = accounting
        self._head = bytearray()
        self._body = bytearray()
        self._length = None
        self._failed = False
        self._finished = False

    def feed(self, chunk):
        if self._failed or self._finished:
            raise PolicyError("HTTP_TERMINAL")
        try:
            self._feed(chunk)
        except BaseException:
            self._failed = True
            raise

    def _feed(self, chunk):
        if type(chunk) is not bytes or not chunk or len(chunk) > 16384:
            raise PolicyError("HTTP_CHUNK")
        if self._length is None:
            old = len(self._head)
            if old + len(chunk) > 16384:
                raise PolicyError("HTTP_ENVELOPE_LIMIT")
            combined = bytes(self._head) + chunk
            index = combined.find(b"\r\n\r\n")
            if index < 0:
                self.accounting.add(headers=len(chunk))
                if len(combined) >= 8192:
                    raise PolicyError("HTTP_HEADERS_LIMIT")
                self._head.extend(chunk)
                return
            boundary = index + 4
            self.accounting.add(headers=boundary - old)
            if boundary > 8192:
                raise PolicyError("HTTP_HEADERS_LIMIT")
            self._parse_headers(combined[:index])
            self._head.clear()
            chunk = combined[boundary:]
        if chunk:
            self.accounting.add(body=len(chunk))
            if len(self._body) + len(chunk) > self._length:
                raise PolicyError("HTTP_EXTRA_BODY")
            self._body.extend(chunk)

    def _parse_headers(self, head):
        lines = head.split(b"\r\n")
        if lines[0] != b"HTTP/1.1 200 OK":
            raise PolicyError("HTTP_STATUS")
        if len(lines) > 65:
            raise PolicyError("HTTP_HEADER_COUNT")
        headers = {}
        for line in lines[1:]:
            name, sep, value = line.partition(b":")
            if (not sep or re.fullmatch(rb"[!#$%&'*+.^_`|~0-9A-Za-z-]{1,64}", name) is None
                    or any(byte < 32 or byte > 126 for byte in value)):
                raise PolicyError("HTTP_HEADER_SYNTAX")
            name = name.lower()
            if name in headers:
                raise PolicyError("HTTP_DUPLICATE_HEADER")
            headers[name] = value.strip(b" ")
        length = headers.get(b"content-length", b"")
        if (re.fullmatch(rb"[1-9][0-9]{0,3}", length) is None or int(length) > 8192
                or headers.get(b"content-type") != b"application/json"
                or headers.get(b"content-encoding", b"identity") != b"identity"
                or b"transfer-encoding" in headers or b"trailer" in headers
                or headers.get(b"connection", b"close").lower() != b"close"):
            raise PolicyError("HTTP_FRAMING")
        self._length = int(length)

    def finish(self):
        if self._failed or self._finished or self._length is None or len(self._body) != self._length:
            self._failed = True
            raise PolicyError("HTTP_TRUNCATED_OR_TERMINAL")
        self._finished = True
        return bytes(self._body)


def _exchange_open(channel, spec, deadline, clock, accounting, check):
    """Bounded IO only; its caller owns channel cleanup."""
    try:
        accounting.begin_attempt()
        check()
        payload = serialize(spec)
        sent = 0
        send_ends = min(deadline.ends - 0.5, clock() + 2.0)
        while sent < len(payload):
            check()
            timeout = min(deadline.remaining(clock, reserve=0.5), send_ends - clock())
            if timeout <= 0:
                raise TransientTimeout("HTTP_SEND_TIMEOUT")
            channel.settimeout(timeout)
            count = channel.send(payload[sent:])
            if type(count) is not int or not 0 < count <= len(payload) - sent:
                raise PolicyError("HTTP_SEND")
            sent += count
            deadline.remaining(clock, reserve=0.5)
        read_ends = min(deadline.ends - 0.5, clock() + 3.0)
        parser = IncrementalResponse(accounting)
        while True:
            check()
            timeout = min(deadline.remaining(clock, reserve=0.5), read_ends - clock())
            if timeout <= 0:
                raise TransientTimeout("HTTP_READ_TIMEOUT")
            channel.settimeout(timeout)
            maximum = min(1024, 16384 - accounting.headers - accounting.body + 1)
            if maximum <= 0:
                raise PolicyError("HTTP_CUMULATIVE_BYTES")
            chunk = channel.recv(maximum)
            deadline.remaining(clock, reserve=0.5)
            if type(chunk) is not bytes or len(chunk) > maximum:
                raise PolicyError("HTTP_READ_CONTRACT")
            if not chunk:
                check()
                return parser.finish()
            parser.feed(chunk)
    except TimeoutError as exc:
        if type(exc) is not TransientTimeout:
            from .r1_transport_contract import DeadlineExpired
            if isinstance(exc, DeadlineExpired):
                raise
        raise TransientTimeout("HTTP_TIMEOUT") from exc


def _attempt_closes(channels, offset=0):
    """Attempt every close once; retain only bounded fixed-code evidence.

    None acknowledges the channel API's close contract, not OS verification.
    Never inspect/format secondary exceptions or call request code here.
    """
    failures = []
    for index, channel in enumerate(channels, offset):
        try:
            if channel.close() is not None:
                failures.append((index, "CLOSE_UNCONFIRMED"))
        except BaseException:
            failures.append((index, "CLOSE_FAILED"))
    return tuple(failures)


def _report_cleanup(evidence, primary):
    if not evidence:
        return
    if primary is not None and not isinstance(primary, TransientTimeout):
        try:
            BaseException.__setattr__(primary, "cleanup_failures", evidence)
            return  # the caller's pending bare raise preserves object/traceback
        except BaseException:
            pass
    failure = PolicyError("HTTP_CLEANUP_UNCONFIRMED")
    failure.cleanup_failures = evidence
    # A timeout with failed cleanup must cease to be retry-eligible. Preserve it
    # as cause instead; successful execution must never hide a cleanup failure.
    raise failure from primary


def _exchange(channel, spec, deadline, clock, accounting, check):
    """Standalone ownership wrapper; no inner/outer double close."""
    primary = None
    try:
        return _exchange_open(channel, spec, deadline, clock, accounting, check)
    except BaseException as exc:
        primary = exc
        raise
    finally:
        _report_cleanup(_attempt_closes((channel,)), primary)


def _exchange_sequence(channels, spec, deadline, clock, accounting, check, resolution):
    """Dormant bounded retry coordinator; same immutable pin and byte ledger.

    Receives already established channels, never a factory or authority token.
    All channels close, including unused ones. No retry for policy, certificate,
    status, cancellation, expiry or ambiguous non-timeout failures.
    """
    from .r1_transport_resolver import verify_peer
    if type(channels) is not tuple or not 1 <= len(channels) <= 2:
        raise PolicyError("ATTEMPT_CHANNELS")
    primary = None
    close_attempted = 0
    cleanup_failures = ()
    try:
        for index, channel in enumerate(channels):
            check()
            verify_peer(channel, resolution.answers[0], resolution, clock)
            try:
                return _exchange_open(channel,spec,deadline,clock,accounting,check)
            except TransientTimeout as exc:
                # Release this attempt BEFORE considering retry. A failed close
                # aborts the sequence; the outer finally still closes unused IO.
                cleanup_failures += _attempt_closes((channel,), index)
                close_attempted = index + 1
                if cleanup_failures:
                    raise
                if index + 1 >= len(channels) or not retry_allowed(exc,accounting,deadline,clock):
                    raise
    except BaseException as exc:
        primary = exc
        raise
    finally:
        cleanup_failures += _attempt_closes(channels[close_attempted:], close_attempted)
        _report_cleanup(cleanup_failures, primary)
