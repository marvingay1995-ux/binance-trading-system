import unittest
import os
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch
from btc_engine import r1_transport_contract as c
from btc_engine import r1_restricted_transport as x
from btc_engine import r1_transport_http as h
from btc_engine import r1_transport_supervisor as s
from btc_engine import r1_transport_quarantine as q
from btc_engine.r1_disabled_market_adapter import invented_fixture, OfflineShutdown

class BTC088Boundaries(unittest.TestCase):
    def test_framing(self):
        raw = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n[]"
        self.assertEqual(h.parse(raw), b"[]")
        for bad in (raw+b"x", raw[:-1], raw.replace(b"200 OK", b"302 Found"), raw.replace(b"Content-Length: 2", b"Content-Length: 2\r\nContent-Length: 2"), raw.replace(b"Content-Length: 2", b"Transfer-Encoding: chunked")):
            with self.assertRaises(ValueError):
                h.parse(bad)
    def test_budget(self):
        self.assertEqual(h.budget(((1,2,3,100,2,"success"),)), (6,2,100))
        with self.assertRaises(ValueError):
            h.budget(((1,2000,3000,100,2,"success"),))
    def test_supervisor(self):
        state = OfflineShutdown()
        s.check_offline(state, 4999)
        with self.assertRaises(PermissionError):
            s.check_offline(state, 5000)
        state.request_stop()
        with self.assertRaises(PermissionError):
            s.check_offline(state, 0)
        with self.assertRaises(PermissionError):
            s.require_isolation(verified=True)
    def test_quarantine(self):
        now = 1440006000
        raw = invented_fixture("1h", now)
        attempts = ((1,2,3,100,len(raw),"success"),)
        report = q.report("1h", now, raw, attempts, shutdown=OfflineShutdown())
        self.assertFalse(report["persisted"])
        self.assertFalse(report["operationally_verified"])
        with self.assertRaises(PermissionError):
            q.report("1h", now, raw.replace(b'"100"', b'"101"', 1), attempts, shutdown=OfflineShutdown())


