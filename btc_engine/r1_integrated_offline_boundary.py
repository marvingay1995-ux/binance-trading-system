"""Invented-only integrated verification. Process separation is not a sandbox."""
import multiprocessing
from .r1_offline_transport_policy import build_request, simulate_transport, simulate_attempt_sequence
from .r1_offline_http_response import invented_response, review_invented_response, security_decision
from .r1_pinned_fixture_integrity import assert_registered_invented_bytes


def verify_sequence(interval, attempts, *, shutdown):
    spec = build_request(interval)
    if shutdown is not False:
        raise PermissionError("SHUTDOWN")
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
        # A timeout is modeled as an empty body with otherwise valid
        # synthetic metadata, not as a received HTTP response.
        simulate_transport(spec, **metadata, byte_count=max(1, len(body)),
                           attempt=index + 1,
                           total_ms=5000, shutdown=shutdown)
        sequence.append((metadata["connect_ms"], metadata["read_ms"], body, outcome))
    budget = simulate_attempt_sequence(spec, tuple(sequence), shutdown=shutdown)
    report = review_invented_response(interval, {
        "status": 200, "headers": {"content-type": "application/json",
                                    "content-length": str(len(body))}, "body": body})
    gate = security_decision()
    if any(value is not False for key, value in gate.items()
           if key.endswith("_authorized") or key == "independent_security_review_complete"):
        raise PermissionError("AUTHORIZATION_CHANGED")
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


def _worker(interval, sender):
    try:
        report = _fixed_report(interval)
        sender.send_bytes(report["body_sha256"].encode("ascii"))
    finally:
        sender.close()


def run_fixed_worker(interval, *, shutdown=False):
    """Spawn fixed code only; no caller payload, command, or callback crosses IPC."""
    build_request(interval)
    if shutdown is not False:
        raise PermissionError("SHUTDOWN")
    expected = _fixed_report(interval)
    ctx = multiprocessing.get_context("spawn")
    receiver, sender = ctx.Pipe(duplex=False)
    process = ctx.Process(target=_worker, args=(interval, sender), daemon=True)
    started = False
    try:
        process.start()
        started = True
        sender.close()
        # Fixed trusted worker sends exactly 64 bytes, smaller than pipe capacity.
        process.join(5)
        if process.is_alive() or process.exitcode != 0:
            raise PermissionError("WORKER_FAILED_OR_TIMEOUT")
        if not receiver.poll(0):
            raise PermissionError("WORKER_RESULT_MISSING")
        if receiver.recv_bytes(64) != expected["body_sha256"].encode("ascii"):
            raise PermissionError("WORKER_RESULT_MISMATCH")
        return expected
    finally:
        sender.close()
        receiver.close()
        if started and process.is_alive():
            process.kill()
            process.join(1)
        if started and process.is_alive():
            raise PermissionError("WORKER_CLEANUP_FAILED")
        process.close()


def execute_external(*args, **kwargs):
    raise PermissionError("BTC080_EXTERNAL_EXECUTION_NO_GO")
