import unittest
from btc_engine import r1_transport_contract as c
from btc_engine import r1_transport_resolver as r
from btc_engine import r1_transport_tls as t

class BTC088Contract(unittest.TestCase):
    def test_request(self):
        self.assertEqual(c.build("1h", 1440006000)[:4], ("GET", "data-api.binance.vision", 443, "/api/v3/klines"))
        with self.assertRaises(ValueError):
            c.build("5m", 1440006000)
    def test_peer(self):
        self.assertEqual(r.pin(("8.8.8.8",), "8.8.8.8"), "8.8.8.8")
        for answers, peer in [(("8.8.8.8", "127.0.0.1"), "8.8.8.8"), (("8.8.8.8",), "1.1.1.1"), (("192.31.196.1",), "192.31.196.1")]:
            with self.assertRaises(ValueError):
                r.pin(answers, peer)
    def test_tls(self):
        self.assertTrue(t.validate_policy("data-api.binance.vision", True, True, "TLSv1.2"))
        for host, chain, name, version in [("example.com", True, True, "TLSv1.2"), ("data-api.binance.vision", False, True, "TLSv1.2"), ("data-api.binance.vision", True, False, "TLSv1.2"), ("data-api.binance.vision", True, True, "TLSv1.1")]:
            with self.assertRaises(ValueError):
                t.validate_policy(host, chain, name, version)
