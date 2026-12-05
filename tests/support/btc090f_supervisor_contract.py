"""In-memory supervisor contract for invented fixtures only."""

import re
from dataclasses import dataclass, field
from enum import Enum

SECOND = 1_000_000_000
BUDGET = 5 * SECOND
MAX_EVIDENCE_AGE = 30 * SECOND
CONTROLS = frozenset({
    "external_egress_denied", "loopback_only", "unprivileged", "process_group",
    "cpu_limit", "memory_limit", "pid_limit", "readonly_source", "private_scratch",
    "syscall_policy", "no_secrets", "closed_inherited_descriptors",
})


@dataclass(frozen=True)
class Evidence:
    commit: str
    configuration: str
    observed_ns: int
    confirmed: frozenset[str]
    denied: frozenset[str] = frozenset()
    origin: str = "simulated"
    session: str = "offline-session"


@dataclass
class ScriptedWorker:
    """Caller-owned fixture inputs and a mirror of the model-owned event log."""

    launch: object = True
    execution: object = "complete"
    terminate: object = True
    reap: object = True
    residuals: object = (0, 0)
    fault_at: str = ""
    fault_kind: str = "exception"
    events: list[str] = field(default_factory=list, init=False)


@dataclass(frozen=True)
class Outcome:
    status: str
    cleanup_confirmed: bool = False
    events: tuple[str, ...] = ()
    cleanup_issues: tuple[str, ...] = ()
    residual_counts: tuple[int, int] | None = None
    operational_controls_verified: int = field(default=0, init=False)
    simulated: bool = field(default=True, init=False)


class Refusal(Exception):
    """An untrusted exception type retained for the original reproduction."""


class _Failure(Enum):
    INVALID_WORKER = "invalid_worker"
    INVALID_SCRIPT = "invalid_script"
    MISSING_EVIDENCE = "missing_or_invalid_evidence"
    MALFORMED_EVIDENCE = "malformed_evidence"
    IDENTITY_MISMATCH = "identity_mismatch"
    EVIDENCE_TIME = "evidence_outside_time_window"
    CONTRADICTORY_EVIDENCE = "contradictory_evidence"
    EGRESS_UNVERIFIED = "egress_unverified"
    UNVERIFIED_RESTRICTIONS = "worker_restrictions_unverified"
    INVALID_SHUTDOWN = "invalid_shutdown"
    SHUTDOWN = "shutdown"
    INVALID_CLOCK = "invalid_clock"
    DEADLINE = "deadline"
    INVALID_LAUNCH = "invalid_launch_result"
    INVALID_RESPONSE = "invalid_worker_result"
    TERMINATION = "terminate_unconfirmed"
    REAP = "reap_unconfirmed"
    RESIDUALS = "residuals_unconfirmed"
    EXCEPTION = "model_exception"
    INTERRUPTED = "interrupted"


class _Reject(Exception):
    def __init__(self, failure):
        self.failure = failure


def _sample(callback):
    try:
        return callback()
    except Exception:
        # Even an exception that looks model-owned is external to this boundary.
        raise _Reject(_Failure.EXCEPTION) from None


def _identity(value, size):
    return type(value) is str and len(value) == size and re.fullmatch(
        "[0-9a-f]+", value
    ) is not None


def _control_set(value):
    return type(value) is frozenset and all(type(control) is str for control in value)


def _snapshot(evidence, commit, configuration, session):
    if type(evidence) is not Evidence:
        raise _Reject(_Failure.MISSING_EVIDENCE)
    snapshot = Evidence(
        evidence.commit, evidence.configuration, evidence.observed_ns,
        evidence.confirmed, evidence.denied, evidence.origin, evidence.session,
    )
    if not (
        _identity(commit, 40) and _identity(snapshot.commit, 40)
        and _identity(configuration, 64) and _identity(snapshot.configuration, 64)
        and type(session) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", session)
        and type(snapshot.session) is str
        and re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", snapshot.session)
        and type(snapshot.observed_ns) is int and snapshot.observed_ns >= 0
        and type(snapshot.origin) is str and snapshot.origin == "simulated"
        and _control_set(snapshot.confirmed) and _control_set(snapshot.denied)
        and (snapshot.confirmed | snapshot.denied) <= CONTROLS
    ):
        raise _Reject(_Failure.MALFORMED_EVIDENCE)
    if (snapshot.commit, snapshot.configuration, snapshot.session) != (
        commit, configuration, session,
    ):
        raise _Reject(_Failure.IDENTITY_MISMATCH)
    if snapshot.confirmed & snapshot.denied:
        raise _Reject(_Failure.CONTRADICTORY_EVIDENCE)
    if "external_egress_denied" not in snapshot.confirmed:
        raise _Reject(_Failure.EGRESS_UNVERIFIED)
    if snapshot.confirmed != CONTROLS:
        raise _Reject(_Failure.UNVERIFIED_RESTRICTIONS)
    return snapshot


