"""Opt-in ROSE practice. One timeline per canonical root across both modes."""
from datetime import date, timedelta

from assessment.review import schedule
from learn import OUTCOMES, RULES
from .lesson import LESSON, STAGES

ROOTS = {item["root"]["canonical_id"]: item["root"] for item in LESSON}
COLUMNS = "canonical_id day mode outcome stage due"
CREATE = """CREATE TABLE IF NOT EXISTS rose_history (
    canonical_id TEXT NOT NULL, day TEXT NOT NULL, mode TEXT NOT NULL,
    outcome TEXT NOT NULL, stage INTEGER NOT NULL, due TEXT NOT NULL,
    PRIMARY KEY(canonical_id, day))"""


def event(key, day, mode, outcome, previous):
    if (not isinstance(key, str) or key not in ROOTS or mode not in ("Recognition", "Retrieval")
            or outcome not in OUTCOMES):
        raise ValueError("Invalid ROSE result")
    days = RULES["days"]
    if previous:
        if day.isoformat() < previous["due"]:
            raise ValueError("Early practice cannot change a review")
        stage, due = schedule(day, previous["stage"], outcome, days)
    else:
        stage, due = 0, day + timedelta(days=days[0])
    return dict(canonical_id=key, day=day.isoformat(), mode=mode, outcome=outcome,
                stage=stage, due=due.isoformat())


def validate_history(rows):
    prior = {}
    for row in rows:
        key = row["canonical_id"]
        expected = event(key, date.fromisoformat(row["day"]), row["mode"],
                         row["outcome"], prior.get(key))
        if expected != row:
            raise ValueError("Inconsistent ROSE review history")
        prior[key] = row


def choose(latest, day, limit):
    eligible = [k for k, root in ROOTS.items() if root["stage"] <= limit]
    due = [k for k in eligible if k in latest and latest[k]["due"] <= day.isoformat()]
    if due:
        key = min(due, key=lambda k: (latest[k]["due"], OUTCOMES.index(latest[k]["outcome"])*-1, k))
        mode = "Recognition" if latest[key]["outcome"] == "failed" else "Retrieval"
        return dict(canonical_id=key, mode=mode, reason="Due review")
    for key in eligible:
        if key not in latest:
            return dict(canonical_id=key, mode="Recognition", reason="New root")
    return None


def snapshot(db, day):
    latest, errors = {}, []
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='rose_history'").fetchone():
        for row in db.execute("SELECT * FROM rose_history ORDER BY rowid"):
            item = dict(row)
            latest[item["canonical_id"]] = item
            if item["outcome"] != "independent":
                errors.append(item)
    return dict(latest=latest, errors=errors[::-1],
                suggestions={n: choose(latest, day, n) for n in STAGES})


def change(db, day, data):
    op = data["op"]
    fields = {"op", "day", "canonical_id", "consent", "previous"}
    if op == "rose-save":
        fields.update(("mode", "outcome"))
    key = data.get("canonical_id")
    if (op not in ("rose-save", "rose-remove") or set(data) != fields
            or data["day"] != day.isoformat() or data["consent"] is not True
            or not isinstance(key, str) or key not in ROOTS):
        raise ValueError("Invalid ROSE request")
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = snapshot(db, day)["latest"].get(key)
        if data["previous"] != old:
            raise ValueError("ROSE progress changed. Reload first.")
        if op == "rose-remove":
            if old is None:
                raise ValueError("No result to remove")
            db.execute("DELETE FROM rose_history WHERE canonical_id=?", (key,))
        else:
            row = event(key, day, data["mode"], data["outcome"], old)
            db.execute(CREATE)
            db.execute("INSERT INTO rose_history VALUES "
                       "(:canonical_id,:day,:mode,:outcome,:stage,:due)", row)
        return snapshot(db, day)
