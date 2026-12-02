import unittest
from unittest.mock import patch
from btc_engine import r1_offline_transport_policy as p


class BTC079AHardeningTests(unittest.TestCase):
    def sequence(self, *attempts, shutdown=False):
        return p.simulate_attempt_sequence(p.build_request("1h"), attempts, shutdown=shutdown)

    def test_cumulative_success(self):
        result = self.sequence((1000, 1000, b"x", "timeout"),
                               (1000, 2000, b"y"*8191, "success"))
        self.assertEqual(result["elapsed_ms"], 5000)
        self.assertEqual(result["measured_bytes"], 8192)
        self.assertEqual(result["attempts"], 2)
        for key in ("network_authorized", "authentic_data_authorized", "order_authorized"):
            self.assertIs(result[key], False)

    def test_cumulative_time_denied(self):
        with self.assertRaisesRegex(PermissionError, "CUMULATIVE_LIMIT"):
            self.sequence((2000, 1000, b"", "timeout"), (1000, 1001, b"x", "success"))

    def test_cumulative_bytes_denied(self):
        with self.assertRaisesRegex(PermissionError, "CUMULATIVE_LIMIT"):
            self.sequence((0, 0, b"x"*4096, "timeout"), (0, 0, b"x"*4097, "success"))

    def test_sequence_shape_and_retry_denied(self):
        good = (0, 0, b"x", "success")
        for attempts in ((), (good, good), (good, good, good),
                         ((True, 0, b"x", "success"),),
                         ((0, 0, bytearray(b"x"), "success"),),
                         ((0, 0, b"", "success"),),
                         ((0, 0, b"x", "timeout"),),
                         ((0, 0, b"x", "redirect"), good)):
            with self.subTest(attempts=attempts), self.assertRaises(PermissionError):
                self.sequence(*attempts)

    def test_explicit_special_use_exclusions(self):
        for addr in ("192.0.0.9", "192.88.99.1", "198.18.0.1",
                     "64:ff9b::a00:1", "64:ff9b:1::1", "3fff::1", "2001:db8::1"):
            with self.subTest(addr=addr), self.assertRaises(PermissionError):
                p._address(addr)

    def test_exported_constants_do_not_change_policy(self):
        with patch.multiple(p, HOST="evil.invalid", PATH="/order", MAX_BYTES=99999,
                            MAX_ATTEMPTS=99, CONNECT_MS=99999, READ_MS=99999, TOTAL_MS=99999):
            self.assertEqual(p.build_request("1h").host, "api.binance.com")
            self.assertEqual(p.build_request("1h").path, "/api/v3/klines")
            with self.assertRaises(PermissionError):
                self.sequence((0, 0, b"x"*8193, "success"))
            with self.assertRaises(PermissionError):
                p.simulate_transport(p.build_request("1h"), answers=("8.8.8.8",),
                    peer="8.8.8.8", tls_verified=True, tls_hostname="api.binance.com",
                    status=200, redirected=False, content_type="application/json",
                    encoding="identity", byte_count=8193, connect_ms=0, read_ms=0,
                    attempt=1, total_ms=0, shutdown=False)

    def test_shutdown_and_no_io(self):
        with patch("socket.socket", side_effect=AssertionError("socket")), patch(
                "socket.getaddrinfo", side_effect=AssertionError("DNS")):
            self.sequence((0, 0, b"x", "success"))
            with self.assertRaises(PermissionError):
                self.sequence((0, 0, b"x", "success"), shutdown=True)
            with self.assertRaises(PermissionError):
                p.execute_transport()
