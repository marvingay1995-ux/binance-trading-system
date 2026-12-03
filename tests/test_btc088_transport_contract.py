import unittest
import dataclasses
import ssl
from unittest.mock import Mock, patch
from btc_engine import r1_transport_contract as c
from btc_engine import r1_transport_resolver as r
from btc_engine import r1_transport_tls as t

class BTC088Contract(unittest.TestCase):
    def test_request(self):
        self.assertEqual(c.build("1h", 1440006000)[:4], ("GET", "data-api.binance.vision", 443, "/api/v3/klines"))
        with self.assertRaises(ValueError):
            c.build("5m", 1440006000)
    def test_peer(self):
        self.assertEqual(r.pin(("8.8.8.8",), "8.8.8.8"), "8.8.8.8")
        for answers, peer in [(("8.8.8.8", "127.0.0.1"), "8.8.8.8"), (("8.8.8.8",), "1.1.1.1"), (("192.31.196.1",), "192.31.196.1")]:
            with self.assertRaises(ValueError):
                r.pin(answers, peer)
    def test_tls(self):
        self.assertTrue(t.validate_policy("data-api.binance.vision", True, True, "TLSv1.2"))
        for host, chain, name, version in [("example.com", True, True, "TLSv1.2"), ("data-api.binance.vision", False, True, "TLSv1.2"), ("data-api.binance.vision", True, False, "TLSv1.2"), ("data-api.binance.vision", True, True, "TLSv1.1")]:
            with self.assertRaises(ValueError):
                t.validate_policy(host, chain, name, version)


