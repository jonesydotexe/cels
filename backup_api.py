"""Session-scoped local backup routes. Only study.Handler dispatches these."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import time

import learner_backup as archive

ROUTES = ("/backup/info", "/backup/export", "/backup/preview", "/backup/restore")
TTL = 600


def handle(handler):
    server = handler.server
    headers = handler.headers
    route = handler.path

    def reply(message, status=200):
        handler.reply(json.dumps(message).encode(), status=status)

    def reject(reason, status=400):
        reply({"error": reason}, status)

    try:
        size = int(headers.get("Content-Length", "0"))
        if not 0 <= size <= archive.LIMIT or headers.get("Transfer-Encoding"):
            return reject("Choose an uncompressed CELS JSON file up to 32 MiB.", 413)
        if route == "/backup/info":
            return reply({"profile": server.profile})
        # Use the open profile's database, never a client-supplied source path.
        source = Path(server.db.execute("PRAGMA database_list").fetchone()[2])
        base = source.parent
        if source != archive.profile(server.profile, base):
            return reject("Reopen your study session before continuing.", 409)
        if route == "/backup/export":
            if size or headers.get("X-Consent") != "export":
                return reject("Confirm the plaintext download first.", 403)
            raw = archive.encode(archive.snapshot(source))
            archive.decode(raw)
            return handler.reply(raw)

        ticket = getattr(server, "backup_preview", None)
        server.backup_preview = None
        alias = headers.get("X-New-Profile", "")
        try:
            target = archive.profile(alias, base)
        except ValueError:
            return reject("Choose a new lowercase profile alias, up to 32 characters.")
        if os.path.lexists(target):
            return reject("That profile already exists. Choose a different alias.", 409)
        if not size:
            return reject("The selected file is empty.")
        raw = handler.rfile.read(size)
        if len(raw) != size:
            return reject("Incomplete upload. Select the file again.")
        digest = hashlib.sha256(raw).digest()
        if route == "/backup/restore":
            if headers.get("X-Consent") != "restore":
                return reject("Confirm creation of the new profile first.", 403)
            if (not ticket or ticket[:3] != (headers.get("X-Preview"), alias, digest)
                    or ticket[3] < time.monotonic()):
                return reject("The preview expired or changed. Preview again.", 409)
        records = archive.decode(raw)
        if route == "/backup/preview":
            token = secrets.token_hex(24)
            server.backup_preview = (token, alias, digest, time.monotonic() + TTL)
            return reply({"ticket": token, "version": archive.version(records),
                          "counts": {key: len(rows) for key, rows in records.items()}})
        archive._publish(records, alias, base)
        reply({"created": alias})
    except FileExistsError:
        reject("That profile already exists. Choose a different alias.", 409)
    except (ValueError, OverflowError, RecursionError):
        reject("Validation failed. Check the file, version, size and curriculum compatibility.")
    except (OSError, sqlite3.Error):
        reject("Storage unavailable. Check your local files and free space.", 500)
