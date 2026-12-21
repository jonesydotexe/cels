"""CELS offline portability. Plaintext exports contain private learner evidence."""
import argparse
from bisect import bisect_right
from contextlib import closing
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import tempfile

from assessment.review import schedule
from learn import ROOT, RULES, PATHS, TABLES, TASKS, OUTCOMES, connect
from proposals.cels005.foundation import SKILLS
from proposals.cels011 import progress
from proposals.cels013 import progress as rose
from proposals.cels011 import retention

LIMIT = 32 * 1024 * 1024
FIELDS = {
    "attempts": "day subject skill activity prompt criterion response outcome correction stage due",
    "judgements": "day skill state evidence",
    "foundation_cards": "skill stage due",
}
FORMAT = "cels.learner"


def require(condition):
    if not condition:
        raise ValueError("Invalid or incompatible learner archive")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def day(text):
    parsed = date.fromisoformat(text)
    require(parsed.isoformat() == text)
    return parsed


def schema(records):
    fields = FIELDS.copy()
    if "general_history" in records:
        fields["general_history"] = progress.COLUMNS
    if "rose_history" in records:
        fields["rose_history"] = rose.COLUMNS
    if "retention_history" in records:
        fields["retention_history"] = retention.COLUMNS
    return fields


def version(records):
    if "retention_history" in records:
        return 4
    if "rose_history" in records:
        return 3
    return 2 if "general_history" in records else 1


def validate(data):
    require(type(data) is dict and set(data) == set(schema(data)))
    days = RULES["days"]
    for table, columns in schema(data).items():
        require(type(data[table]) is list)
        names = set(columns.split())
        for row in data[table]:
            require(type(row) is dict and set(row) == names)
            for key, value in row.items():
                if key == "stage":
                    require(type(value) is int and 0 <= value < len(days))
                else:
                    require(type(value) is str and "\x00" not in value)
                    require(key == "correction" or value.strip())

    retention.validate_history(data.get("retention_history", []))
    rose.validate_history(data.get("rose_history", []))
    progress.validate_history(data.get("general_history", []))
    previous, independent, practiced = {}, {}, {}
    for row in data["attempts"]:
        key, outcome = row["activity"], row["outcome"]
        require(key in TASKS and outcome in OUTCOMES)
        skill = row["skill"]
        require((row["subject"], skill) == tuple(PATHS[key][2:4]))
        require(all(row[field] == TASKS[key][field] for field in ("prompt", "criterion")))
        require(outcome == "independent" or row["correction"].strip())
        when = day(row["day"])
        if key in previous:
            last, stage = previous[key]
            require(when > last)
            stage, due = schedule(when, stage, outcome, days)
        else:
            stage, due = 0, when + timedelta(days=days[0])
        require((row["stage"], day(row["due"])) == (stage, due))
        previous[key] = when, stage
        practiced.setdefault(skill, []).append(when)
        if outcome == "independent":
            independent.setdefault(skill, []).append(when)
    for dates in (*independent.values(), *practiced.values()):
        dates.sort()

    prior = {}
    for row in data["judgements"]:
        skill, state, when = row["skill"], row["state"], day(row["day"])
        require(skill in practiced and state in TABLES["mastery"])
        attempts = practiced[skill]
        count = bisect_right(attempts, when)
        require(count > 0)
        if state >= "M3":
            dates = independent.get(skill, [])
            index = bisect_right(dates, when)
            # The store records dates, not intra-day event times.
            require(index > 0 and dates[index - 1] == attempts[count - 1])
            if state == "M5":
                require(skill in prior and prior[skill][0] in ("M4", "M5")
                        and dates[index - 1] > prior[skill][1])
        prior[skill] = state, when

    seen = set()
    for row in data["foundation_cards"]:
        require(row["skill"] in SKILLS and row["skill"] not in seen)
        seen.add(row["skill"])
        day(row["due"])


def encode(records):
    payload = dict(format=FORMAT, version=version(records), records=records)
    return canonical(dict(payload=payload, sha256=hashlib.sha256(canonical(payload)).hexdigest()))


