"""Invented-only integrated verification. Process separation is not a sandbox."""
import multiprocessing
import hashlib
import json
import time
from .r1_offline_transport_policy import build_request, simulate_transport, simulate_attempt_sequence
from .r1_offline_http_response import invented_response, review_invented_response, security_decision
from .r1_pinned_fixture_integrity import assert_registered_invented_bytes


def _check_gate():
    gate = security_decision()
    denied = frozenset(("independent_security_review_complete",
        "real_http_client_implemented", "tls_dns_redirect_controls_verified",
        "external_json_admission_authorized", "real_market_data_ingestion_authorized",
        "h01_backtesting_authorized", "paper_trading_authorized", "live_spot_authorized",
        "binance_credentials_authorized", "order_execution_authorized",
        "docker_execution_authorized", "spend_authorized"))
    required = denied | {"program", "baseline_main_sha", "baseline_main_ci_run",
        "baseline_main_tests", "decision", "envelopes", "next_gate"}
    if (type(gate) is not dict or set(gate) != required
            or gate["program"] != "BTC-071-v1"
            or gate["decision"] != "GO_FROZEN_INVENTED_HTTP_ENVELOPE_NEGATIVE_TESTS_ONLY"
            or any(gate[k] is not False for k in denied)):
        raise PermissionError("AUTHORIZATION_CHANGED")


def verify_sequence(interval, attempts, *, shutdown):
    spec = build_request(interval)
    if shutdown is not False:
        raise PermissionError("SHUTDOWN")
    _check_gate()
    if type(attempts) is not tuple or not 1 <= len(attempts) <= 2:
        raise PermissionError("ATTEMPT_LIMIT")
    sequence = []
    for index, item in enumerate(attempts):
        if type(item) is not tuple or len(item) != 3:
            raise PermissionError("ATTEMPT_SHAPE")
        metadata, body, outcome = item
        if type(metadata) is not dict or type(body) is not bytes or type(outcome) is not str:
            raise PermissionError("ATTEMPT_SHAPE")
        if set(metadata) != {"answers", "peer", "tls_verified", "tls_hostname",
                             "status", "redirected", "content_type", "encoding",
                             "connect_ms", "read_ms"}:
            raise PermissionError("METADATA_SHAPE")
        final = index == len(attempts) - 1
        if final:
            assert_registered_invented_bytes(interval, body)
        elif body != b"" or outcome != "timeout":
            raise PermissionError("RETRY_DENIED")
        # Timeout metadata is a synthetic event, not a received response.
        # Legacy status 200 is a placeholder in the original fixture contract.
        simulate_transport(spec, **metadata, byte_count=len(body) if final else 1,
                           attempt=index + 1,
                           total_ms=5000, shutdown=shutdown)
        sequence.append((metadata["connect_ms"], metadata["read_ms"], body, outcome))
    budget = simulate_attempt_sequence(spec, tuple(sequence), shutdown=shutdown)
    report = review_invented_response(interval, {
        "status": 200, "headers": {"content-type": "application/json",
                                    "content-length": str(len(body))}, "body": body})
    _check_gate()
    return {"interval": interval, "body_sha256": report["body_sha256"],
            "candle_count": report["candle_count"], "measured_bytes": budget["measured_bytes"],
            "synthetic_only": True, "network_authorized": False,
            "authentic_data_authorized": False, "order_authorized": False}


def _fixed_report(interval):
    build_request(interval)
    body = invented_response(interval)["body"]
    metadata = dict(answers=("8.8.8.8",), peer="8.8.8.8", tls_verified=True,
                    tls_hostname="api.binance.com", status=200, redirected=False,
                    content_type="application/json", encoding="identity",
                    connect_ms=100, read_ms=200)
    return verify_sequence(interval, ((metadata, body, "success"),), shutdown=False)


def _report_digest(report):
    return hashlib.sha256(json.dumps(report, sort_keys=True,
        separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest().encode("ascii")


def _worker(interval, sender):
    try:
        report = _fixed_report(interval)
        sender.send_bytes(_report_digest(report))
    finally:
        sender.close()


def run_fixed_worker(interval, *, shutdown=False):
    """Fixed local worker; cooperative deadline, not an OS sandbox."""
    deadline = time.monotonic() + 5
    build_request(interval)
    if shutdown is not False:
        raise PermissionError("SHUTDOWN")
    _check_gate()
    expected = _fixed_report(interval)
    receiver = sender = process = None
    started = False
    try:
        ctx = multiprocessing.get_context("spawn")
        receiver, sender = ctx.Pipe(duplex=False)
        process = ctx.Process(target=_worker, args=(interval, sender), daemon=True)
        if time.monotonic() >= deadline:
            raise PermissionError("WORKER_FAILED_OR_TIMEOUT")
        process.start()
        started = True
        sender.close()
        process.join(max(0, deadline - time.monotonic()))
        if process.is_alive() or process.exitcode != 0 or time.monotonic() >= deadline:
            raise PermissionError("WORKER_FAILED_OR_TIMEOUT")
        if not receiver.poll(0):
            raise PermissionError("WORKER_RESULT_MISSING")
        if receiver.recv_bytes(64) != _report_digest(expected):
            raise PermissionError("WORKER_RESULT_MISMATCH")
        # A closed pipe must reach EOF, not a second frame.
        if not receiver.poll(0):
            raise PermissionError("WORKER_PIPE_NOT_CLOSED")
        try:
            receiver.recv_bytes(64)
        except EOFError:
            pass
        else:
            raise PermissionError("WORKER_EXTRA_RESULT")
        _check_gate()
        if time.monotonic() >= deadline:
            raise PermissionError("WORKER_FAILED_OR_TIMEOUT")
        return expected
    except (OSError, EOFError, RuntimeError, ValueError) as exc:
        raise PermissionError("WORKER_IO_OR_START_FAILED") from exc
    finally:
        try:
            if process is not None:
                if started or process.pid is not None:
                    if process.is_alive():
                        process.kill()
                        process.join(1)
                    if process.is_alive():
                        raise PermissionError("WORKER_CLEANUP_FAILED")
                process.close()
        finally:
            if sender is not None:
                sender.close()
            if receiver is not None:
                receiver.close()


def execute_external(*args, **kwargs):
    raise PermissionError("BTC080_EXTERNAL_EXECUTION_NO_GO")
