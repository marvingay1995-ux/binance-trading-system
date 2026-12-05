import unittest
from dataclasses import replace
from itertools import chain, repeat

from support.btc090f_supervisor_contract import (
    CONTROLS, MAX_EVIDENCE_AGE, SECOND, Evidence, Refusal, ScriptedWorker, supervise,
)

COMMIT = "a" * 40
CONFIG = "b" * 64
NOW = 100 * SECOND
TEARDOWN = ["terminate", "reap", "residuals"]
FULL_RUN = ["launch", "execution", *TEARDOWN]


class SupervisorContractTests(unittest.TestCase):
    def setUp(self):
        self.evidence = Evidence(COMMIT, CONFIG, NOW, CONTROLS)
        self.worker = ScriptedWorker()

    def run_model(self, *, times=(), signals=(), clock=None):
        ticks = chain(times, repeat(NOW))
        shutdown = chain(signals, repeat(False))
        return supervise(
            self.evidence, commit=COMMIT, configuration=CONFIG,
            clock=clock if clock is not None else lambda: next(ticks),
            shutdown=lambda: next(shutdown), worker=self.worker,
        )

    def assert_denied(self, status, **kwargs):
        result = self.run_model(**kwargs)
        self.assertEqual(result.status, status)
        self.assertEqual(self.worker.events, [])

    def test_missing_evidence(self):
        self.evidence = None
        self.assert_denied("missing_or_invalid_evidence")

    def test_stale_and_future_evidence(self):
        for stamp in (NOW - MAX_EVIDENCE_AGE - 1, NOW + 1):
            with self.subTest(stamp=stamp):
                self.evidence = replace(self.evidence, observed_ns=stamp)
                self.assert_denied("evidence_outside_time_window")

    def test_evidence_expires_before_launch(self):
        self.evidence = replace(self.evidence, observed_ns=NOW - MAX_EVIDENCE_AGE)
        self.assert_denied("evidence_outside_time_window", times=(NOW, NOW + 1))

    def test_wrong_commit_and_configuration(self):
        original = self.evidence
        for change in ({"commit": "c" * 40}, {"configuration": "d" * 64}):
            with self.subTest(change=change):
                self.evidence = replace(original, **change)
                self.assert_denied("identity_mismatch")

    def test_malformed_evidence(self):
        original = self.evidence
        for change in ({"observed_ns": True}, {"commit": "x"}, {"origin": "native"},
                       {"confirmed": set(CONTROLS)}, {"denied": frozenset({"unknown"})}):
            with self.subTest(change=change):
                self.evidence = replace(original, **change)
                self.assert_denied("malformed_evidence")

    def test_contradictory_evidence(self):
        self.evidence = replace(self.evidence, denied=frozenset({"cpu_limit"}))
        self.assert_denied("contradictory_evidence")

    def test_unverified_egress(self):
        self.evidence = replace(self.evidence, confirmed=CONTROLS - {"external_egress_denied"})
        self.assert_denied("egress_unverified")

    def test_each_worker_restriction_is_required(self):
        original = self.evidence
        for control in sorted(CONTROLS - {"external_egress_denied"}):
            with self.subTest(control=control):
                self.evidence = replace(original, confirmed=CONTROLS - {control})
                self.assert_denied("worker_restrictions_unverified")

    def test_shutdown_before_launch(self):
        self.assert_denied("shutdown", signals=(True,))

    def test_shutdown_during_execution(self):
        result = self.run_model(signals=(False, False, True))
        self.assertEqual(result.status, "shutdown")
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_deadline_before_launch(self):
        self.assert_denied("deadline", times=(NOW, NOW + 5 * SECOND))

    def test_deadline_during_execution(self):
        result = self.run_model(times=chain((NOW,) * 3, repeat(NOW + 5 * SECOND)))
        self.assertEqual(result.status, "deadline")
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_invalid_or_nonmonotonic_clock(self):
        for bad in (True, float("nan"), float("inf"), -1, NOW - 1):
            with self.subTest(bad=bad):
                self.assert_denied("invalid_clock", times=(NOW, bad))

    def test_clock_exception_before_launch(self):
        def broken_clock():
            raise ValueError("invented clock failure")

        self.assert_denied("model_exception", clock=broken_clock)

    def test_stalled_cleanup_counts_toward_deadline(self):
        result = self.run_model(times=chain((NOW,) * 4, repeat(NOW + 6 * SECOND)))
        self.assertEqual(result.status, "deadline")
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_termination_failure_still_reaps_and_checks_residuals(self):
        self.worker.terminate = False
        result = self.run_model()
        self.assertEqual(result.status, "terminate_unconfirmed")
        self.assertFalse(result.cleanup_confirmed)
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_reaping_exception_still_checks_residuals(self):
        self.worker.fault_at = "reap"
        result = self.run_model()
        self.assertEqual(result.status, "model_exception")
        self.assertFalse(result.cleanup_confirmed)
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_surviving_workers_and_residual_resources(self):
        for counts in ((1, 0), (0, 1), (False, 0), (0,), [0, 0]):
            with self.subTest(counts=counts):
                self.worker = ScriptedWorker(residuals=counts)
                result = self.run_model()
                self.assertEqual(result.status, "residuals_unconfirmed")
                self.assertFalse(result.cleanup_confirmed)

    def test_malformed_worker_response_still_cleans_up(self):
        for value in (True, None, ["complete"], "incomplete"):
            with self.subTest(value=value):
                self.worker = ScriptedWorker(execution=value)
                self.assertEqual(self.run_model().status, "invalid_worker_result")
                self.assertEqual(self.worker.events, FULL_RUN)

    def test_launch_exception_still_triggers_teardown(self):
        self.worker.fault_at = "launch"
        self.assertEqual(self.run_model().status, "model_exception")
        self.assertEqual(self.worker.events, ["launch", *TEARDOWN])

    def test_success_is_simulated_and_teardown_is_complete(self):
        result = self.run_model()
        self.assertEqual(result.status, "complete")
        self.assertTrue(result.cleanup_confirmed)
        self.assertTrue(result.simulated)
        self.assertEqual(result.operational_controls_verified, 0)
        self.assertEqual(self.worker.events, FULL_RUN)


