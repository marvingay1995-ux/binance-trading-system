import unittest
from unittest.mock import patch
from btc_engine import r1_integrated_offline_boundary as p
from btc_engine.r1_offline_http_response import invented_response


class BTC080Tests(unittest.TestCase):
    def setUp(self):
        self.body = invented_response("1h")["body"]
        self.meta = dict(answers=("8.8.8.8",), peer="8.8.8.8", tls_verified=True,
                         tls_hostname="api.binance.com", status=200, redirected=False,
                         content_type="application/json", encoding="identity",
                         connect_ms=100, read_ms=200)

    def verify(self, *attempts, shutdown=False):
        return p.verify_sequence("1h", attempts, shutdown=shutdown)

    def test_fixed_reports(self):
        for interval in ("1h", "4h"):
            result = p._fixed_report(interval)
            self.assertEqual(result["candle_count"], 3)
            self.assertEqual(result["measured_bytes"], 246)
            self.assertIs(result["network_authorized"], False)
            self.assertIs(result["authentic_data_authorized"], False)
            self.assertIs(result["order_authorized"], False)

    def test_retry_integration(self):
        result = self.verify((self.meta, b"", "timeout"), (self.meta, self.body, "success"))
        self.assertEqual(result["measured_bytes"], 246)

    def test_cumulative_limit(self):
        meta = dict(self.meta, connect_ms=2000, read_ms=1000)
        with self.assertRaises(PermissionError):
            self.verify((meta, b"", "timeout"), (meta, self.body, "success"))

    def test_unpinned_body_denied_before_parser(self):
        with patch.object(p, "review_invented_response") as parser:
            with self.assertRaises(PermissionError):
                self.verify((self.meta, b"x"*246, "success"))
            parser.assert_not_called()

    def test_cross_interval_denied(self):
        with self.assertRaises(PermissionError):
            self.verify((self.meta, invented_response("4h")["body"], "success"))

    def test_transport_denials(self):
        for changes in (dict(peer="127.0.0.1"), dict(tls_verified=False),
                        dict(redirected=True), dict(status=302), dict(encoding="gzip"),
                        dict(extra="unexpected")):
            with self.subTest(changes=changes), self.assertRaises(PermissionError):
                self.verify((dict(self.meta, **changes), self.body, "success"))

    def test_retry_body_and_outcome_denied(self):
        for first in ((self.meta, b"x", "timeout"), (self.meta, b"", "success")):
            with self.assertRaises(PermissionError):
                self.verify(first, (self.meta, self.body, "success"))

    def test_authorization_change_denied(self):
        with patch.object(p, "security_decision", return_value={"live_spot_authorized": True}):
            with self.assertRaises(PermissionError):
                self.verify((self.meta, self.body, "success"))

    def test_shutdown_and_external_denial(self):
        with self.assertRaises(PermissionError):
            self.verify((self.meta, self.body, "success"), shutdown=True)
        with self.assertRaises(PermissionError):
            p.run_fixed_worker("1h", shutdown=True)
        with self.assertRaises(PermissionError):
            p.execute_external()

    def test_spawn_fixed_worker(self):
        for interval in ("1h", "4h"):
            self.assertEqual(p.run_fixed_worker(interval), p._fixed_report(interval))
