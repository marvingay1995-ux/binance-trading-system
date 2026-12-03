"""Unconditionally disabled execution boundary."""
def execute(*args, **kwargs):
    raise PermissionError("BTC-088 execution disabled")
