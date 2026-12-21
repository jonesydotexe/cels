"""Optional per-unit General history. No raw answers or mastery writes."""
from datetime import date, timedelta

from assessment.review import schedule
from learn import RULES, OUTCOMES
from proposals.cels005.foundation import GENERAL

UNITS = {u["id"]: u for u in GENERAL}
COLUMNS = "unit day outcome stage due"
CREATE = """CREATE TABLE IF NOT EXISTS general_history (
    unit TEXT NOT NULL, day TEXT NOT NULL, outcome TEXT NOT NULL,
    stage INTEGER NOT NULL, due TEXT NOT NULL, PRIMARY KEY(unit, day))"""


def event(unit, day, outcome, previous):
    if not isinstance(unit, str) or unit not in UNITS or outcome not in OUTCOMES:
        raise ValueError("Invalid General review")
    days = RULES["days"]
    if previous:
        if previous["due"] > day.isoformat():
            raise ValueError("Review is not due")
        stage, due = schedule(day, previous["stage"], outcome, days)
    else:
        stage, due = 0, day + timedelta(days=days[0])
    return dict(unit=unit, day=day.isoformat(), outcome=outcome, stage=stage, due=due.isoformat())


def validate_history(rows):
    last = {}
    for row in rows:
        unit = row["unit"]
        expected = event(unit, date.fromisoformat(row["day"]), row["outcome"], last.get(unit))
        if expected != row:
            raise ValueError("Invalid General history")
        last[unit] = row


def history(db):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='general_history'").fetchone():
        return []
    return list(map(dict, db.execute("SELECT * FROM general_history ORDER BY rowid")))


def recommend(latest, day, streaks=None):
    due = sorted((r["due"], k) for k, r in latest.items() if r["due"] <= day.isoformat())
    if due:
        return dict(unit=due[0][1], reason="Due for review")
    # Independent success resets a run of assisted or failed checks.
    streaks = streaks or {}
    for key in reversed(latest):
        if streaks.get(key, 0) >= 2:
            earlier = next((k for k in UNITS[key]["before"] if k in UNITS and
                            latest.get(k, {}).get("outcome") != "independent"), None)
            return dict(unit=earlier or key, reason="Review repeated difficulty",
                        practice=True, repeated=True,
                        why=f'{UNITS[key]["title"]} needed support on {streaks[key]} consecutive checks.')
    # Follow the most recently saved attempt first. Prerequisites never gate access.
    for key, row in reversed(list(latest.items())):
        if row["outcome"] != "independent":
            for earlier in UNITS[key]["before"]:
                if earlier in UNITS and earlier not in latest:
                    return dict(unit=earlier, reason="Try this earlier step")
            return dict(unit=key, reason="Revisit the worked example", practice=True)
        for candidate, u in UNITS.items():
            if key in u["before"] and candidate not in latest:
                return dict(unit=candidate, reason="Build on your last check")
    for key, u in UNITS.items():
        if key not in latest and not any(k in UNITS for k in u["before"]):
            return dict(unit=key, reason="Explore another strand")
    for key in UNITS:
        if key not in latest:
            return dict(unit=key, reason="Try another check")
    return None


def progress(db, day):
    last, errors, streaks = {}, [], {}
    for row in history(db):
        key = row["unit"]
        streaks[key] = 0 if row["outcome"] == "independent" else streaks.get(key, 0) + 1
        last.pop(key, None)
        last[key] = row
        if row["outcome"] != "independent":
            errors.append(row)
    return dict(latest=last, errors=errors[::-1], suggestion=recommend(last, day, streaks))


def change(db, day, data):
    op = data["op"]
    fields = {"op", "day", "unit", "previous", "consent"}
    if op == "general-save":
        fields.add("outcome")
    if (op not in ("general-save", "general-remove") or set(data) != fields
            or data["consent"] is not True or data["day"] != day.isoformat()
            or not isinstance(data["unit"], str) or data["unit"] not in UNITS):
        raise ValueError("Invalid General request")
    key = data["unit"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = progress(db, day)["latest"].get(key)
        if data["previous"] != old:
            raise ValueError("Progress changed. Reload first.")
        if op == "general-remove":
            if not old:
                raise ValueError("No history to remove")
            db.execute("DELETE FROM general_history WHERE unit=?", (key,))
        else:
            row = event(key, day, data["outcome"], old)
            db.execute(CREATE)
            db.execute("INSERT INTO general_history VALUES (:unit,:day,:outcome,:stage,:due)", row)
        return progress(db, day)
