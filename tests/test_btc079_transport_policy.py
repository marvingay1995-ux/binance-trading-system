import unittest
from dataclasses import replace
from unittest.mock import patch

from btc_engine import r1_offline_transport_policy as p


class BTC079TransportTests(unittest.TestCase):
    def setUp(self):
        self.spec = p.build_request("1h")
        # Invented metadata; these literals are never contacted or resolved.
        self.args = dict(answers=("8.8.8.8",), peer="8.8.8.8",
                         tls_verified=True, tls_hostname=p.HOST, status=200,
                         redirected=False, content_type="application/json",
                         encoding="identity", byte_count=246, connect_ms=100,
                         read_ms=200, attempt=1, total_ms=300, shutdown=False)

    def check(self, **changes):
        return p.simulate_transport(self.spec, **dict(self.args, **changes))

    def denied(self, **changes):
        with self.assertRaises(PermissionError):
            self.check(**changes)

    def test_valid_simulation_never_grants_access(self):
        for interval in ("1h", "4h"):
            self.spec = p.build_request(interval)
            with patch("socket.socket", side_effect=AssertionError("socket")), patch(
                    "socket.getaddrinfo", side_effect=AssertionError("DNS")):
                result = self.check()
            self.assertTrue(result.pop("synthetic_policy_passed"))
            self.assertTrue(all(v is False for v in result.values()))

    def test_invalid_intervals(self):
        for value in ("15m", "1H", None, [], True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                p.build_request(value)

    def test_request_tampering(self):
        for changes in (dict(method="POST"), dict(scheme="http"), dict(host="evil.invalid"),
                        dict(port=8443), dict(path="/api/v3/order"),
                        dict(query=(("symbol", "ETHUSDT"),)), dict(port=True)):
            with self.subTest(changes=changes), self.assertRaises(PermissionError):
                p.validate_request(replace(self.spec, **changes))

    def test_non_global_and_special_addresses(self):
        for addr in ("127.0.0.1", "10.0.0.1", "169.254.169.254", "100.64.0.1",
                     "0.0.0.0", "224.0.0.1", "::1", "fe80::1", "fc00::1",
                     "::ffff:8.8.8.8", "2002:0808:0808::1", "192.0.2.1", "invalid"):
            with self.subTest(addr=addr):
                self.denied(answers=("8.8.8.8", addr))

    def test_dns_and_peer_mismatch(self):
        for changes in (dict(answers=()), dict(answers=["8.8.8.8"]),
                        dict(answers=("8.8.8.8",)*9), dict(peer="1.1.1.1")):
            self.denied(**changes)

    def test_tls(self):
        self.denied(tls_verified=False)
        self.denied(tls_verified=1)
        self.denied(tls_hostname="evil.invalid")

    def test_redirect_and_status(self):
        self.denied(redirected=True)
        for status in (301, 302, 307, 429, 500, "200"):
            self.denied(status=status)

    def test_content(self):
        self.denied(content_type="text/html")
        self.denied(encoding="gzip")

    def test_resource_limits(self):
        for changes in (dict(byte_count=0), dict(byte_count=8193), dict(byte_count=True),
                        dict(connect_ms=2001), dict(read_ms=3001), dict(attempt=3),
                        dict(attempt=0), dict(total_ms=5001), dict(total_ms=299),
                        dict(read_ms=-1)):
            self.denied(**changes)

    def test_shutdown_and_execution_denial(self):
        self.denied(shutdown=True)
        self.denied(shutdown=None)
        with self.assertRaisesRegex(PermissionError, "BTC079_EXTERNAL_TRANSPORT_NO_GO"):
            p.execute_transport(self.spec, **self.args)
