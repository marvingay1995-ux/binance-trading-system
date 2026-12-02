import unittest
from unittest.mock import patch
from btc_engine import r1_integrated_offline_boundary as boundary
from btc_engine import r1_offline_transport_policy as transport
from btc_engine.r1_offline_http_response import security_decision


class BTC081EvidenceGateTests(unittest.TestCase):
    def test_existing_denials_remain_strict(self):
        gate = security_decision()
        for key in ("independent_security_review_complete", "real_http_client_implemented",
                    "tls_dns_redirect_controls_verified", "external_json_admission_authorized",
                    "real_market_data_ingestion_authorized", "h01_backtesting_authorized",
                    "paper_trading_authorized", "live_spot_authorized",
                    "binance_credentials_authorized", "order_execution_authorized",
                    "docker_execution_authorized", "spend_authorized"):
            with self.subTest(key=key):
                self.assertIs(gate[key], False)

    def test_external_entrypoints_unconditionally_deny(self):
        for execute in (boundary.execute_external, transport.execute_transport):
            for args in ((), ("1h",), (transport.build_request("4h"),)):
                with self.subTest(execute=execute, args=args):
                    with self.assertRaises(PermissionError):
                        execute(*args)

    def test_offline_reports_do_not_grant_permission(self):
        with patch("socket.socket", side_effect=AssertionError("network denied")), patch(
                "socket.getaddrinfo", side_effect=AssertionError("DNS denied")):
            for interval in ("1h", "4h"):
                report = boundary._fixed_report(interval)
                self.assertIs(report["synthetic_only"], True)
                for key in ("network_authorized", "authentic_data_authorized", "order_authorized"):
                    self.assertIs(report[key], False)

    def test_review_completion_does_not_implicitly_authorize(self):
        gate = dict(security_decision(), independent_security_review_complete=True)
        with patch.object(boundary, "security_decision", return_value=gate):
            with self.assertRaises(PermissionError):
                boundary._fixed_report("1h")
