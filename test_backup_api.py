"""Exercise the authenticated loopback boundary with synthetic profiles."""
from contextlib import closing
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import unittest

import learner_backup as b
from study import Handler, connect


class BackupAPI(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        server = self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        server.host = "127.0.0.1:" + str(server.server_port)
        server.token = "test-session"
        server.profile = "alpha"
        server.db = connect("alpha", self.folder)
        self.addCleanup(server.db.close)
        self.raw = b.encode(b.snapshot(b.profile("alpha", self.folder)))
        self.dest = b.profile("beta", self.folder)

    def post(self, route, body=b"", expected=200, **headers):
        h = {"Origin": "http://" + self.server.host, "X-Session": self.server.token}
        h.update(headers)
        # The handler must use SQLite on its creating thread.
        with closing(HTTPConnection(self.server.host, timeout=4)) as client:
            client.request("POST", "/backup/"+route, body=body, headers=h)
            self.server.handle_request()
            reply = client.getresponse()
            data = reply.read()
            self.assertEqual(reply.status, expected)
            if reply.status == 200:
                self.assertEqual(reply.getheader("Cache-Control"), "no-store")
                return json.loads(data)

    def preview(self):
        response = self.post("preview", self.raw, **{"X-New-Profile":"beta"})
        self.assertEqual(set(response), {"version","counts","ticket"})
        self.assertFalse(self.dest.exists())
        return {"X-Preview":response["ticket"], "X-New-Profile":"beta", "X-Consent":"restore"}

    def test_session_and_download_consent(self):
        for field in ("Host","Origin","X-Session"):
            self.post("export", expected=403, **{"X-Consent":"export",field:"wrong"})
        self.post("export", expected=403)
        response = self.post("export", **{"X-Consent":"export"})
        self.assertEqual(response, json.loads(self.raw))

    def test_consent_expiry_and_replay(self):
        headers = self.preview()
        headers.pop("X-Consent")
        self.post("restore", self.raw, 403, **headers)
        headers = self.preview()
        with patch("backup_api.time.monotonic", return_value=1e12):
            self.post("restore", self.raw, 409, **headers)
        self.assertFalse(self.dest.exists())
        headers = self.preview()
        self.post("restore", self.raw, 200, **headers)
        self.post("restore", self.raw, 409, **headers)
        self.assertEqual(self.server.profile,"alpha")
        self.assertEqual(b.snapshot(self.dest), json.loads(self.raw)["payload"]["records"])

    def test_changed_archive_or_alias(self):
        headers = self.preview()
        self.post("restore", self.raw + b" ", 409, **headers)
        self.post("restore", self.raw, 409, **headers)
        headers = self.preview()
        headers["X-New-Profile"]="other"
        self.post("restore", self.raw, 409, **headers)
        self.assertFalse(self.dest.exists())
        self.assertFalse(b.profile("other", self.folder).exists())

    def test_reject_invalid_preview(self):
        for alias, raw, status in [("alpha",self.raw,409),("../x",self.raw,400),
                                   ("beta",b"",400),("beta",b"bad data",400)]:
            self.post("preview", raw, status, **{"X-New-Profile":alias})
        with patch.object(b,"LIMIT",8):
            self.post("preview", self.raw, 413, **{"X-New-Profile":"beta"})
        self.assertFalse(self.dest.exists())