_CLEANUP = (
    ("terminate", _Failure.TERMINATION),
    ("reap", _Failure.REAP),
    ("residuals", _Failure.RESIDUALS),
)
_PHASES = ("launch", "execution", *(phase for phase, _ in _CLEANUP))


def _script(worker):
    if type(worker) is not ScriptedWorker:
        raise _Reject(_Failure.INVALID_WORKER)
    data = vars(worker).copy()
    if not all(type(key) is str for key in data) or set(data) != {
        *_PHASES, "fault_at", "fault_kind", "events",
    }:
        raise _Reject(_Failure.INVALID_SCRIPT)
    fault_at, fault_kind, mirror = data["fault_at"], data["fault_kind"], data["events"]
    if not (
        type(fault_at) is str and fault_at in ("", *_PHASES)
        and type(fault_kind) is str and fault_kind in ("exception", "interrupt", "exit")
        and type(mirror) is list and not mirror
    ):
        raise _Reject(_Failure.INVALID_SCRIPT)

    # Represent malformed scripted responses as inert failures at their stage.
    residuals = data["residuals"]
    if not (
        type(residuals) is tuple and len(residuals) == 2
        and all(type(count) is int and count >= 0 for count in residuals)
    ):
        residuals = None
    execution = data["execution"]
    responses = {
        "launch": data["launch"] is True,
        "execution": type(execution) is str and execution == "complete",
        "terminate": data["terminate"] is True,
        "reap": data["reap"] is True,
        "residuals": residuals,
    }
    return responses, fault_at, fault_kind, mirror


def supervise(evidence, *, commit, configuration, clock, shutdown, worker,
              session="offline-session"):
    """Model one session on an integer nanosecond clock without OS operations."""
    started = previous = None
    snapshot = None
    events = []
    cleanup_issues = []
    residual_counts = None
    primary = interruption = None
    launched = False

    def checkpoint(check_shutdown=False):
        nonlocal started, previous
        if check_shutdown:
            requested = _sample(shutdown)
            if type(requested) is not bool:
                raise _Reject(_Failure.INVALID_SHUTDOWN)
            if requested:
                raise _Reject(_Failure.SHUTDOWN)
        now = _sample(clock)
        if type(now) is not int or now < 0 or (previous is not None and now < previous):
            raise _Reject(_Failure.INVALID_CLOCK)
        previous = now
        if started is None:
            started = now
        if now - started >= BUDGET:
            raise _Reject(_Failure.DEADLINE)
        if not 0 <= now - snapshot.observed_ns <= MAX_EVIDENCE_AGE:
            raise _Reject(_Failure.EVIDENCE_TIME)

    def step(phase):
        events.append(phase)
        if phase == fault_at:
            if fault_kind == "interrupt":
                raise KeyboardInterrupt
            if fault_kind == "exit":
                raise SystemExit(1)
            raise _Reject(_Failure.EXCEPTION)
        return responses[phase]

    def record_failure(exc, cleanup_stage=None):
        nonlocal primary, interruption
        if type(exc) is _Reject:
            failure = exc.failure
        elif isinstance(exc, Exception):
            failure = _Failure.EXCEPTION
        else:
            failure = _Failure.INTERRUPTED
            if interruption is None:
                interruption = exc
        if primary is None:
            primary = failure
        if cleanup_stage is not None:
            cleanup_issues.append(f"{cleanup_stage}: {failure.value}")

    try:
        responses, fault_at, fault_kind, mirror = _script(worker)
        snapshot = _snapshot(evidence, commit, configuration, session)
        checkpoint()
        checkpoint(check_shutdown=True)
        # A failed or partial launch still requires every cleanup step.
        launched = True
        if not step("launch"):
            raise _Reject(_Failure.INVALID_LAUNCH)
        checkpoint(check_shutdown=True)
        if not step("execution"):
            raise _Reject(_Failure.INVALID_RESPONSE)
        checkpoint(check_shutdown=True)
    except BaseException as exc:
        record_failure(exc)
    finally:
        if launched:
            for phase, refusal in _CLEANUP:
                try:
                    value = step(phase)
                    if phase == "residuals":
                        residual_counts = value
                        valid = residual_counts == (0, 0)
                    else:
                        valid = value
                    if not valid:
                        raise _Reject(refusal)
                except BaseException as exc:
                    record_failure(exc, phase)
                try:
                    checkpoint(check_shutdown=True)
                except BaseException as exc:
                    record_failure(exc, phase + " checkpoint")
            mirror[:] = events

    if primary is None:
        try:
            checkpoint(check_shutdown=True)
        except BaseException as exc:
            record_failure(exc)
    outcome = Outcome(
        status="complete" if primary is None else primary.value,
        cleanup_confirmed=launched and not cleanup_issues,
        events=tuple(events),
        cleanup_issues=tuple(cleanup_issues),
        residual_counts=residual_counts,
    )
    if interruption is not None:
        # Preserve the first interruption and make the primary outcome and
        # every unconfirmed cleanup step available to the caller.
        object.__setattr__(interruption, "supervisor_outcome", outcome)
        raise interruption
    return outcome
