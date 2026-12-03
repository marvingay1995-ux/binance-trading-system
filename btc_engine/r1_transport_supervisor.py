"""Dormant supervisor protocol. No OS worker backend or authority is installed."""
from dataclasses import dataclass
from .r1_transport_contract import Deadline, DeadlineExpired, PolicyError
from .r1_transport_resolver import vetted
from .r1_integrated_offline_boundary import _check_gate
from .r1_disabled_market_adapter import _check_shutdown

def check_offline(shutdown, elapsed_ms):
    _check_shutdown(shutdown)
    _check_gate()
    if type(elapsed_ms) is not int or not 0 <= elapsed_ms < 5000:
        raise PermissionError("deadline")
    _check_shutdown(shutdown)

def require_isolation(*args, **kwargs):
    raise PermissionError("OS isolation not verified")

def launch(*args, **kwargs):
    raise PermissionError("worker execution disabled")


@dataclass(frozen=True)
class IsolationClaim:
    platform: str
    uid: int
    process_group: int
    environment: tuple
    peer: str
    enforced: frozenset
    memory_bytes: int = 67108864
    cpu_seconds: int = 2
    max_processes: int = 1
    max_open_files: int = 16


def validate_capabilities(claim):
    """Validate an enforcement INTERFACE declaration, not OS evidence or permission.

    A native backend must independently attest all controls in a later stage.
    Caller booleans and a structurally valid record never clear require_isolation.
    """
    needed = frozenset(("unprivileged", "process_group", "readonly_code", "private_quarantine",
        "no_project_writes", "cpu", "memory", "process_count", "default_deny_egress",
        "designated_resolver_only", "pinned_peer_443_only", "no_inherited_secrets"))
    if (type(claim) is not IsolationClaim or claim.platform != "linux"
            or type(claim.uid) is not int or claim.uid <= 0
            or type(claim.process_group) is not int or claim.process_group <= 0
            or type(claim.environment) is not tuple or claim.environment != ()
            or type(claim.enforced) is not frozenset or claim.enforced != needed
            or any(type(value) is not int for value in (claim.memory_bytes, claim.cpu_seconds,
                claim.max_processes, claim.max_open_files))
            or (claim.memory_bytes, claim.cpu_seconds, claim.max_processes, claim.max_open_files)
                != (67108864, 2, 1, 16)):
        raise PermissionError("ISOLATION_CAPABILITIES_UNAVAILABLE")
    try:
        vetted(claim.peer)
    except (TypeError, ValueError) as exc:
        raise PermissionError("ISOLATION_PEER") from exc
    return {"claim_structurally_valid": True, "os_enforcement_verified": False,
            "execution_authorized": False, "independent_review_complete": False}


def _check(shutdown, deadline, clock):
    _check_shutdown(shutdown)
    _check_gate()
    deadline.remaining(clock)


def _alive(worker):
    value = worker.is_alive()
    if type(value) is not bool:
        raise PolicyError("WORKER_ALIVE_CONTRACT")
    return value


def _cleanup(worker, deadline, clock):
    """Terminate entire backend group, escalate, join and close even on cancellation.

    A blocking/untruthful backend cannot be preempted by this Python protocol.
    No hard real-time/OS process-group claim follows from a substitute passing.
    """
    try:
        if _alive(worker):
            try:
                worker.terminate_group()
                worker.wait(max(0.0, min(0.1, deadline.ends-clock())))
            except Exception:
                worker.kill_group()
                worker.wait(max(0.0, deadline.ends-clock()))
                raise PolicyError("WORKER_TERMINATE_FAILED") from None
        if _alive(worker):
            worker.kill_group()
            worker.wait(max(0.0, deadline.ends-clock()))
        if _alive(worker):
            raise PolicyError("WORKER_GROUP_CLEANUP_FAILED")
    finally:
        worker.close()


def _supervise(worker, claim, shutdown, deadline, clock):
    validate_capabilities(claim)
    _check(shutdown, deadline, clock)
    try:
        worker.start()
        _check(shutdown, deadline, clock)
        worker.wait(deadline.remaining(clock, reserve=0.5))
        _check(shutdown, deadline, clock)
        if _alive(worker) or type(worker.exitcode) is not int or worker.exitcode != 0:
            raise PolicyError("WORKER_FAILED_OR_UNFINISHED")
        result = worker.result()
        if type(result) is not bytes or not 0 < len(result) <= 32768:
            raise PolicyError("WORKER_RESULT_BOUNDS")
        _check(shutdown, deadline, clock)
    finally:
        _cleanup(worker, deadline, clock)
    _check(shutdown, deadline, clock)
    return result
