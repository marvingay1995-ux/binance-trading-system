import unittest
from decimal import Decimal
from btc_engine.r1_offline_synthetic_json import (
    _validate_pinned_json_klines, _finite_nonnegative_number, SYNTHETIC_FIXTURES,
    require_live_fetch_or_order,
)
from btc_engine.r1_offline_http_response import require_network_or_order


class OfflineRemediationTests(unittest.TestCase):
    def test_pinned_parser_rejects_unpinned_bytes(self):
        for interval, raw in SYNTHETIC_FIXTURES.items():
            with self.subTest(interval=interval):
                self.assertEqual(len(_validate_pinned_json_klines(raw, interval)), 3)
                with self.assertRaises(PermissionError):
                    _validate_pinned_json_klines(raw.replace(b'"100"', b'"101"', 1), interval)

    def test_exact_decimal(self):
        self.assertEqual(_finite_nonnegative_number("0.1234567890123456789"),
                         Decimal("0.1234567890123456789"))
        self.assertIsInstance(_finite_nonnegative_number("1"), Decimal)

    def test_reject_noncanonical_numbers(self):
        for value in ("NaN", "Infinity", "-0", "1e3", " 1", "1_0", "١"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                _finite_nonnegative_number(value)

    def test_denials_unchanged(self):
        for deny in (require_live_fetch_or_order, require_network_or_order):
            with self.assertRaises(PermissionError):
                deny()
