import unittest
from unittest.mock import patch, MagicMock
from btc_engine import r1_integrated_offline_boundary as p
from btc_engine.r1_offline_http_response import security_decision


class BTC080AHardeningTests(unittest.TestCase):
    def test_gate_schema(self):
        good = security_decision()
        for bad in ({}, dict(good, extra=False), dict(good, live_spot_authorized=0),
                    dict(good, real_http_client_implemented=True),
                    dict(good, decision="GO_LIVE"),
                    {k:v for k,v in good.items() if k != "spend_authorized"}):
            with self.subTest(bad=bad), patch.object(p, "security_decision", return_value=bad):
                with patch.object(p, "review_invented_response") as parser:
                    with self.assertRaises(PermissionError):
                        p.verify_sequence("1h", (), shutdown=False)
                    parser.assert_not_called()

    def test_report_digest_binds_fields(self):
        report = p._fixed_report("1h")
        self.assertNotEqual(p._report_digest(report),
                            p._report_digest(dict(report, candle_count=99)))

    def fake_worker(self):
        ctx = MagicMock()
        receiver, sender, process = MagicMock(), MagicMock(), MagicMock()
        ctx.Pipe.return_value = receiver, sender
        ctx.Process.return_value = process
        process.is_alive.return_value = False
        process.exitcode = 0
        process.pid = 123
        receiver.poll.return_value = True
        receiver.recv_bytes.side_effect = [p._report_digest(p._fixed_report("1h")), EOFError()]
        return ctx, receiver, sender, process

    def test_worker_success_and_cleanup(self):
        ctx, receiver, sender, process = self.fake_worker()
        with patch.object(p.multiprocessing, "get_context", return_value=ctx):
            self.assertEqual(p.run_fixed_worker("1h"), p._fixed_report("1h"))
        process.close.assert_called_once()
        receiver.close.assert_called_once()

    def test_worker_start_failure(self):
        ctx, receiver, sender, process = self.fake_worker()
        process.start.side_effect = OSError("start")
        process.pid = None
        with patch.object(p.multiprocessing, "get_context", return_value=ctx):
            with self.assertRaises(PermissionError):
                p.run_fixed_worker("1h")
        receiver.close.assert_called_once()
        sender.close.assert_called_once()

    def test_worker_crash(self):
        ctx, receiver, sender, process = self.fake_worker()
        process.exitcode = 1
        with patch.object(p.multiprocessing, "get_context", return_value=ctx):
            with self.assertRaises(PermissionError):
                p.run_fixed_worker("1h")
        receiver.recv_bytes.assert_not_called()

    def test_worker_timeout_killed(self):
        ctx, receiver, sender, process = self.fake_worker()
        process.is_alive.side_effect = [True, True, False]
        with patch.object(p.multiprocessing, "get_context", return_value=ctx):
            with self.assertRaises(PermissionError):
                p.run_fixed_worker("1h")
        process.kill.assert_called_once()

    def test_worker_missing_wrong_oversized_extra(self):
        for case in ("missing", "wrong", "oversized", "extra", "eof"):
            ctx, receiver, sender, process = self.fake_worker()
            if case == "missing":
                receiver.poll.return_value = False
            elif case == "wrong":
                receiver.recv_bytes.side_effect = [b"x"*64]
            elif case == "oversized":
                receiver.recv_bytes.side_effect = OSError("bad message length")
            elif case == "extra":
                receiver.recv_bytes.side_effect = [p._report_digest(p._fixed_report("1h")), b"x"]
            else:
                receiver.recv_bytes.side_effect = EOFError()
            with self.subTest(case=case), patch.object(p.multiprocessing, "get_context", return_value=ctx):
                with self.assertRaises(PermissionError):
                    p.run_fixed_worker("1h")
            receiver.close.assert_called_once()

    def test_deadline_before_start(self):
        ctx, receiver, sender, process = self.fake_worker()
        with patch.object(p.multiprocessing, "get_context", return_value=ctx), patch.object(
                p.time, "monotonic", side_effect=[0, 6]):
            with self.assertRaises(PermissionError):
                p.run_fixed_worker("1h")
        process.start.assert_not_called()

    def test_cleanup_failure_denied(self):
        ctx, receiver, sender, process = self.fake_worker()
        process.is_alive.return_value = True
        with patch.object(p.multiprocessing, "get_context", return_value=ctx):
            with self.assertRaisesRegex(PermissionError, "WORKER_CLEANUP_FAILED"):
                p.run_fixed_worker("1h")
        receiver.close.assert_called_once()