class BTC088ContractAdversarial(unittest.TestCase):
    def test_fixed_serialization(self):
        for interval in ("1h", "4h"):
            raw = c.serialize(c.build(interval, 1440006000))
            self.assertTrue(raw.startswith(b"GET /api/v3/klines?symbol=BTCUSDT&interval="))
            self.assertIn(b"limit=3&endTime=1439999999 HTTP/1.1", raw)
            self.assertIn(b"Host: data-api.binance.vision\r\n", raw)
            self.assertNotIn(b"Authorization", raw)

    def test_request_scope_mutations(self):
        original = c.build("1h", 1440006000)
        for index, value in ((0,"POST"),(1,"binance.com"),(2,443.0),(2,80),(3,"/api/v3/order")):
            changed = list(original)
            changed[index] = value
            with self.subTest(index=index, value=value), self.assertRaises(c.PolicyError):
                c.serialize(tuple(changed))

    def test_query_mutations(self):
        original = c.build("1h", 1440006000)
        for index, value in ((0,"ETHUSDT"),(1,"5m"),(2,True),(2,4),(3,1440000000),(3,-1)):
            query = list(original[4])
            query[index] = (query[index][0], value)
            with self.subTest(index=index, value=value), self.assertRaises(c.PolicyError):
                c.serialize(original[:4] + (tuple(query),))

    def test_identifiers(self):
        self.assertEqual(c.identifier("a"*32), "a"*32)
        for value in ("../x", "A"*32, "a"*31, 1, None):
            with self.subTest(value=value), self.assertRaises(c.PolicyError):
                c.identifier(value)

    def test_deadline_boundaries(self):
        deadline = c.Deadline.begin(lambda: 10.0)
        self.assertEqual(deadline.remaining(lambda: 11.0, cap=2, reserve=.5), 2)
        self.assertAlmostEqual(deadline.remaining(lambda: 14.0, reserve=.5), .5)
        with self.assertRaises(c.DeadlineExpired):
            deadline.remaining(lambda: 15.0)

    def test_deadline_clock_corruption(self):
        for now in (float("nan"),float("inf"), True, "0", -1):
            with self.subTest(now=now), self.assertRaises(c.PolicyError):
                c.Deadline(0,5).remaining(lambda: now)
        for end in (0,6,float("nan")):
            with self.subTest(end=end), self.assertRaises(c.PolicyError):
                c.Deadline(0,end).remaining(lambda: 0)

    def test_ledger_caps(self):
        ledger = c.ByteBudget()
        ledger.begin_attempt()
        ledger.add(headers=8192, body=8192)
        ledger.begin_attempt()
        with self.assertRaises(c.PolicyError):
            ledger.begin_attempt()
        with self.assertRaises(c.PolicyError):
            ledger.add(body=1)

    def test_ledger_types(self):
        for value in (True,-1,1.0):
            with self.subTest(value=value), self.assertRaises(c.PolicyError):
                c.ByteBudget(headers=value)

    def test_retry_classification(self):
        ledger = c.ByteBudget(attempts=1)
        self.assertTrue(c.retry_allowed(c.TransientTimeout(), ledger, c.Deadline(0,5), lambda:0))
        for error in (TimeoutError(),c.DeadlineExpired(),c.PolicyError(),PermissionError()):
            self.assertFalse(c.retry_allowed(error,ledger,c.Deadline(0,5),lambda:0))
        ledger.begin_attempt()
        self.assertFalse(c.retry_allowed(c.TransientTimeout(),ledger,c.Deadline(0,5),lambda:0))

    def test_retry_expiry(self):
        self.assertFalse(c.retry_allowed(c.TransientTimeout(), c.ByteBudget(attempts=1),
                                        c.Deadline(0,5), lambda:4.5))

    def test_all_mixed_answers_rejected(self):
        for address in ("127.0.0.1","10.1.2.3","169.254.1.1","224.0.0.1","192.0.2.1",
                        "192.52.193.1","::1","::ffff:8.8.8.8","fe80::1%1","2620:4f:8000::1"):
            with self.subTest(address=address), self.assertRaises(c.PolicyError):
                r.validate_answers(("8.8.8.8", address))

    def test_answer_cardinality_duplicates(self):
        for value in ((), ["8.8.8.8"], ("8.8.8.8",)*2, ("8.8.8.8",)*9):
            with self.subTest(value=value), self.assertRaises(c.PolicyError):
                r.validate_answers(value)

    def test_single_resolution_no_rebinding(self):
        broker = Mock()
        broker.lookup_fixed.return_value = (("8.8.8.8",),100)
        resolver = r.RestrictedResolver()
        pin = resolver.lookup(broker,c.Deadline(0,5),lambda:0)
        self.assertEqual(pin.expires,5)
        broker.lookup_fixed.assert_called_once_with("data-api.binance.vision",443,2.0)
        with self.assertRaises(c.PolicyError):
            resolver.lookup(broker,c.Deadline(0,5),lambda:0)

    def test_resolution_timeout(self):
        broker = Mock()
        broker.lookup_fixed.side_effect = TimeoutError()
        with self.assertRaises(c.TransientTimeout):
            r.RestrictedResolver().lookup(broker,c.Deadline(0,5),lambda:0)

    def test_pin_expiry_and_policy(self):
        for pin in (r.ResolutionPin(("8.8.8.8",),0),r.ResolutionPin(("8.8.8.8",),5,"changed")):
            with self.assertRaises(c.PolicyError):
                pin.validate(lambda:0)

    def test_numeric_connect_no_resolve(self):
        channel = Mock()
        channel.getpeername.return_value = ("8.8.8.8",443)
        with patch.object(r.socket,"socket",return_value=channel) as constructor, \
             patch.object(r.socket,"getaddrinfo",side_effect=AssertionError("DNS prohibited")):
            result = r._connect_numeric(r.ResolutionPin(("8.8.8.8",),5), c.Deadline(0,5),lambda:0)
        self.assertIs(result, channel)
        constructor.assert_called_once_with(r.socket.AF_INET,r.socket.SOCK_STREAM,r.socket.IPPROTO_TCP)
        channel.connect.assert_called_once_with(("8.8.8.8",443))
        channel.close.assert_not_called()

    def test_connect_peer_mismatch_closes(self):
        channel = Mock()
        channel.getpeername.return_value = ("1.1.1.1",443)
        with patch.object(r.socket,"socket",return_value=channel), self.assertRaises(c.PolicyError):
            r._connect_numeric(r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        channel.close.assert_called_once()

    def test_connect_timeout_closes(self):
        channel = Mock()
        channel.connect.side_effect = TimeoutError()
        with patch.object(r.socket,"socket",return_value=channel), self.assertRaises(c.TransientTimeout):
            r._connect_numeric(r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        channel.close.assert_called_once()

    def test_context_configuration_without_tls(self):
        context = Mock(options=0)
        with patch.dict(t.os.environ,{},clear=True), patch.object(t.ssl,"SSLContext",return_value=context) as factory:
            self.assertIs(t._build_context(),context)
        factory.assert_called_once_with(ssl.PROTOCOL_TLS_CLIENT)
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertIs(context.check_hostname,True)
        self.assertEqual(context.minimum_version,ssl.TLSVersion.TLSv1_2)
        context.load_default_certs.assert_called_once_with(ssl.Purpose.SERVER_AUTH)
        context.set_alpn_protocols.assert_called_once_with(["http/1.1"])

    def test_trust_override_denied_before_context(self):
        for name in ("SSL_CERT_FILE","SSL_CERT_DIR","SSLKEYLOGFILE"):
            with patch.dict(t.os.environ,{name:"invented"}), patch.object(t.ssl,"SSLContext") as factory:
                with self.assertRaises(c.PolicyError):
                    t._build_context()
                factory.assert_not_called()

    def tls_double(self):
        raw = Mock()
        raw.getpeername.return_value = ("8.8.8.8",443)
        secured = Mock()
        secured.getpeername.return_value = ("8.8.8.8",443)
        secured.version.return_value = "TLSv1.3"
        secured.selected_alpn_protocol.return_value = "http/1.1"
        secured.getpeercert.return_value = b"invented certificate"
        context = Mock(verify_mode=ssl.CERT_REQUIRED,check_hostname=True,
                       minimum_version=ssl.TLSVersion.TLSv1_2)
        context.wrap_socket.return_value = secured
        return raw,secured,context

    def test_handshake_sni_and_peer(self):
        raw,secured,context = self.tls_double()
        with patch.object(t,"_build_context",return_value=context):
            result, metadata = t._wrap_verified(raw,"8.8.8.8",r.ResolutionPin(("8.8.8.8",),5),
                                                c.Deadline(0,5),lambda:0)
        self.assertIs(result,secured)
        self.assertEqual(len(metadata["certificate_sha256"]),64)
        context.wrap_socket.assert_called_once_with(raw,server_hostname="data-api.binance.vision",
                                                   do_handshake_on_connect=False)
        secured.do_handshake.assert_called_once()

    def test_invalid_certificate_closes(self):
        raw,secured,context = self.tls_double()
        secured.do_handshake.side_effect = ssl.SSLCertVerificationError("invented invalid certificate")
        with patch.object(t,"_build_context",return_value=context), self.assertRaises(ssl.SSLCertVerificationError):
            t._wrap_verified(raw,"8.8.8.8",r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        secured.close.assert_called_once()

    def test_negotiated_downgrade_closes(self):
        raw,secured,context = self.tls_double()
        secured.version.return_value = "TLSv1.1"
        with patch.object(t,"_build_context",return_value=context), self.assertRaises(c.PolicyError):
            t._wrap_verified(raw,"8.8.8.8",r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        secured.close.assert_called_once()

    def test_tls_rebinding_closes(self):
        raw,secured,context = self.tls_double()
        secured.getpeername.return_value = ("1.1.1.1",443)
        with patch.object(t,"_build_context",return_value=context), self.assertRaises(c.PolicyError):
            t._wrap_verified(raw,"8.8.8.8",r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        secured.close.assert_called_once()

    def test_combined_numeric_and_tls_without_native_io(self):
        raw,secured,context = self.tls_double()
        with patch.object(r.socket,"socket",return_value=raw), \
             patch.object(t,"_build_context",return_value=context), \
             patch.object(r.socket,"getaddrinfo",side_effect=AssertionError("DNS")):
            result,metadata = t._connect_pinned(r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:0)
        self.assertIs(result,secured)
        raw.connect.assert_called_once_with(("8.8.8.8",443))
        self.assertEqual(metadata["sni"],"data-api.binance.vision")

    def test_combined_connect_stage_budget(self):
        raw,secured,context = self.tls_double()
        now = [0.0]
        raw.connect.side_effect = lambda target: now.__setitem__(0,1.5)
        with patch.object(r.socket,"socket",return_value=raw), patch.object(t,"_build_context",return_value=context):
            t._connect_pinned(r.ResolutionPin(("8.8.8.8",),5),c.Deadline(0,5),lambda:now[0])
        secured.settimeout.assert_called_once_with(.5)

    def test_sanitized_failure_metadata(self):
        class HostileError(Exception):
            def __str__(self):
                raise AssertionError("exception must not be printed")
        record = c.failure_record(HostileError("invented rejected payload"))
        self.assertEqual(record["code"],"INTERNAL_FAILURE")
        self.assertFalse(record["raw_retained"])
