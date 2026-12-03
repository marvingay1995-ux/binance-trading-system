import unittest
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
        with patch.object(t.os,"environ",{}), patch.object(t.ssl,"SSLContext",return_value=context) as factory:
            self.assertIs(t._build_context(),context)
        factory.assert_called_once_with(ssl.PROTOCOL_TLS_CLIENT)
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertIs(context.check_hostname,True)
        self.assertEqual(context.minimum_version,ssl.TLSVersion.TLSv1_2)
        context.load_default_certs.assert_called_once_with(ssl.Purpose.SERVER_AUTH)
        context.set_alpn_protocols.assert_called_once_with(["http/1.1"])

    def test_trust_override_denied_before_context(self):
        for name in ("SSL_CERT_FILE","SSL_CERT_DIR","SSLKEYLOGFILE"):
            with patch.object(t.os,"environ",{name:"invented"}), patch.object(t.ssl,"SSLContext") as factory:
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


class BTC088CanonicalQuery(unittest.TestCase):
    def spec(self, interval="1h"):
        return c.build(interval,1440006000)

    def query_value(self, index, value, key=None):
        spec = self.spec()
        query = list(spec[4])
        query[index] = (query[index][0] if key is None else key,value)
        return spec[:4]+(tuple(query),)

    def rejected(self, spec):
        codes = {"REQUEST_SHAPE","REQUEST_TYPES","REQUEST_QUERY_SHAPE",
                 "REQUEST_QUERY_TYPES","REQUEST_SCOPE","REQUEST_QUERY","REQUEST_TIME"}
        for function in (c.fixed_spec,c.serialize):
            with self.assertRaises(c.PolicyError) as caught:
                function(spec)
            self.assertEqual(len(caught.exception.args),1)
            self.assertIn(caught.exception.args[0],codes)
            self.assertIsNone(caught.exception.__cause__)
            self.assertIsNone(caught.exception.__context__)

    def hostile(self, calls):
        class Hostile:
            def denied(self,*args,**kwargs):
                calls.append("HOOK")
                raise AssertionError("input hook executed")
            __str__ = __repr__ = __eq__ = __ne__ = __int__ = __index__ = __bool__ = denied
            __len__ = __iter__ = __getitem__ = denied
        return Hostile()

    def test_reported_symbol_subclass_rejected_without_conversion(self):
        calls = []
        class Symbol(str):
            def __str__(self):
                calls.append("STR")
                return "ETHUSDT"
        self.rejected(self.query_value(0,Symbol("BTCUSDT")))
        self.assertEqual(calls,[])

    def test_equality_spoofing_query_keys_never_compared(self):
        calls = []
        class Key:
            def __eq__(self,other):
                calls.append("EQ")
                return True
            def __str__(self):
                calls.append("STR")
                return "unexpected"
        original = self.spec()
        for index in range(4):
            with self.subTest(index=index):
                self.rejected(self.query_value(index,original[4][index][1],Key()))
        self.assertEqual(calls,[])

    def test_query_key_string_subclasses_rejected(self):
        calls = []
        class Key(str):
            def __eq__(self,other):
                calls.append("EQ")
                return True
            def __str__(self):
                calls.append("STR")
                return "unexpected"
        spec = self.spec()
        for index,(key,value) in enumerate(spec[4]):
            self.rejected(self.query_value(index,value,Key(key)))
        self.assertEqual(calls,[])

    def test_crafted_interval_values_rejected_without_hooks(self):
        calls = []
        class Interval(str):
            def __eq__(self,other):
                calls.append("EQ")
                return True
            def __str__(self):
                calls.append("STR")
                return "1m"
        self.rejected(self.query_value(1,Interval("1h")))
        self.rejected(self.query_value(1,self.hostile(calls)))
        self.assertEqual(calls,[])

    def test_outer_string_subclasses_rejected_before_comparison(self):
        calls = []
        class Text(str):
            def __eq__(self,other):
                calls.append("EQ")
                raise AssertionError("equality executed")
            def __str__(self):
                calls.append("STR")
                raise AssertionError("conversion executed")
        spec = self.spec()
        for index in (0,1,3):
            changed = list(spec)
            changed[index] = Text(changed[index])
            self.rejected(tuple(changed))
        self.assertEqual(calls,[])

    def test_integer_subclasses_rejected_without_conversion(self):
        calls = []
        class Number(int):
            def denied(self,*args):
                calls.append("HOOK")
                raise AssertionError("numeric hook executed")
            __int__ = __index__ = __str__ = __eq__ = __ne__ = denied
        spec = self.spec()
        self.rejected(spec[:2]+(Number(443),)+spec[3:])
        self.rejected(self.query_value(2,Number(3)))
        self.rejected(self.query_value(3,Number(1439999999)))
        self.assertEqual(calls,[])

    def test_boolean_substitutions_rejected_in_numeric_fields(self):
        spec = self.spec()
        for value in (True,False):
            self.rejected(spec[:2]+(value,)+spec[3:])
            self.rejected(self.query_value(2,value))
            self.rejected(self.query_value(3,value))

    def test_hostile_objects_rejected_in_every_leaf(self):
        calls = []
        spec = self.spec()
        for index in range(4):
            changed = list(spec)
            changed[index] = self.hostile(calls)
            self.rejected(tuple(changed))
            self.rejected(self.query_value(index,self.hostile(calls)))
            self.rejected(self.query_value(index,spec[4][index][1],self.hostile(calls)))
        self.assertEqual(calls,[])

    def test_custom_metaclass_equality_never_invoked(self):
        calls = []
        class Meta(type):
            def __eq__(self,other):
                calls.append("TYPE_EQ")
                raise AssertionError("metaclass equality executed")
            __ne__ = __eq__
        class Value(metaclass=Meta):
            def __eq__(self,other):
                calls.append("VALUE_EQ")
                return True
        spec = self.spec()
        self.rejected((Value(),)+spec[1:])
        self.rejected(self.query_value(0,Value()))
        self.assertEqual(calls,[])

    def test_tuple_subclasses_rejected_without_container_hooks(self):
        calls = []
        class Container(tuple):
            def denied(self,*args):
                calls.append("CONTAINER")
                raise AssertionError("container hook executed")
            __len__ = __getitem__ = __iter__ = __eq__ = denied
        spec = self.spec()
        self.rejected(Container(spec))
        self.rejected(spec[:4]+(Container(spec[4]),))
        for index in range(4):
            query = list(spec[4])
            query[index] = Container(query[index])
            self.rejected(spec[:4]+(tuple(query),))
        self.assertEqual(calls,[])

    def test_hostile_container_like_objects_not_inspected(self):
        calls = []
        spec = self.spec()
        self.rejected(self.hostile(calls))
        self.rejected(spec[:4]+(self.hostile(calls),))
        self.rejected(spec[:4]+((self.hostile(calls),)+spec[4][1:],))
        self.assertEqual(calls,[])

    def test_malformed_outer_and_query_tuple_structures(self):
        spec = self.spec()
        for value in (None,(),spec[:4],spec+("extra",),list(spec)):
            self.rejected(value)
        for query in (None,(),spec[4][:3],spec[4]+(("extra",1),),list(spec[4])):
            self.rejected(spec[:4]+(query,))
        for pair in (None,(),("symbol",),("symbol","BTCUSDT","extra"),["symbol","BTCUSDT"]):
            self.rejected(spec[:4]+((pair,)+spec[4][1:],))

    def test_invalid_order_duplicate_and_unknown_keys_rejected(self):
        spec = self.spec()
        swapped = (spec[4][1],spec[4][0])+spec[4][2:]
        self.rejected(spec[:4]+(swapped,))
        for index in range(4):
            key = "interval" if index==0 else "symbol"
            self.rejected(self.query_value(index,spec[4][index][1],key))
            self.rejected(self.query_value(index,spec[4][index][1],"unknown"))

    def test_wrong_builtin_values_and_types_rejected(self):
        for index,value in ((0,"ETHUSDT"),(0,b"BTCUSDT"),(1,"1m"),(1,b"1h"),
                            (2,4),(2,"3"),(2,3.0),(3,"1439999999"),(3,1439999999.0)):
            self.rejected(self.query_value(index,value))
        spec = self.spec()
        for index,value in ((0,"POST"),(1,"binance.com"),(2,80),(2,443.0),(3,"/api/v3/order")):
            changed = list(spec)
            changed[index] = value
            self.rejected(tuple(changed))

    def test_closed_candle_end_time_bounds_and_alignment(self):
        for interval,period in (("1h",3600000),("4h",14400000)):
            spec = self.spec(interval)
            for value in (-1,3*period-2,3*period,253402300800000,10**10000):
                query = spec[4][:3]+(("endTime",value),)
                self.rejected(spec[:4]+(query,))
            for value in (3*period-1,(253402300799999+1)//period*period-1):
                query = spec[4][:3]+(("endTime",value),)
                self.assertEqual(c.fixed_spec(spec[:4]+(query,))[4][3][1],value)

    def test_sanitized_errors_do_not_encode_or_echo_rejected_input(self):
        secret_marker = "INVENTED_REJECTED_INPUT\r\nHost: other"
        with patch.object(c,"urlencode",side_effect=AssertionError("encoder reached")) as encoder:
            self.rejected(self.query_value(0,secret_marker))
            self.rejected(self.query_value(0,"BTCUSDT",secret_marker))
            encoder.assert_not_called()

    def test_canonical_output_exact_for_both_intervals(self):
        for interval in ("1h","4h"):
            expected = ("GET /api/v3/klines?symbol=BTCUSDT&interval="+interval+
                "&limit=3&endTime=1439999999 HTTP/1.1\r\nHost: data-api.binance.vision\r\n"
                "Accept: application/json\r\nAccept-Encoding: identity\r\nConnection: close\r\n\r\n").encode("ascii")
            self.assertEqual(c.serialize(self.spec(interval)),expected)

    def test_validated_canonical_containers_are_fresh_and_exact_builtins(self):
        spec = self.spec()
        canonical = c.fixed_spec(spec)
        self.assertEqual(canonical,spec)
        self.assertIsNot(canonical,spec)
        self.assertIsNot(canonical[4],spec[4])
        self.assertEqual(tuple(type(v) for v in canonical[:4]),(str,str,int,str))
        self.assertTrue(all(type(pair) is tuple and type(pair[0]) is str for pair in canonical[4]))
        self.assertEqual(tuple(type(pair[1]) for pair in canonical[4]),(str,str,int,int))

    def test_encoder_receives_canonical_values_not_input_query(self):
        spec = self.spec()
        with patch.object(c,"urlencode",wraps=c.urlencode) as encoder:
            c.serialize(spec)
        sent = encoder.call_args.args[0]
        self.assertIsNot(sent,spec[4])
        self.assertEqual(sent,(("symbol","BTCUSDT"),("interval","1h"),("limit",3),("endTime",1439999999)))

    def test_existing_builder_input_type_constraints_preserved(self):
        class Text(str):
            pass
        class Number(int):
            pass
        for args in ((Text("1h"),1440006000,0),("1h",Number(1440006000),0),
                     ("1h",1440006000,Number(0)),("1h",True,0),("1h",1440006000,False)):
            with self.assertRaises(ValueError):
                c.build(*args)