class SupervisorRemediationTests(unittest.TestCase):
    def setUp(self):
        self.evidence = Evidence(COMMIT, CONFIG, NOW, CONTROLS)
        self.worker = ScriptedWorker()

    def run_model(self, *, clock=lambda: NOW, shutdown=lambda: False,
                  session="offline-session"):
        return supervise(
            self.evidence, commit=COMMIT, configuration=CONFIG,
            clock=clock, shutdown=shutdown, worker=self.worker, session=session,
        )

    def test_success_shaped_exception_before_launch(self):
        def clock():
            raise Refusal("complete")

        result = self.run_model(clock=clock)
        self.assertEqual(result.status, "model_exception")
        self.assertEqual(result.events, ())
        self.assertFalse(result.cleanup_confirmed)

    def test_callback_exceptions_at_every_lifecycle_checkpoint(self):
        for call in range(1, 8):
            with self.subTest(call=call):
                self.worker = ScriptedWorker()
                signals = iter([False] * (call - 1) + [None])

                def shutdown():
                    if next(signals, False) is None:
                        raise Refusal("complete")
                    return False

                result = self.run_model(shutdown=shutdown)
                self.assertEqual(result.status, "model_exception")
                if call == 1:
                    self.assertEqual(result.events, ())
                else:
                    self.assertEqual(result.events[-3:], tuple(TEARDOWN))
                if call in (4, 5, 6):
                    self.assertFalse(result.cleanup_confirmed)
                    self.assertTrue(result.cleanup_issues)

    def test_instance_level_worker_method_is_rejected(self):
        calls = []
        self.worker.step = lambda phase: calls.append(phase) or True
        result = self.run_model()
        self.assertEqual(result.status, "invalid_script")
        self.assertEqual(result.events, ())
        self.assertEqual(calls, [])

    def test_unexpected_script_objects_and_fields_are_rejected(self):
        for worker, expected in (
            ({"execution": "complete"}, "invalid_worker"),
            (ScriptedWorker(fault_at="made-up"), "invalid_script"),
            (ScriptedWorker(fault_kind=[]), "invalid_script"),
        ):
            with self.subTest(expected=expected):
                self.worker = worker
                result = self.run_model()
                self.assertEqual(result.status, expected)
                self.assertEqual(result.events, ())

    def test_fabricated_events_and_nonprimitive_response_are_rejected(self):
        self.worker.events[:] = FULL_RUN
        self.assertEqual(self.run_model().status, "invalid_script")

        class PretendComplete(str):
            def __eq__(self, other):
                raise AssertionError("comparison hook ran")

        self.worker = ScriptedWorker(execution=PretendComplete("complete"))
        result = self.run_model()
        self.assertEqual(result.status, "invalid_worker_result")
        self.assertEqual(result.events, tuple(FULL_RUN))

    def test_post_validation_mutation_cannot_change_snapshots(self):
        calls = 0

        def shutdown():
            nonlocal calls
            calls += 1
            if calls == 2:
                object.__setattr__(self.evidence, "denied", frozenset({"cpu_limit"}))
                object.__setattr__(self.evidence, "session", "other")
                self.worker.events[:] = ["fabricated"]
                self.worker.execution = "invalid"
            return False

        result = self.run_model(shutdown=shutdown)
        self.assertEqual(result.status, "complete")
        self.assertEqual(result.events, tuple(FULL_RUN))
        self.assertEqual(self.worker.events, FULL_RUN)

    def test_contradictory_claim_cannot_be_repaired_by_a_callback(self):
        self.evidence = replace(self.evidence, denied=frozenset({"cpu_limit"}))
        calls = []

        def clock():
            calls.append("clock")
            object.__setattr__(self.evidence, "denied", frozenset())
            return NOW

        self.assertEqual(self.run_model(clock=clock).status, "contradictory_evidence")
        self.assertEqual(calls, [])

    def test_session_identity_must_match(self):
        result = self.run_model(session="different-session")
        self.assertEqual(result.status, "identity_mismatch")
        self.assertEqual(result.events, ())

    def test_evidence_can_expire_after_launch(self):
        self.evidence = replace(self.evidence, observed_ns=NOW - MAX_EVIDENCE_AGE)
        ticks = chain((NOW, NOW, NOW), repeat(NOW + 1))
        result = self.run_model(clock=lambda: next(ticks))
        self.assertEqual(result.status, "evidence_outside_time_window")
        self.assertEqual(result.events, tuple(FULL_RUN))

    def test_interruptions_after_launch_and_in_each_cleanup_stage(self):
        for error, kind in ((KeyboardInterrupt, "interrupt"), (SystemExit, "exit")):
            for phase in ("execution", *TEARDOWN):
                with self.subTest(error=error, phase=phase):
                    self.worker = ScriptedWorker(fault_at=phase, fault_kind=kind)
                    with self.assertRaises(error) as raised:
                        self.run_model()
                    result = raised.exception.supervisor_outcome
                    self.assertEqual(result.status, "interrupted")
                    self.assertEqual(result.events, tuple(FULL_RUN))
                    self.assertEqual(result.cleanup_confirmed, phase == "execution")

    def test_cleanup_interrupt_preserves_primary_failure(self):
        self.worker = ScriptedWorker(launch=False, fault_at="reap", fault_kind="exit")
        with self.assertRaises(SystemExit) as raised:
            self.run_model()
        result = raised.exception.supervisor_outcome
        self.assertEqual(result.status, "invalid_launch_result")
        self.assertEqual(result.cleanup_issues, ("reap: interrupted",))
        self.assertEqual(result.events, ("launch", *TEARDOWN))

    def test_partial_launch_and_cleanup_failures_are_reported_separately(self):
        self.worker = ScriptedWorker(launch=False, terminate=False, residuals=(2, 3))
        result = self.run_model()
        self.assertEqual(result.status, "invalid_launch_result")
        self.assertFalse(result.cleanup_confirmed)
        self.assertEqual(result.residual_counts, (2, 3))
        self.assertEqual(result.cleanup_issues, (
            "terminate: terminate_unconfirmed", "residuals: residuals_unconfirmed",
        ))
        self.assertEqual(result.events, ("launch", *TEARDOWN))

    def test_shutdown_immediately_before_return(self):
        signals = chain([False] * 6, (True,))
        result = self.run_model(shutdown=lambda: next(signals))
        self.assertEqual(result.status, "shutdown")
        self.assertEqual(result.events, tuple(FULL_RUN))

    def test_invalid_clock_during_teardown_is_not_masked(self):
        ticks = chain([NOW] * 4, (True,), repeat(NOW))
        result = self.run_model(clock=lambda: next(ticks))
        self.assertEqual(result.status, "invalid_clock")
        self.assertFalse(result.cleanup_confirmed)
        self.assertEqual(result.events, tuple(FULL_RUN))
