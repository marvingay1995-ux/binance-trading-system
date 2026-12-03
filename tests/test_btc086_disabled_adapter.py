import json
import unittest
from unittest.mock import patch
from btc_engine import r1_disabled_market_adapter as a

NOW = 14400000 * 100 + 6000

class BTC086Tests(unittest.TestCase):
    def test_request(self):
        for interval in ("1h", "4h"):
            r = a.request(interval, NOW)
            self.assertEqual(r[:4], ("GET", "data-api.binance.vision", 443, "/api/v3/klines"))
            self.assertEqual(r[4][-1], ("endTime", NOW-6001))
        for interval in ("1m", "4H", None):
            with self.assertRaises(ValueError):
                a.request(interval, NOW)

    def test_clock(self):
        for now in (True, NOW-6000, NOW-1001, -1):
            with self.assertRaises(ValueError):
                a.request("4h", now)
        with self.assertRaises(ValueError):
            a.request("4h", NOW, 1001)

    def test_addresses(self):
        self.assertEqual(a.public_address("8.8.8.8"), "8.8.8.8")
        for ip in ("127.0.0.1", "10.0.0.1", "169.254.1.1", "100.64.0.1",
                   "::1", "fec0::1", "::ffff:8.8.8.8", "2002:0808:0808::1",
                   "64:ff9b::808:808", "224.0.0.1"):
            with self.subTest(ip=ip), self.assertRaises(ValueError):
                a.public_address(ip)

    def test_invented_positive(self):
        for interval in ("1h", "4h"):
            raw = a.invented_fixture(interval, NOW)
            report = a.review_invented(interval, NOW, raw,
                ((10,20,30,100,len(raw),"success"),), shutdown=False)
            self.assertEqual(report["rows"], 3)
            self.assertTrue(report["synthetic_only"])
            self.assertFalse(report["network_authorized"])
            self.assertFalse(report["authentic_data_authorized"])

    def test_mutation_denied_before_parser(self):
        raw = a.invented_fixture("1h", NOW).replace(b'"100"', b'"101"')
        with patch.object(a, "_validate_structure") as parser:
            with self.assertRaises(PermissionError):
                a.review_invented("1h", NOW, raw, (), shutdown=False)
            parser.assert_not_called()

    def test_structural_negatives(self):
        for index, value in ((0,True),(6,0),(8,True),(11,0),(1,"1e2"),
                             (2,"99"),(9,"3"),(10,"205"),(3,"0")):
            rows = json.loads(a.invented_fixture("4h", NOW))
            rows[0][index] = value
            with self.subTest(index=index), self.assertRaises(ValueError):
                a._validate_structure(json.dumps(rows).encode(), "4h", NOW)

    def test_budget(self):
        self.assertEqual(a.simulate_budget(((1,2,3,4,5,"timeout"),
                                           (1,2,3,4,5,"success"))), (12,10,8))
        for attempts in (((0,2001,0,0,0,"success"),),
                         ((0,0,3001,0,0,"success"),),
                         ((0,0,0,8193,0,"success"),),
                         ((0,0,0,0,8193,"success"),),
                         ((0,2000,3000,0,0,"timeout"),(1,0,0,0,0,"success")),
                         ((0,0,0,0,0,"forbidden"),)):
            with self.subTest(attempts=attempts), self.assertRaises(ValueError):
                a.simulate_budget(attempts)

    def test_shutdown_and_accounting(self):
        raw = a.invented_fixture("1h", NOW)
        with self.assertRaises(PermissionError):
            a.review_invented("1h", NOW, raw, (), shutdown=True)
        with self.assertRaises(ValueError):
            a.review_invented("1h", NOW, raw, ((0,0,0,0,0,"success"),), shutdown=False)

    def test_external_denied(self):
        with self.assertRaises(PermissionError):
            a.execute_external(owner_approved=True)
