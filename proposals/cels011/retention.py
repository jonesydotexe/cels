"""Optional delayed checks, separate from diagnostic and judgement history."""
from datetime import date

from .progress import event

COLUMNS = "unit day outcome stage due variant"
CREATE = """CREATE TABLE IF NOT EXISTS retention_history (
    unit TEXT NOT NULL, day TEXT NOT NULL, outcome TEXT NOT NULL,
    stage INTEGER NOT NULL, due TEXT NOT NULL, variant TEXT NOT NULL,
    PRIMARY KEY(unit, day))"""


def entry(unit, day, outcome, variant, previous):
    if (variant not in ("A", "B") or outcome not in ("failed", "independent")
            or previous and variant == previous["variant"]):
        raise ValueError("Invalid retention check")
    return dict(event(unit, day, outcome, previous), variant=variant)


def validate_history(rows):
    last = {}
    for row in rows:
        key = row["unit"]
        expected = entry(key, date.fromisoformat(row["day"]), row["outcome"],
                         row["variant"], last.get(key))
        if expected != row:
            raise ValueError("Invalid retention history")
        last[key] = row


def snapshot(db):
    groups = {}
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='retention_history'").fetchone():
        for row in db.execute("SELECT * FROM retention_history ORDER BY rowid"):
            groups.setdefault(row["unit"], []).append(dict(row))
    return groups


def change(db, data, day):
    save = data["op"] == "retention-save"
    fields = {"op", "day", "unit", "previous", "consent"}
    if save:
        fields.update(("outcome", "variant"))
    if (set(data) != fields or data["consent"] is not True or data["day"] != day.isoformat()
            or not isinstance(data["unit"], str)):
        raise ValueError("Invalid retention request")
    key = data["unit"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = snapshot(db).get(key, [])
        old = rows[-1] if rows else None
        if old != data["previous"]:
            raise ValueError("Evidence changed. Reload first.")
        if save:
            row = entry(key, day, data["outcome"], data["variant"], old)
            db.execute(CREATE)
            db.execute("INSERT INTO retention_history VALUES "
                       "(:unit,:day,:outcome,:stage,:due,:variant)", row)
        elif old and data["op"] == "retention-remove":
            db.execute("DELETE FROM retention_history WHERE unit=?", (key,))
        else:
            raise ValueError("No saved evidence")
        return snapshot(db)
