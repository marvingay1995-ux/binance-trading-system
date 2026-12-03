import json
import unittest
from unittest.mock import patch
from btc_engine import r1_disabled_market_adapter as a

NOW = 14400000 * 100 + 6000

class BTC086AHardening(unittest.TestCase):
    def review(self, **kw):
        raw = a.invented_fixture("1h", NOW)
        return a.review_invented("1h", NOW, raw,
            ((1,2,3,100,len(raw),"success"),), shutdown=False, **kw)

    def test_gate_before_parser_and_after(self):
        self.assertEqual(self.review()["rows"], 3)
        with patch.object(a, "_check_gate", side_effect=PermissionError), patch.object(a, "_registered_bytes") as pin:
            with self.assertRaises(PermissionError):
                self.review()
            pin.assert_not_called()
        with patch.object(a, "_check_gate", side_effect=[None, PermissionError]) as gate:
            with self.assertRaises(PermissionError):
                self.review()
            self.assertEqual(gate.call_count, 2)

    def test_fixed_registration(self):
        for interval in ("1h", "4h"):
            self.assertEqual(a._registered_bytes(interval), a.invented_fixture(interval, NOW))
        raw = a.invented_fixture("1h", NOW+3600000)
        with self.assertRaises(PermissionError):
            a.review_invented("1h", NOW+3600000, raw,
                ((1,2,3,100,len(raw),"success"),), shutdown=False)
        with patch.object(a, "invented_fixture", return_value=b"bad"):
            with self.assertRaises(PermissionError):
                a.review_invented("1h", NOW, b"bad", (), shutdown=False)

    def test_uncertainty(self):
        self.assertEqual(self.review(uncertainty_ms=1000)["rows"], 3)
        with self.assertRaises(ValueError):
            self.review(uncertainty_ms=True)
        with self.assertRaises(ValueError):
            a.request("1h", NOW-1, 1000)

    def test_special_ranges(self):
        for ip in ("192.0.0.9", "192.88.99.1", "198.18.0.1", "192.0.2.1",
                   "3fff::1", "2001:db8::1", "2001:20::1", "4000::1"):
            with self.subTest(ip=ip), self.assertRaises(ValueError):
                a.public_address(ip)

    def test_overhead(self):
        seq = ((1,2000,1000,10,1,"timeout"),(1,1000,900,10,1,"success"))
        self.assertEqual(a.simulate_budget(seq, retry_delay_ms=48, cleanup_ms=50)[0], 5000)
        with self.assertRaises(ValueError):
            a.simulate_budget(seq, retry_delay_ms=49, cleanup_ms=50)

    def test_metadata(self):
        class Pretender:
            def __eq__(self, other):
                return True
        for seq in (((0,0,0,0,1,"success"),), ((0,0,0,1,1,Pretender()),)):
            with self.assertRaises(ValueError):
                a.simulate_budget(seq)

    def test_precision_and_malformed(self):
        rows = json.loads(a.invented_fixture("1h", NOW))
        rows[0][1] = "103.000000000000000000000001"
        with self.assertRaises(ValueError):
            a._validate_structure(json.dumps(rows).encode(), "1h", NOW)
        for raw in (b"\xff", b"[]", b"["*8193):
            with self.assertRaises(ValueError):
                a._validate_structure(raw, "1h", NOW)
