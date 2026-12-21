from contextlib import closing
from datetime import date, timedelta
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from study import Handler, action, connect


class BrowserStudy(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = connect("demo", Path(folder.name))
        self.addCleanup(self.db.close)
        self.day = date(2026, 12, 18)
        self.state = action(self.db, {"op": "state"}, self.day)
        self.key = self.state["queue"][0][0]

    def call(self, op, **fields):
        return action(self.db, dict(op=op, day=self.day.isoformat(), **fields), self.day)

    def test_profile_review_queue(self):
        self.call("foundation-save", skill="k-addition", previous=None, consent=True,
                  status="Needs practice")
        self.call("general-save", unit="lit-01", previous=None, consent=True, outcome="failed")
        self.call("rose-save", canonical_id="RV-001", mode="Recognition",
                  previous=None, consent=True, outcome="failed")
        self.call("save", answers={self.key: ["example", "assisted", "first hint"]})
        before = self.db.total_changes
        result = self.call("state")
        self.assertEqual([r["source"] for r in result["reviews"]],
                         ["Curriculum", "Foundation", "General", "ROSE"])
        self.assertEqual(len(result["history"]), 1)
        self.assertFalse(result["marks"])
        self.assertEqual(before, self.db.total_changes)
        with TemporaryDirectory() as folder, closing(connect("other", Path(folder))) as other:
            self.assertEqual(action(other, {"op": "state"}, self.day)["reviews"], [])

    def test_save_and_assess(self):
        self.assertEqual(self.call("start", key=self.key), [self.key])
        record = {self.key: ["example", "assisted", "first hint"]}
        state = self.call("save", answers=record)
        self.assertEqual(state["errors"][0]["correction"], "first hint")
        self.assertEqual(state["history"][self.key]["due"], "2026-12-19")
        skill = state["paths"][self.key][3]
        state = self.call("assess", skill=skill, state="M1", evidence="demo A")
        self.assertEqual(state["marks"][skill]["state"], "M1")
        with self.assertRaises(ValueError):
            self.call("save", answers=record)

    def test_invalid_submission(self):
        with self.assertRaises(ValueError):
            self.call("save", answers={self.key: [4, "failed", ""]})
        with self.assertRaises(ValueError):
            action(self.db, dict(op="start", day=self.day.isoformat(), key=self.key),
                   self.day + timedelta(days=1))
        self.assertFalse(self.call("state")["history"])

    def test_local_boundaries(self):
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            server.host = "127.0.0.1:" + str(server.server_port)
            server.token = "testing"
            for method, path, headers, expected in [
                    ("GET", "/", {}, 200),
                    ("GET", "/learn.py", {}, 404),
                    ("GET", "/", {"Host": "example.org"}, 404),
                    ("POST", "/api", {"Origin": "http://" + server.host}, 403),
                    ("POST", "/api", {"X-Session": "testing", "Origin": "https://example.org"}, 403)]:
                worker = Thread(target=server.handle_request, daemon=True)
                worker.start()
                with closing(HTTPConnection(server.host, timeout=3)) as client:
                    client.request(method, path, headers=headers)
                    reply = client.getresponse()
                    reply.read()
                    self.assertEqual(reply.status, expected)
                worker.join(3)
