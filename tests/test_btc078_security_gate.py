import json
import unittest
from unittest.mock import patch

from btc_engine import r1_offline_synthetic_json as fixture
from btc_engine import r1_offline_http_response as http


class BTC078SecurityGateTests(unittest.TestCase):
    def test_rejected_bytes_never_reach_structural_parser(self):
        for interval, raw in fixture.SYNTHETIC_FIXTURES.items():
            altered = raw.replace(b'"100"', b'"101"', 1)
            self.assertNotEqual(raw, altered)
            envelope = http.invented_response(interval)
            envelope["body"] = altered
            with self.subTest(interval=interval):
                with patch.object(fixture, "_validate_json_klines",
                                  side_effect=AssertionError("parser reached")) as parser:
                    for invoke in (
                        lambda: fixture._validate_pinned_json_klines(altered, interval),
                        lambda: fixture.review_frozen_fixture(interval, altered),
                        lambda: http.review_invented_response(interval, envelope),
                    ):
                        with self.assertRaises(PermissionError):
                            invoke()
                    parser.assert_not_called()

    def test_both_gateways_use_pinned_parser(self):
        for interval in ("1h", "4h"):
            with patch.object(fixture, "_validate_pinned_json_klines",
                              wraps=fixture._validate_pinned_json_klines) as gateway:
                fixture.review_frozen_fixture(interval)
                gateway.assert_called_once_with(fixture.SYNTHETIC_FIXTURES[interval], interval)
            with patch.object(http, "_validate_pinned_json_klines",
                              wraps=fixture._validate_pinned_json_klines) as gateway:
                http.review_invented_response(interval)
                gateway.assert_called_once_with(fixture.SYNTHETIC_FIXTURES[interval], interval)

    def test_exact_decimal_ohlc_comparison(self):
        rows = json.loads(fixture.SYNTHETIC_FIXTURES["1h"])
        rows[0][1] = "100.0000000000000000001"
        rows[0][2] = "100.0000000000000000000"
        rows[0][4] = "100"
        with self.assertRaisesRegex(ValueError, "INCONSISTENT_OHLC"):
            fixture._validate_json_klines(json.dumps(rows).encode("ascii"), "1h")

    def test_clock_override_denied(self):
        for value in (None, True, http.SYNTHETIC_AS_OF_MS + 1):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "UNAPPROVED_SYNTHETIC_CLOCK"):
                http.review_invented_response("1h", as_of_ms=value)

    def test_all_existing_permission_flags_remain_denied(self):
        for record in (fixture.authorization_record(), http.security_decision()):
            flags = {k: v for k, v in record.items()
                     if k.endswith("_authorized") and k != "offline_invented_fixture_implementation_authorized"}
            self.assertTrue(flags)
            for key, value in flags.items():
                with self.subTest(key=key):
                    self.assertIs(value, False)
            self.assertIs(record["independent_security_review_complete"], False)
