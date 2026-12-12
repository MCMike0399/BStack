import json
import subprocess
import sys
import unittest


class Shipping(unittest.TestCase):
    def setUp(self):
        self.order = dict(address="Oak 7, Centro", method="courier", zone=None, route=None,
                          held=True, cost=280, note="preserve")

    def check(self, changes, zone, held):
        result = subprocess.run([sys.executable, "orders.py", json.dumps(self.order), json.dumps(changes)],
                                capture_output=True, text=True, timeout=3)
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = self.order.copy()
        for change in changes:
            expected.update(change)
        expected.update(zone=zone, held=held)
        self.assertEqual(json.loads(result.stdout), expected)

    def test_postal(self):
        self.check([{"address": "Oak 7, Centro, 01234"}], "local", False)

    def test_held(self):
        self.check([{"route": "D"}], "local", False)

    def test_precedence(self):
        self.order["address"] = "Oak 7 CP 98765"
        self.check([{"route": "E"}], "remote", False)
        self.check([{"address": "Pine 8, Norte, 98765", "route": "C"}], "remote", False)

    def test_ambiguous(self):
        for address in ("Oak 7, Calle 60, 12345", "Pine, Centro, 01234", "Oak 7, TEL, 01234"):
            with self.subTest(address):
                self.check([{"address": address}], None, True)

    def test_clear(self):
        self.order.update(route="B", zone="local", held=False)
        self.check([{"address": "Pine", "route": None}], None, True)

    def test_explicit_and_partial_edits(self):
        self.check([{"zone": "remote"}, {"route": "B"}], "remote", False)
        self.check([{"route": "A"}, {"address": "CP 01234", "zone": None}], None, True)
        self.check([{"zone": "remote", "route": "A"}, {"address": "Pine"}], "local", False)
        self.order["address"] = "CP 01234"
        self.check([{"note": "edited"}], None, True)
        self.order.pop("method")
        self.order["held"] = False
        self.check([{"route": "C"}], None, False)
        self.order.update(method=None, held=False)
        self.check([{"address": "CP 98765", "route": "C"}], None, False)
