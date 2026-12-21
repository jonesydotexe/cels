"""Loopback-only browser client for the existing CELS learner."""
import argparse
from contextlib import closing
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import secrets
import sqlite3
import webbrowser

from learn import ROOT, TABLES, RULES, TASKS, PATHS, connect, latest, plan, save, assess


from proposals.cels011 import retention


def state(db, day):
    from proposals.cels005.foundation import cards, GRAPH, GENERAL
    from proposals.cels005.graph import canvas
    from proposals.cels011.progress import progress, UNITS
    from proposals.cels013.progress import snapshot as rose_snapshot, ROOTS
    history = latest(db, "attempts")
    general = progress(db, day)
    rose = rose_snapshot(db, day)
    reviews = []
    for source, records, label in (
        ("Curriculum", history, lambda key: key),
        ("Foundation", cards(db), lambda key: TABLES["skills"][key]["name"]),
        ("Retention", {k: v[-1] for k, v in retention.snapshot(db).items()}, lambda k: UNITS[k]["title"]),
        ("General", general["latest"], lambda key: UNITS[key]["title"]),
        ("ROSE", rose["latest"], lambda key: ROOTS[key]["word"]),
    ):
        for key, item in records.items():
            reviews.append(dict(source=source, key=key, label=label(key), due=item["due"]))
    reviews.sort(key=lambda r: (r["due"], r["source"], r["key"]))
    marks = latest(db, "judgements")
    rows = [dict(row) for row in db.execute(
        "SELECT * FROM attempts WHERE outcome != 'independent' ORDER BY rowid DESC")]
    return dict(day=day.isoformat(), limit=RULES["daily_subject_limit"], queue=plan(db, day),
                canvas=canvas(GRAPH), checkSkills=[dict(id=u["id"], skill=u["skill"]) for u in GENERAL],
                general_progress=general, rose_progress=rose, reviews=reviews,
                history={k: dict(r) for k, r in history.items()}, errors=rows,
                marks={k: dict(r) for k, r in marks.items()}, tasks=TASKS, paths=PATHS,
                subjects=TABLES["subjects"], skills=TABLES["skills"], mastery=TABLES["mastery"],
                projects=TABLES["projects"])


def action(db, data, day):
    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    if data.get("op") in ("retention-save", "retention-remove"):
        return retention.change(db, data, day)
    if data.get("op") in ("rose-save", "rose-remove"):
        from proposals.cels013.progress import change
        return change(db, day, data)
    if data.get("op") in ("general-save", "general-remove"):
        from proposals.cels011.progress import change
        return change(db, day, data)
    if data.get("op") == "foundation":
        from proposals.cels005.foundation import snapshot
        return dict(snapshot(db, day), retention=retention.snapshot(db))
    if data.get("op") in ("foundation-save", "foundation-remove"):
        from proposals.cels005.foundation import change
        return change(db, day, data)
    if data.get("op") == "state":
        return state(db, day)
    if data.get("day") != day.isoformat():
        raise ValueError("Date changed. Reload to refresh the plan.")
    if data["op"] == "start":
        key = data["key"]
        if not isinstance(key, str) or key not in TASKS:
            raise ValueError("Unknown exercise")
        batches = plan(db, day, key)
        if not batches:
            raise ValueError("Subject already studied or daily limit reached.")
        return batches[0]
    if data["op"] == "save":
        answers = data["answers"]
        if not isinstance(answers, dict) or not all(
                isinstance(v, list) and len(v) == 3 and all(isinstance(x, str) for x in v)
                for v in answers.values()):
            raise ValueError("Invalid response")
        save(db, day, answers)
    elif data["op"] == "assess":
        fields = [data[k] for k in ("skill", "state", "evidence")]
        if not all(isinstance(x, str) for x in fields):
            raise ValueError("Invalid judgement")
        assess(db, day, *fields)
    else:
        raise ValueError("Unknown operation")
    return state(db, day)


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *args):
        pass

    def reply(self, body, mime="application/json", status=200):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") == self.server.host and self.path in (
                "/foundation", "/foundation.css", "/foundation.js", "/rose.js", "/reviews.js"):
            from proposals.cels005.foundation import assets
            text, mime = assets()[self.path]
            return self.reply(text.encode(), mime)
        pages = {"/backup": ("backup.html", "text/html"),
                 "/backup.js": ("backup.js", "text/javascript"),
                 "/backup.css": ("backup.css", "text/css"),
                 "/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                 "/style.css": ("style.css", "text/css")}
        if self.headers.get("Host") != self.server.host or self.path not in pages:
            return self.send_error(404)
        file, mime = pages[self.path]
        self.reply((ROOT / "ui" / file).read_bytes(), mime)

    def do_POST(self):
        from backup_api import ROUTES, handle
        if ((self.path != "/api" and self.path not in ROUTES)
                or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://" + self.server.host
                or self.headers.get("X-Session") != self.server.token):
            return self.send_error(403)
        if self.path in ROUTES:
            return handle(self)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1000000:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            result = action(self.server.db, data, date.today())
            if data["op"] == "foundation":
                result["profile"] = self.server.profile
            self.reply(json.dumps(result).encode())
        except (ValueError, KeyError, TypeError, sqlite3.Error) as exc:
            self.reply(json.dumps({"error": str(exc)}).encode(), status=400)


def serve(db, open_browser=True, profile="default"):
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.host = "127.0.0.1:" + str(server.server_port)
        server.token = secrets.token_hex(24)
        server.db = db
        server.profile = profile
        url = "http://" + server.host + "/#" + server.token
        print(url, flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="default")
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    with closing(connect(args.profile)) as db:
        serve(db, not args.no_browser, args.profile)
