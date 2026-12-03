import unittest
from btc_engine import r1_transport_resolver as r, r1_transport_tls as t
from btc_engine import r1_transport_http as h, r1_transport_supervisor as s
from btc_engine import r1_transport_quarantine as q, r1_restricted_transport as x

class BTC088Denial(unittest.TestCase):
    def test_all_execution_denied(self):
        for fn in (r.resolve, t.connect, h.transmit, s.launch, s.require_isolation, q.persist, x.execute):
            with self.subTest(fn=fn), self.assertRaises(PermissionError):
                fn(owner_approved=True)
