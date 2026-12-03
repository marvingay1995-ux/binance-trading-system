"""Offline deadline policy; no process launch or isolation claims."""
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
