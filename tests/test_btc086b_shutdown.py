import unittest
from unittest.mock import patch
from btc_engine import r1_disabled_market_adapter as a
from btc_engine import r1_integrated_offline_boundary as gate

NOW = 14400000 * 100 + 6000

class BTC086BShutdown(unittest.TestCase):
    def review(self, shutdown, raw=None, interval="1h"):
        if raw is None:
            raw = a.invented_fixture(interval, NOW)
        return a.review_invented(interval, NOW, raw,
            ((1, 2, 3, 100, len(raw), "success"),), shutdown=shutdown)

    def test_observable_positive_and_pre_stopped(self):
        state = a.OfflineShutdown()
        self.assertEqual(self.review(state)["rows"], 3)
        state.request_stop()
        state.request_stop()
        with patch.object(a, "_registered_bytes") as pin:
            with self.assertRaisesRegex(PermissionError, "shutdown"):
                self.review(state)
            pin.assert_not_called()

    def test_shutdown_during_real_validation(self):
        state = a.OfflineShutdown()
        original = a._validate_structure
        def stop_after_validation(*args):
            result = original(*args)
            state.request_stop()
            return result
        with patch.object(a, "_validate_structure", side_effect=stop_after_validation) as parser:
            with self.assertRaisesRegex(PermissionError, "shutdown"):
                self.review(state)
            parser.assert_called_once()

    def test_shutdown_during_report_construction(self):
        state = a.OfflineShutdown()
        original = a.hashlib.sha256
        def stop_on_digest(*args, **kwargs):
            result = original(*args, **kwargs)
            state.request_stop()
            return result
        # Gate checks also hash fixtures; isolate the report phase by stopping
        # only on the exact new registered payload.
        raw = a.invented_fixture("1h", NOW)
        def digest(*args, **kwargs):
            if args and args[0] == raw:
                return stop_on_digest(*args, **kwargs)
            return original(*args, **kwargs)
        with patch.object(a.hashlib, "sha256", side_effect=digest):
            with self.assertRaisesRegex(PermissionError, "shutdown"):
                self.review(state, raw)

    def test_invalid_shutdown_types(self):
        for state in (None, 0, True, object()):
            with self.subTest(state=state), self.assertRaisesRegex(PermissionError, "shutdown"):
                self.review(state)

    def test_actual_gate_rejects_changed_decisions(self):
        good = gate.security_decision()
        self.assertEqual(self.review(a.OfflineShutdown())["rows"], 3)
        variants = [{}, dict(good, spend_authorized=True),
                    dict(good, independent_security_review_complete=True),
                    dict(good, external_json_admission_authorized=True),
                    dict(good, owner_override=True)]
        for variant in variants:
            with self.subTest(variant=variant), patch.object(gate, "security_decision", return_value=variant), patch.object(a, "_registered_bytes") as pin:
                with self.assertRaisesRegex(PermissionError, "AUTHORIZATION_CHANGED"):
                    self.review(a.OfflineShutdown())
                pin.assert_not_called()

    def test_actual_gate_rejects_late_change(self):
        good = gate.security_decision()
        with patch.object(gate, "security_decision", side_effect=[good, dict(good, real_market_data_ingestion_authorized=True)]) as decision:
            with self.assertRaisesRegex(PermissionError, "AUTHORIZATION_CHANGED"):
                self.review(a.OfflineShutdown())
            self.assertEqual(decision.call_count, 2)

    def test_mutation_with_valid_metadata(self):
        for interval in ("1h", "4h"):
            raw = a.invented_fixture(interval, NOW)
            self.assertEqual(self.review(a.OfflineShutdown(), raw, interval)["rows"], 3)
            mutated = raw.replace(b'"100"', b'"101"', 1)
            with patch.object(a, "_validate_structure") as parser:
                with self.assertRaisesRegex(PermissionError, "invented bytes only"):
                    self.review(a.OfflineShutdown(), mutated, interval)
                parser.assert_not_called()

    def test_external_denial_with_state(self):
        with self.assertRaises(PermissionError):
            a.execute_external(shutdown=a.OfflineShutdown(), owner_approved=True)