class BTC088StreamAdversarial(unittest.TestCase):
    raw = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n[]"

    def test_every_fragment_boundary(self):
        for boundary in range(1,len(self.raw)):
            with self.subTest(boundary=boundary):
                ledger = c.ByteBudget()
                parser = h.IncrementalResponse(ledger)
                parser.feed(self.raw[:boundary])
                parser.feed(self.raw[boundary:])
                self.assertEqual(parser.finish(), b"[]")
                self.assertEqual(ledger.body,2)
                self.assertEqual(ledger.headers,len(self.raw)-2)

    def test_one_byte_fragments(self):
        parser = h.IncrementalResponse(c.ByteBudget())
        for byte in self.raw:
            parser.feed(bytes((byte,)))
        self.assertEqual(parser.finish(),b"[]")

    def test_duplicate_case_and_ambiguous_lengths(self):
        for header in (b"content-length: 2",b"Content-Length: 02",b"Content-Length: +2",
                       b"Content-Length: 2,2",b"Content-Length: 0",b"Content-Length: 8193"):
            raw = self.raw.replace(b"Content-Length: 2",b"Content-Length: 2\r\n"+header)
            with self.subTest(header=header), self.assertRaises(c.PolicyError):
                h.parse(raw)

    def test_framing_alternatives_rejected(self):
        for header in (b"Content-Encoding: gzip",b"Transfer-Encoding: chunked",b"Trailer: x",
                       b"Connection: keep-alive",b" Content-Type: application/json",b"X: a\tb"):
            with self.subTest(header=header), self.assertRaises(c.PolicyError):
                h.parse(self.raw.replace(b"\r\n\r\n",b"\r\n"+header+b"\r\n\r\n"))

    def test_unacceptable_status_never_retryable(self):
        for status in (b"301 Moved",b"403 Forbidden",b"418 Teapot",b"429 Too Many",b"500 Error"):
            with self.subTest(status=status), self.assertRaises(c.PolicyError):
                h.parse(self.raw.replace(b"200 OK",status))

    def test_terminal_parser(self):
        parser = h.IncrementalResponse(c.ByteBudget())
        parser.feed(self.raw)
        parser.finish()
        with self.assertRaises(c.PolicyError):
            parser.feed(b"x")
        with self.assertRaises(c.PolicyError):
            parser.finish()

    def test_failed_parser_terminal(self):
        parser = h.IncrementalResponse(c.ByteBudget())
        with self.assertRaises(c.PolicyError):
            parser.feed(b"x"*8192)
        with self.assertRaises(c.PolicyError):
            parser.feed(self.raw)

    def test_incomplete_headers(self):
        parser = h.IncrementalResponse(c.ByteBudget())
        parser.feed(self.raw[:10])
        with self.assertRaises(c.PolicyError):
            parser.finish()

    def test_cumulative_headers_across_attempts(self):
        ledger = c.ByteBudget(headers=8150)
        with self.assertRaises(c.PolicyError):
            h.IncrementalResponse(ledger).feed(self.raw)

    def test_cumulative_body_across_attempts(self):
        ledger = c.ByteBudget(body=8191)
        with self.assertRaises(c.PolicyError):
            h.IncrementalResponse(ledger).feed(self.raw)

    def test_bounded_channel_exchange(self):
        channel = x._InventedChannel(b"[]")
        ledger = c.ByteBudget()
        result = h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,ledger,lambda:None)
        self.assertEqual(result,b"[]")
        self.assertTrue(channel.closed)
        self.assertEqual(ledger.attempts,1)

    def test_check_failure_closes_channel(self):
        channel = x._InventedChannel(b"[]")
        def denied():
            raise PermissionError("invented shutdown")
        with self.assertRaises(PermissionError):
            h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,c.ByteBudget(),denied)
        self.assertTrue(channel.closed)

    def test_partial_writes(self):
        channel = x._InventedChannel(b"[]")
        channel.send = lambda payload: 1
        self.assertEqual(h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,
                                    c.ByteBudget(),lambda:None),b"[]")

    def test_zero_write_closes(self):
        channel = x._InventedChannel(b"[]")
        channel.send = lambda payload: 0
        with self.assertRaises(c.PolicyError):
            h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,c.ByteBudget(),lambda:None)
        self.assertTrue(channel.closed)

    def test_timeout_preserves_ledger(self):
        channel = x._InventedChannel(b"[]")
        recv = Mock(side_effect=[self.raw[:-2],TimeoutError()])
        channel.recv = recv
        ledger = c.ByteBudget()
        with self.assertRaises(c.TransientTimeout):
            h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,ledger,lambda:None)
        self.assertEqual(ledger.headers,len(self.raw)-2)
        self.assertEqual(ledger.attempts,1)
        self.assertTrue(channel.closed)

    def test_invalid_read_type(self):
        channel = x._InventedChannel(b"[]")
        channel.recv = lambda maximum: "not bytes"
        with self.assertRaises(c.PolicyError):
            h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,c.ByteBudget(),lambda:None)
        self.assertTrue(channel.closed)

    def test_whole_send_deadline_not_reset(self):
        channel = x._InventedChannel(b"[]")
        now = [0.0]
        def send(payload):
            now[0] += 1.1
            return 1
        channel.send = send
        with self.assertRaises(c.TransientTimeout):
            h._exchange(channel,c.build("1h",1440006000),c.Deadline(0,5),lambda:now[0],
                        c.ByteBudget(),lambda:None)
        self.assertTrue(channel.closed)

    def test_retry_once_reuses_pin_and_ledger(self):
        from btc_engine.r1_transport_resolver import ResolutionPin
        first,second = x._InventedChannel(b"[]"),x._InventedChannel(b"[]")
        first.recv = Mock(side_effect=[self.raw[:-2],TimeoutError()])
        ledger = c.ByteBudget()
        result = h._exchange_sequence((first,second),c.build("1h",1440006000),c.Deadline(0,5),
                                     lambda:0,ledger,lambda:None,ResolutionPin(("8.8.8.8",),5))
        self.assertEqual(result,b"[]")
        self.assertEqual(ledger.attempts,2)
        self.assertGreater(ledger.headers,len(self.raw)-2)
        self.assertTrue(first.closed and second.closed)

    def test_status_failure_does_not_retry(self):
        from btc_engine.r1_transport_resolver import ResolutionPin
        first,second = x._InventedChannel(b"[]"),x._InventedChannel(b"[]")
        first.data = first.data.replace(b"200 OK",b"429 Too Many")
        second.recv = Mock(side_effect=AssertionError("must not retry"))
        ledger = c.ByteBudget()
        with self.assertRaises(c.PolicyError):
            h._exchange_sequence((first,second),c.build("1h",1440006000),c.Deadline(0,5),
                                 lambda:0,ledger,lambda:None,ResolutionPin(("8.8.8.8",),5))
        self.assertEqual(ledger.attempts,1)
        self.assertTrue(first.closed and second.closed)

    def test_second_timeout_is_terminal(self):
        from btc_engine.r1_transport_resolver import ResolutionPin
        channels = (x._InventedChannel(b"[]"),x._InventedChannel(b"[]"))
        for channel in channels:
            channel.recv = Mock(side_effect=TimeoutError())
        ledger = c.ByteBudget()
        with self.assertRaises(c.TransientTimeout):
            h._exchange_sequence(channels,c.build("1h",1440006000),c.Deadline(0,5),lambda:0,
                                 ledger,lambda:None,ResolutionPin(("8.8.8.8",),5))
        self.assertEqual(ledger.attempts,2)
        self.assertTrue(all(channel.closed for channel in channels))