def decode(raw):
    require(len(raw) <= LIMIT)
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        require(type(doc) is dict and set(doc) == {"payload", "sha256"})
        payload = doc["payload"]
        require(type(payload) is dict and set(payload) == {"format", "version", "records"})
        require(payload["format"] == FORMAT and type(payload["version"]) is int
                and type(payload["records"]) is dict
                and payload["version"] == version(payload["records"]))
        require(doc["sha256"] == hashlib.sha256(canonical(payload)).hexdigest())
        validate(payload["records"])
        return payload["records"]
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ValueError("Invalid or incompatible learner archive") from exc


def load(path):
    require(path.is_file())
    with path.open("rb") as stream:
        return decode(stream.read(LIMIT + 1))


def profile(alias, folder):
    require(re.fullmatch("[a-z][a-z0-9_-]{0,31}", alias))
    base = (folder or Path.home() / ".cels").resolve()
    require(not base.is_relative_to(ROOT))
    path = base / ("learner-" + alias + ".sqlite3")
    require(not path.is_symlink())
    return path


def snapshot(path):
    require(path.is_file())
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        require(db.execute("PRAGMA quick_check").fetchone()[0] == "ok")
        tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        require({"attempts", "judgements"} <= tables <= set(schema(tables)))
        records = {}
        for table, columns in schema(tables).items():
            records[table] = []
            if table in tables:
                rows = db.execute(f"SELECT * FROM {table} ORDER BY rowid")
                require([field[0] for field in rows.description] == columns.split())
                records[table] = list(map(dict, rows))
        return records


def export(alias, target, folder=None):
    source = profile(alias, folder)
    parent = target.parent.resolve(strict=True)
    require(not parent.is_relative_to(ROOT) and not parent.is_relative_to(source.parent))
    require(target.suffix == ".json")
    raw = encode(snapshot(source))
    decode(raw)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        staged = Path(tmp) / "archive"
        with staged.open("xb") as f:
            staged.chmod(0o600)
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        require(staged.read_bytes() == raw)
        os.link(staged, target)


def restore(archive, alias, folder=None):
    _publish(load(archive), alias, folder)


def _publish(records, alias, folder):
    """Accept only records returned by load or decode."""
    target = profile(alias, folder)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = profile("restore", Path(tmp))
        with closing(connect("restore", Path(tmp))) as db, db:
            if records["foundation_cards"]:
                db.execute("CREATE TABLE foundation_cards "
                           "(skill TEXT PRIMARY KEY, stage INTEGER NOT NULL, due TEXT NOT NULL)")
            if "general_history" in records:
                db.execute(progress.CREATE)
            if "rose_history" in records:
                db.execute(rose.CREATE)
            if "retention_history" in records:
                db.execute(retention.CREATE)
            for table, columns in schema(records).items():
                if records[table]:
                    keys = columns.split()
                    params = ",".join(":" + k for k in keys)
                    db.executemany(f"INSERT INTO {table} ({','.join(keys)}) VALUES ({params})",
                                   records[table])
        staged.chmod(0o600)
        require(snapshot(staged) == records)
        for suffix in ("-journal", "-wal", "-shm"):
            require(not os.path.lexists(str(target) + suffix))
        # Atomic creation on the same filesystem. Never replace an existing alias.
        os.link(staged, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("export", "check", "restore"):
        cmd = commands.add_parser(name)
        cmd.add_argument("archive", type=Path)
        if name == "export":
            cmd.add_argument("--profile", required=True)
        if name == "restore":
            cmd.add_argument("--new-profile", required=True)
    args = parser.parse_args()
    try:
        if args.command == "export":
            export(args.profile, args.archive)
            print("Plaintext backup created. Keep it private.")
        elif args.command == "check":
            for table, rows in load(args.archive).items():
                print(table, len(rows))
        else:
            restore(args.archive, args.new_profile)
            print("Restored and verified a new profile.")
    except FileExistsError:
        parser.error("Destination already exists. Choose a new name.")
    except (OSError, ValueError, sqlite3.Error, OverflowError, RecursionError):
        parser.error("Check the archive, schema, alias and file paths. No replacement performed.")


if __name__ == "__main__":
    main()
