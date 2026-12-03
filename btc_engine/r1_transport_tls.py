"""Dormant TLS construction/handshake. Public connect never grants execution."""
import hashlib
import os
import ssl
from .r1_transport_contract import Deadline, PolicyError, TransientTimeout
from .r1_transport_resolver import verify_peer, _connect_numeric
def validate_policy(host, verify_chain, verify_hostname, minimum):
    if (type(host) is not str or host != "data-api.binance.vision"
            or verify_chain is not True or verify_hostname is not True
            or type(minimum) is not str or minimum not in ("TLSv1.2", "TLSv1.3")):
        raise ValueError("TLS policy")
    return True

def connect(*args, **kwargs):
    raise PermissionError("TLS execution disabled")


def _build_context():
    """System trust only, no test roots, caller context, environment roots or downgrade."""
    if any(os.environ.get(name) for name in ("SSL_CERT_FILE", "SSL_CERT_DIR", "SSLKEYLOGFILE")):
        raise PolicyError("TLS_ENVIRONMENT_OVERRIDE")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.check_hostname = True
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.options |= ssl.OP_NO_COMPRESSION
    if hasattr(ssl, "OP_NO_RENEGOTIATION"):
        context.options |= ssl.OP_NO_RENEGOTIATION
    context.load_default_certs(ssl.Purpose.SERVER_AUTH)
    context.set_alpn_protocols(["http/1.1"])
    return context


def _wrap_verified(raw, selected, resolution, deadline, clock):
    secured = None
    try:
        verify_peer(raw, selected, resolution, clock)
        context = _build_context()
        if context.verify_mode != ssl.CERT_REQUIRED or context.check_hostname is not True:
            raise PolicyError("TLS_VERIFICATION_DISABLED")
        if context.minimum_version < ssl.TLSVersion.TLSv1_2:
            raise PolicyError("TLS_DOWNGRADE")
        secured = context.wrap_socket(raw, server_hostname="data-api.binance.vision",
                                      do_handshake_on_connect=False)
        secured.settimeout(deadline.remaining(clock, cap=2.0, reserve=0.5))
        secured.do_handshake()
        deadline.remaining(clock, reserve=0.5)
        if secured.version() not in ("TLSv1.2", "TLSv1.3"):
            raise PolicyError("TLS_NEGOTIATED_DOWNGRADE")
        if secured.selected_alpn_protocol() not in (None, "http/1.1"):
            raise PolicyError("TLS_ALPN")
        certificate = secured.getpeercert(binary_form=True)
        if type(certificate) is not bytes or not certificate:
            raise PolicyError("TLS_CERTIFICATE_MISSING")
        verify_peer(secured, selected, resolution, clock)
        return secured, {"hostname": "data-api.binance.vision", "sni": "data-api.binance.vision",
                         "version": secured.version(), "certificate_sha256": hashlib.sha256(certificate).hexdigest()}
    except BaseException as exc:
        (secured if secured is not None else raw).close()
        if type(exc) is TimeoutError:
            raise TransientTimeout("TLS_TIMEOUT") from exc
        raise


def _connect_pinned(resolution, deadline, clock):
    """Dormant TCP plus TLS with ONE two-second connection-stage budget.

    No caller context/host/connector accepted. Tests replace native constructors
    with offline doubles. Public connect remains an unconditional denial.
    """
    start = clock()
    available = deadline.remaining(clock, cap=2.0, reserve=0.5)
    # Helpers reserve .5 seconds themselves; preserve the stage's two-second cap.
    stage = Deadline(start, start + available + 0.5)
    raw = _connect_numeric(resolution, stage, clock)
    return _wrap_verified(raw, resolution.answers[0], resolution, stage, clock)