class BTC088LifecycleAndPersistence(unittest.TestCase):
    def claim(self):
        fields = frozenset(("unprivileged","process_group","readonly_code","private_quarantine",
            "no_project_writes","cpu","memory","process_count","default_deny_egress",
            "designated_resolver_only","pinned_peer_443_only","no_inherited_secrets"))
        return s.IsolationClaim("linux",1000,1,(),"8.8.8.8",fields)

    def worker(self):
        worker = Mock(exitcode=0)
        worker.is_alive.return_value = False
        worker.result.return_value = b"invented"
        return worker

    def test_claim_is_not_authority(self):
        result = s.validate_capabilities(self.claim())
        self.assertFalse(result["os_enforcement_verified"])
        with self.assertRaises(PermissionError):
            s.require_isolation(claim=self.claim(),verified=True)

    def test_all_missing_capabilities(self):
        from dataclasses import replace
        claim = self.claim()
        for capability in claim.enforced:
            with self.subTest(capability=capability), self.assertRaises(PermissionError):
                s.validate_capabilities(replace(claim,enforced=claim.enforced-{capability}))

    def test_platform_privilege_environment_limits(self):
        from dataclasses import replace
        for fields in ({"platform":"windows"},{"uid":0},{"environment":("SECRET=invented",)},
                       {"cpu_seconds":3},{"max_processes":2},{"peer":"127.0.0.1"}):
            with self.subTest(fields=fields), self.assertRaises(PermissionError):
                s.validate_capabilities(replace(self.claim(),**fields))

    def test_worker_success_closes(self):
        worker = self.worker()
        self.assertEqual(s._supervise(worker,self.claim(),OfflineShutdown(),c.Deadline(0,5),lambda:0),b"invented")
        worker.close.assert_called_once()
        worker.terminate_group.assert_not_called()

    def test_failed_exit_closes(self):
        worker = self.worker()
        worker.exitcode = 1
        with self.assertRaises(c.PolicyError):
            s._supervise(worker,self.claim(),OfflineShutdown(),c.Deadline(0,5),lambda:0)
        worker.close.assert_called_once()

    def test_stuck_group_escalates(self):
        worker = self.worker()
        worker.is_alive.side_effect = [True,True,False]
        s._cleanup(worker,c.Deadline(0,5),lambda:0)
        worker.terminate_group.assert_called_once()
        worker.kill_group.assert_called_once()
        worker.close.assert_called_once()

    def test_unkillable_group_rejected(self):
        worker = self.worker()
        worker.is_alive.return_value = True
        with self.assertRaises(c.PolicyError):
            s._cleanup(worker,c.Deadline(0,5),lambda:0)
        worker.close.assert_called_once()

    def test_terminate_exception_still_kills(self):
        worker = self.worker()
        worker.is_alive.return_value = True
        worker.terminate_group.side_effect = OSError("invented")
        with self.assertRaises(c.PolicyError):
            s._cleanup(worker,c.Deadline(0,5),lambda:0)
        worker.kill_group.assert_called_once()
        worker.close.assert_called_once()

    def test_shutdown_before_start(self):
        worker = self.worker()
        shutdown = OfflineShutdown()
        shutdown.request_stop()
        with self.assertRaises(PermissionError):
            s._supervise(worker,self.claim(),shutdown,c.Deadline(0,5),lambda:0)
        worker.start.assert_not_called()

    def test_shutdown_after_start_cleanup(self):
        worker = self.worker()
        shutdown = OfflineShutdown()
        worker.start.side_effect = shutdown.request_stop
        with self.assertRaises(PermissionError):
            s._supervise(worker,self.claim(),shutdown,c.Deadline(0,5),lambda:0)
        worker.close.assert_called_once()

    def test_invalid_worker_result(self):
        worker = self.worker()
        for value in (b"",b"x"*32769,"text"):
            worker.result.return_value = value
            with self.subTest(value_type=type(value).__name__), self.assertRaises(c.PolicyError):
                s._supervise(worker,self.claim(),OfflineShutdown(),c.Deadline(0,5),lambda:0)

    def persistence_args(self):
        raw = invented_fixture("1h",1440006000)
        return ("1h",raw,((0,0,0,100,len(raw),"success"),))

    def test_atomic_quarantine_or_platform_denial(self):
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root,0o700)
            if os.name != "posix":
                with self.assertRaisesRegex(PermissionError,"ACL_BACKEND_UNAVAILABLE"):
                    q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
                self.assertEqual(list(Path(root).iterdir()),[])
                return
            result = q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            self.assertTrue(q._verify_invented(root,"a"*32,result["bundle_sha256"],shutdown=OfflineShutdown())["integrity_valid"])
            self.assertEqual(len(list(Path(root).iterdir())),1)
            self.assertEqual(os.stat(Path(root)/result["filename"]).st_mode & 0o777,0o600)
            with self.assertRaises(FileExistsError):
                q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            self.assertEqual(len(list(Path(root).iterdir())),1)

    def test_quarantine_rejects_nonregistered_data_before_io(self):
        args = self.persistence_args()
        with patch.object(q,"_root") as root, self.assertRaises(PermissionError):
            q._persist_invented("unused",args[0],args[1]+b" ",args[2],shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
        root.assert_not_called()

    def test_quarantine_write_failure_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root,0o700)
            if os.name != "posix":
                with self.assertRaises(PermissionError):
                    q._root(root)
                return
            with patch.object(q.os,"write",side_effect=OSError("invented write failure")), self.assertRaises(OSError):
                q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            self.assertEqual(list(Path(root).iterdir()),[])

    def test_quarantine_integrity_rejects_wrong_digest(self):
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root,0o700)
            if os.name != "posix":
                with self.assertRaises(PermissionError):
                    q._root(root)
                return
            q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            with self.assertRaises(c.PolicyError):
                q._verify_invented(root,"a"*32,"0"*64,shutdown=OfflineShutdown())

    def test_quarantine_root_symlink_denied(self):
        with tempfile.TemporaryDirectory() as root:
            if os.name != "posix":
                with self.assertRaises(PermissionError):
                    q._root(root)
                return
            target = Path(root)/"target"
            target.mkdir(mode=0o700)
            link = Path(root)/"link"
            link.symlink_to(target,target_is_directory=True)
            with self.assertRaises(OSError):
                q._root(link)

    def test_invented_integrated_session(self):
        for interval in ("1h","4h"):
            report = x.review_fixture(interval,shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            self.assertEqual(report["operational_controls_verified"],0)
            self.assertTrue(report["channel_closed"])
            self.assertFalse(report["external_execution"])
            self.assertFalse(report["persisted"])
            self.assertEqual(report["provenance"]["session"],"a"*32)

    def test_quarantine_post_publish_failure_cleanup(self):
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root,0o700)
            if os.name != "posix":
                with self.assertRaises(PermissionError):
                    q._root(root)
                return
            with patch.object(q,"_read_at",return_value=b"invented corruption"), self.assertRaises(c.PolicyError):
                q._persist_invented(root,*self.persistence_args(),shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            self.assertEqual(list(Path(root).iterdir()),[])

    def test_quarantine_insecure_root_denied(self):
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root,0o755)
            with self.assertRaises(PermissionError):
                q._root(root)

    def test_complete_invented_provenance(self):
        import json
        args = self.persistence_args()
        bundle = json.loads(q._bundle(*args,OfflineShutdown(),"a"*32,"b"*40))
        metadata = bundle["content"]["metadata"]
        self.assertEqual(metadata["clock_source"],"fixed-invented-clock")
        self.assertEqual(metadata["receipt_utc"],"1970-01-17T16:00:06Z")
        self.assertEqual(metadata["tls"]["verification"],"offline-substitute-only")
        self.assertFalse(metadata["authentic"])
        self.assertEqual(len(metadata["raw_sha256"]),64)
