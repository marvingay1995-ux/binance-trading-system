import unittest
from unittest.mock import patch
from btc_engine import r1_integrated_offline_boundary as boundary
from btc_engine.r1_offline_http_response import security_decision


class BTC082GovernanceTests(unittest.TestCase):
    def test_proposal_fields_do_not_extend_gate_schema(self):
        good = security_decision()
        self.assertEqual(boundary._fixed_report("1h")["candle_count"], 3)
        for proposal in ({"solo_operator_amendment": True},
                         {"owner_risk_accepted": True},
                         {"automated_review_complete": True}):
            with self.subTest(proposal=proposal), patch.object(
                    boundary, "security_decision", return_value=dict(good, **proposal)):
                with self.assertRaisesRegex(PermissionError, "AUTHORIZATION_CHANGED"):
                    boundary._fixed_report("1h")

    def test_review_status_and_external_permissions_fail_closed(self):
        good = security_decision()
        for key in ("independent_security_review_complete",
                    "external_json_admission_authorized",
                    "real_market_data_ingestion_authorized",
                    "live_spot_authorized", "spend_authorized"):
            with self.subTest(key=key), patch.object(
                    boundary, "security_decision", return_value=dict(good, **{key: True})):
                with self.assertRaisesRegex(PermissionError, "AUTHORIZATION_CHANGED"):
                    boundary._fixed_report("4h")

    def test_external_execution_cannot_accept_owner_override(self):
        with self.assertRaises(PermissionError):
            boundary.execute_external(owner_approved=True, independent_review=True)
