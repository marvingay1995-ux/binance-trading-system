"""TLS policy only; no context creation or handshake."""
def validate_policy(host, verify_chain, verify_hostname, minimum):
    if (type(host) is not str or host != "data-api.binance.vision"
            or verify_chain is not True or verify_hostname is not True
            or type(minimum) is not str or minimum not in ("TLSv1.2", "TLSv1.3")):
        raise ValueError("TLS policy")
    return True

def connect(*args, **kwargs):
    raise PermissionError("TLS execution disabled")
