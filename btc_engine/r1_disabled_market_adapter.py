"""Offline simulation only. No transport or authentic admission."""
import hashlib
import ipaddress
import json
import re
from threading import Event
from decimal import Decimal
from .r1_integrated_offline_boundary import _check_gate

def request(interval, now_ms, uncertainty_ms=0):
    if type(interval) is not str or interval not in ("1h", "4h"):
        raise ValueError("interval")
    p = 3600000 if interval == "1h" else 14400000
    if (type(now_ms) is not int or not 3*p <= now_ms <= 253402300799999
            or type(uncertainty_ms) is not int or not 0 <= uncertainty_ms <= 1000
            or now_ms % p < 5000 + uncertainty_ms
            or now_ms % p + uncertainty_ms >= p):
        raise ValueError("simulated clock")
    return ("GET", "data-api.binance.vision", 443, "/api/v3/klines",
            (("symbol", "BTCUSDT"), ("interval", interval), ("limit", 3),
             ("endTime", now_ms // p * p - 1)))

def public_address(value):
    if type(value) is not str or "%" in value:
        raise ValueError("address")
    a = ipaddress.ip_address(value)
    excluded = ("0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16", "172.16.0.0/12", "192.0.0.0/24", "192.0.2.0/24", "192.88.99.0/24", "192.168.0.0/16", "198.18.0.0/15", "198.51.100.0/24", "203.0.113.0/24", "224.0.0.0/3") if a.version == 4 else ("2001::/23", "2001:db8::/32", "2002::/16", "3fff::/20")
    if any(a in ipaddress.ip_network(n) for n in excluded) or (a.version == 6 and a not in ipaddress.ip_network("2000::/3")):
        raise ValueError("special address")
    if (not a.is_global or a.is_multicast or a.is_reserved or a.is_loopback
            or a.is_link_local or a.is_unspecified or a.is_private
            or (a.version == 6 and (a.is_site_local or a.ipv4_mapped is not None
                or a.sixtofour is not None or a.teredo is not None
                or any(a in ipaddress.ip_network(n) for n in
                       ("64:ff9b::/96", "64:ff9b:1::/48", "2001::/23", "2001:db8::/32", "3fff::/20"))))):
        raise ValueError("nonpublic address")
    return str(a)

def _decimal(v):
    if type(v) is not str or not re.fullmatch(r"[0-9]{1,24}(?:\.[0-9]{1,24})?", v):
        raise ValueError("decimal")
    return Decimal(v)

def invented_fixture(interval, now_ms, uncertainty_ms=0):
    req = request(interval, now_ms, uncertainty_ms)
    end = req[4][-1][1]
    p = 3600000 if interval == "1h" else 14400000
    return json.dumps([[end-(3-i)*p+1, "100", "103", "99", "102", "2",
                        end-(2-i)*p, "204", 4, "1", "102", "0"]
                       for i in range(3)], separators=(",", ":")).encode("ascii")

def _validate_structure(raw, interval, now_ms, uncertainty_ms=0):
    """Untrusted structural utility; never authentic admission."""
    req = request(interval, now_ms, uncertainty_ms)
    end = req[4][-1][1]
    p = 3600000 if interval == "1h" else 14400000
    if type(raw) is not bytes or not 0 < len(raw) <= 8192:
        raise ValueError("body")
    rows = json.loads(raw.decode("utf-8"))
    if type(rows) is not list or len(rows) != 3:
        raise ValueError("rows")
    for i, row in enumerate(rows):
        if type(row) is not list or len(row) != 12:
            raise ValueError("schema")
        if (any(type(row[j]) is not int for j in (0,6,8))
                or row[0] != end-(3-i)*p+1 or row[6] != end-(2-i)*p
                or not 0 <= row[8] <= 2**63-1 or row[11] != "0"):
            raise ValueError("timestamps/count/reserved")
        o,h,l,c,v,q,b,t = (_decimal(row[j]) for j in (1,2,3,4,5,7,9,10))
        if not (0 < l <= min(o,c) <= max(o,c) <= h and b <= v and t <= q):
            raise ValueError("OHLC/volume")
    return len(rows)

def simulate_budget(attempts, *, retry_delay_ms=0, cleanup_ms=0):
    """Caller-supplied invented measurements, not measured transport."""
    if type(attempts) is not tuple or not 1 <= len(attempts) <= 2:
        raise ValueError("attempts")
    if any(type(x) is not int or not 0 <= x <= 5000 for x in (retry_delay_ms, cleanup_ms)) or (len(attempts) == 1 and retry_delay_ms):
        raise ValueError("overhead")
    total, body, headers = retry_delay_ms + cleanup_ms, 0, 0
    for i, a in enumerate(attempts):
        if type(a) is not tuple or len(a) != 6:
            raise ValueError("attempt")
        dns, connect, read, hb, bb, outcome = a
        if (any(type(x) is not int or x < 0 for x in a[:5])
                or connect > 2000 or read > 3000
                or type(outcome) is not str or (outcome == "success" and (hb == 0 or bb == 0))
                or outcome != ("success" if i == len(attempts)-1 else "timeout")):
            raise ValueError("attempt policy")
        total += dns+connect+read
        headers += hb
        body += bb
    if total > 5000 or body > 8192 or headers > 8192:
        raise ValueError("cumulative budget")
    return total, body, headers

def _registered_bytes(interval):
    if interval == "1h":
        return b'[[1429200000,"100","103","99","102","2",1432799999,"204",4,"1","102","0"],[1432800000,"100","103","99","102","2",1436399999,"204",4,"1","102","0"],[1436400000,"100","103","99","102","2",1439999999,"204",4,"1","102","0"]]'
    if interval == "4h":
        return b'[[1396800000,"100","103","99","102","2",1411199999,"204",4,"1","102","0"],[1411200000,"100","103","99","102","2",1425599999,"204",4,"1","102","0"],[1425600000,"100","103","99","102","2",1439999999,"204",4,"1","102","0"]]'
    raise ValueError("interval")


class OfflineShutdown:
    """Cooperative, one-way in-process cancellation; not a hard interrupt."""
    def __init__(self):
        self._event = Event()

    def request_stop(self):
        self._event.set()

    def stopped(self):
        return self._event.is_set()


def _check_shutdown(shutdown):
    if shutdown is False:
        return  # Legacy offline callers have no dynamic cancellation source.
    if type(shutdown) is not OfflineShutdown or shutdown.stopped() is not False:
        raise PermissionError("shutdown")


def review_invented(interval, now_ms, raw, attempts, *, shutdown, uncertainty_ms=0,
                    retry_delay_ms=0, cleanup_ms=0):
    _check_shutdown(shutdown)
    _check_gate()
    request(interval, now_ms, uncertainty_ms)
    if now_ms != 14400000 * 100 + 6000:
        raise PermissionError("unregistered clock")
    # Fixed literal fixture bytes, independent of the generator.
    expected = _registered_bytes(interval)
    if type(raw) is not bytes or raw != expected:
        raise PermissionError("invented bytes only")
    elapsed, size, headers = simulate_budget(attempts, retry_delay_ms=retry_delay_ms, cleanup_ms=cleanup_ms)
    if attempts[-1][4] != len(raw):
        raise ValueError("body accounting")
    count = _validate_structure(raw, interval, now_ms, uncertainty_ms)
    report = {"synthetic_only": True, "network_authorized": False,
            "authentic_data_authorized": False, "order_authorized": False,
            "interval": interval, "end_time": request(interval, now_ms, uncertainty_ms)[4][-1][1],
            "sha256": hashlib.sha256(raw).hexdigest(), "rows": count,
            "simulated_ms": elapsed, "simulated_bytes": size,
            "simulated_header_bytes": headers}
    _check_gate()
    _check_shutdown(shutdown)
    return report

def execute_external(*args, **kwargs):
    raise PermissionError("BTC-086 external execution denied")
