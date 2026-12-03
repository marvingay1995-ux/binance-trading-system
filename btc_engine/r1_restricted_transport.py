"""Composed invented-only review; the external execution boundary stays denied."""
import hashlib
import json
from . import r1_transport_contract as c
from . import r1_transport_resolver as r
from . import r1_transport_tls as t
from . import r1_transport_http as h
from . import r1_transport_supervisor as s
from . import r1_transport_quarantine as q
from .r1_disabled_market_adapter import _registered_bytes
def execute(*args, **kwargs):
    raise PermissionError("BTC-088 execution disabled")


class _InventedBroker:
    def lookup_fixed(self, hostname, port, timeout):
        return (("8.8.8.8",), 5.0)


class _InventedChannel:
    def __init__(self, body):
        self.data = (b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: "
                     + str(len(body)).encode("ascii") + b"\r\nConnection: close\r\n\r\n" + body)
        self.closed = False

    def getpeername(self):
        return ("8.8.8.8", 443)

    def settimeout(self, timeout):
        if not 0 < timeout <= 3:
            raise c.PolicyError("INVENTED_TIMEOUT")

    def send(self, payload):
        return len(payload)

    def recv(self, maximum):
        chunk, self.data = self.data[:maximum], self.data[maximum:]
        return chunk

    def close(self):
        self.closed = True


class _InventedWorker:
    """In-process lifecycle substitute, never a native process or OS attestation."""
    exitcode = 0

    def __init__(self, value):
        self.value = value

    def start(self):
        pass

    def wait(self, timeout):
        pass

    def is_alive(self):
        return False

    def result(self):
        return self.value

    def close(self):
        pass


def review_fixture(interval, *, shutdown, session, commit):
    """No IO factories, URL override, context injection or authority input accepted.

    Integrates fixed request, broker pin, TLS policy, stream, supervisor and
    quarantine serialization using the registered literal only. Native socket/
    TLS and OS isolation are NOT exercised or operationally verified.
    """
    clock = lambda: 0.0
    deadline = c.Deadline.begin(clock)
    s._check(shutdown, deadline, clock)
    c.identifier(session)
    c.identifier(commit, "commit")
    spec = c.build(interval, 1440006000)
    resolution = r.RestrictedResolver().lookup(_InventedBroker(), deadline, clock)
    raw = _registered_bytes(interval)
    channel = _InventedChannel(raw)
    r.verify_peer(channel, resolution.answers[0], resolution, clock)
    t.validate_policy(spec[1], True, True, "TLSv1.3")
    ledger = c.ByteBudget()
    result = h._exchange(channel, spec, deadline, clock, ledger,
                         lambda: s._check(shutdown, deadline, clock))
    attempts = ((0, 0, 0, ledger.headers, ledger.body, "success"),)
    bundle = q._bundle(interval, result, attempts, shutdown, session, commit)
    # A structurally valid claim does not authorize a native backend.
    required = frozenset(("unprivileged", "process_group", "readonly_code", "private_quarantine",
        "no_project_writes", "cpu", "memory", "process_count", "default_deny_egress",
        "designated_resolver_only", "pinned_peer_443_only", "no_inherited_secrets"))
    claim = s.IsolationClaim("linux", 1000, 1, (), resolution.answers[0], required)
    supervised = s._supervise(_InventedWorker(bundle), claim, shutdown, deadline, clock)
    s._check(shutdown, deadline, clock)
    return {"session":session, "commit":commit, "bundle_sha256":hashlib.sha256(supervised).hexdigest(),
            "raw_sha256":hashlib.sha256(result).hexdigest(), "headers":ledger.headers,
            "body":ledger.body, "attempts":ledger.attempts, "channel_closed":channel.closed,
            "provenance":json.loads(supervised)["content"]["metadata"],
            "external_execution":False, "persisted":False, "operational_controls_verified":0}
