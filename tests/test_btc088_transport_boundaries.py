import unittest
from btc_engine import r1_transport_http as h
from btc_engine import r1_transport_supervisor as s
from btc_engine import r1_transport_quarantine as q
from btc_engine.r1_disabled_market_adapter import invented_fixture, OfflineShutdown

class BTC088Boundaries(unittest.TestCase):
    def test_framing(self):
        raw = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n[]"
        self.assertEqual(h.parse(raw), b"[]")
        for bad in (raw+b"x", raw[:-1], raw.replace(b"200 OK", b"302 Found"), raw.replace(b"Content-Length: 2", b"Content-Length: 2\r\nContent-Length: 2"), raw.replace(b"Content-Length: 2", b"Transfer-Encoding: chunked")):
            with self.assertRaises(ValueError):
                h.parse(bad)
    def test_budget(self):
        self.assertEqual(h.budget(((1,2,3,100,2,"success"),)), (6,2,100))
        with self.assertRaises(ValueError):
            h.budget(((1,2000,3000,100,2,"success"),))
    def test_supervisor(self):
        state = OfflineShutdown()
        s.check_offline(state, 4999)
        with self.assertRaises(PermissionError):
            s.check_offline(state, 5000)
        state.request_stop()
        with self.assertRaises(PermissionError):
            s.check_offline(state, 0)
        with self.assertRaises(PermissionError):
            s.require_isolation(verified=True)
    def test_quarantine(self):
        now = 1440006000
        raw = invented_fixture("1h", now)
        attempts = ((1,2,3,100,len(raw),"success"),)
        report = q.report("1h", now, raw, attempts, shutdown=OfflineShutdown())
        self.assertFalse(report["persisted"])
        self.assertFalse(report["operationally_verified"])
        with self.assertRaises(PermissionError):
            q.report("1h", now, raw.replace(b'"100"', b'"101"', 1), attempts, shutdown=OfflineShutdown())
