import unittest
import importlib
import socket
import ssl
import subprocess
import multiprocessing
from unittest.mock import patch
from btc_engine import r1_transport_contract as c
from btc_engine import r1_integrated_offline_boundary as gate
from btc_engine.r1_disabled_market_adapter import OfflineShutdown
from btc_engine import r1_transport_resolver as r, r1_transport_tls as t
from btc_engine import r1_transport_http as h, r1_transport_supervisor as s
from btc_engine import r1_transport_quarantine as q, r1_restricted_transport as x

class BTC088Denial(unittest.TestCase):
    def test_all_execution_denied(self):
        for fn in (r.resolve, t.connect, h.transmit, s.launch, s.require_isolation, q.persist, x.execute):
            with self.subTest(fn=fn), self.assertRaises(PermissionError):
                fn(owner_approved=True)

    def test_denial_never_reads_hostile_authority(self):
        class Hostile:
            def __bool__(self):
                raise AssertionError("authority inspected")
            def __getattribute__(self, name):
                raise AssertionError("authority inspected")
        for fn in (r.resolve,t.connect,h.transmit,s.launch,s.require_isolation,q.persist,x.execute):
            with self.subTest(fn=fn), self.assertRaises(PermissionError):
                fn(Hostile(),owner_approved=Hostile(),factory=Hostile())

    def test_imports_have_no_execution_side_effects(self):
        def denied(*args, **kwargs):
            raise AssertionError("prohibited import side effect")
        with patch.object(socket,"socket",side_effect=denied), \
             patch.object(socket,"getaddrinfo",side_effect=denied), \
             patch.object(socket,"create_connection",side_effect=denied), \
             patch.object(ssl,"SSLContext",side_effect=denied), \
             patch.object(ssl,"create_default_context",side_effect=denied), \
             patch.object(subprocess,"Popen",side_effect=denied), \
             patch.object(multiprocessing,"Process",side_effect=denied), \
             patch("os.open",side_effect=denied), patch("builtins.open",side_effect=denied):
            # Reload dependants in dependency order so exact-type contracts stay valid.
            for module in (c,r,t,h,s,q,x):
                importlib.reload(module)

    def test_integrated_review_has_no_transport_or_process_execution(self):
        with patch.object(socket,"socket",side_effect=AssertionError("socket")), \
             patch.object(socket,"getaddrinfo",side_effect=AssertionError("DNS")), \
             patch.object(ssl,"SSLContext",side_effect=AssertionError("TLS")), \
             patch.object(subprocess,"Popen",side_effect=AssertionError("process")), \
             patch.object(multiprocessing,"Process",side_effect=AssertionError("process")):
            result = x.review_fixture("1h",shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
        self.assertFalse(result["external_execution"])
        self.assertEqual(result["operational_controls_verified"],0)

    def test_integrated_shutdown_before_any_broker(self):
        shutdown = OfflineShutdown()
        shutdown.request_stop()
        with patch.object(x,"_InventedBroker") as broker, self.assertRaises(PermissionError):
            x.review_fixture("1h",shutdown=shutdown,session="a"*32,commit="b"*40)
        broker.assert_not_called()

    def test_no_factory_or_destination_override(self):
        for override in ("factory","url","host","context","owner_approved"):
            with self.subTest(override=override), self.assertRaises(TypeError):
                x.review_fixture("1h",shutdown=OfflineShutdown(),session="a"*32,commit="b"*40,
                                 **{override:True})

    def test_changed_gate_rejected_before_any_broker(self):
        original = gate.security_decision()
        # Existing gate checks authorization booleans and its program/decision.
        for field, value in original.items():
            if type(value) is not bool and field not in ("program", "decision"):
                continue
            changed = dict(original)
            changed[field] = not value if type(value) is bool else "tampered"
            with self.subTest(field=field), patch.object(gate,"security_decision",return_value=changed), \
                 patch.object(x,"_InventedBroker") as broker, self.assertRaises(PermissionError):
                x.review_fixture("1h",shutdown=OfflineShutdown(),session="a"*32,commit="b"*40)
            broker.assert_not_called()
