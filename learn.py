"""Offline CELS practice. All learner data stays in a private local directory."""
import argparse
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
import re
import sqlite3
import tomllib

from assessment.review import schedule
from hierarchy import lineage
from validate import ROOT, validate

TABLES = validate()
RULES = tomllib.loads((ROOT / "temporal/review.toml").read_text())
TASKS = TABLES["activities"]
PATHS = {key: lineage(TABLES, row["subskill"]) for key, row in TASKS.items()}
OUTCOMES = ("independent", "assisted", "failed")


def connect(name, folder=None):
    if not re.fullmatch("[a-z][a-z0-9_-]{0,31}", name):
        raise ValueError("Use a lowercase alias starting with a letter, up to 32 characters.")
    folder = (folder or Path.home() / ".cels").resolve()
    path = folder / ("learner-" + name + ".sqlite3")
    if folder.is_relative_to(ROOT) or path.is_symlink():
        raise ValueError("Choose storage outside the repository without file symlinks.")
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS attempts (
          day TEXT, subject TEXT, skill TEXT, activity TEXT, prompt TEXT, criterion TEXT,
          response TEXT, outcome TEXT, correction TEXT, stage INTEGER, due TEXT,
          PRIMARY KEY(day, activity));
        CREATE TABLE IF NOT EXISTS judgements (
          day TEXT, skill TEXT, state TEXT, evidence TEXT);
    """)
    return db


def latest(db, table):
    sql = {"attempts": "SELECT * FROM attempts ORDER BY rowid",
           "judgements": "SELECT * FROM judgements ORDER BY rowid"}
    field = "activity" if table == "attempts" else "skill"
    return {row[field]: row for row in db.execute(sql[table])}


def plan(db, day, chosen=None):
    history = latest(db, "attempts")
    marks = latest(db, "judgements")
    seen = {r[0] for r in db.execute("SELECT DISTINCT subject FROM attempts WHERE day=?",
                                     (day.isoformat(),))}
    remaining = RULES["daily_subject_limit"] - len(seen)
    if chosen and chosen not in TASKS:
        raise ValueError("Unknown activity")
    groups = {}
    for key, task in TASKS.items():
        subject, skill = PATHS[key][2:4]
        if subject in seen or (chosen and subject != PATHS[chosen][2]):
            continue
        last = history.get(key)
        due = last["due"] if last else None
        weak = skill in marks and marks[skill]["state"] in ("M1", "M2")
        if due and due <= day.isoformat():
            group = 0
        elif chosen == key:
            group = 1
        elif last:
            continue
        elif weak:
            group = 2
        else:
            group = 3
        rank = (group, due or "", task["level"], key)
        groups.setdefault(subject, []).append(rank)
    result = []
    for rows in sorted(groups.values(), key=min)[:max(0, remaining)]:
        rows.sort()
        batch = [r[-1] for r in rows if r[0] <= 1]
        result.append(batch or [rows[0][-1]])
    return result


def save(db, day, answers):
    """Commit a single subject together. Recheck limits after taking the write lock."""
    if not answers:
        raise ValueError("Empty session")
    with db:
        db.execute("BEGIN IMMEDIATE")
        if any(key not in TASKS for key in answers):
            raise ValueError("Unknown activity")
        batches = plan(db, day, next(reversed(answers)))
        if not batches or set(batches[0]) != set(answers):
            raise ValueError("Session changed or daily limit reached. Refresh the plan.")
        history = latest(db, "attempts")
        for key, (response, outcome, correction) in answers.items():
            if outcome not in OUTCOMES or not response.strip() or (
                    outcome != "independent" and not correction.strip()):
                raise ValueError("Include an answer and any necessary correction or help.")
            old = history.get(key)
            if old and old["day"] >= day.isoformat():
                raise ValueError("Check the local date before recording another attempt.")
            stage, due = (schedule(day, old["stage"], outcome, RULES["days"]) if old
                          else (0, day + timedelta(days=RULES["days"][0])))
            subject, skill = PATHS[key][2:4]
            task = TASKS[key]
            db.execute("INSERT INTO attempts VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                       (day.isoformat(), subject, skill, key, task["prompt"], task["criterion"],
                        response, outcome, correction, stage, due.isoformat()))


def assess(db, day, skill, state, evidence):
    if skill not in TABLES["skills"] or state not in TABLES["mastery"] or not evidence.strip():
        raise ValueError("Use a known skill, mastery state and evidence reference.")
    rows = list(db.execute("SELECT day,outcome FROM attempts WHERE skill=? ORDER BY rowid", (skill,)))
    if not rows:
        raise ValueError("Record a practice attempt first.")
    if state >= "M3" and rows[-1]["outcome"] != "independent":
        raise ValueError("An independent demonstration is required.")
    prior = latest(db, "judgements").get(skill)
    if state == "M5" and (not prior or prior["state"] not in ("M4", "M5")
                          or rows[-1]["day"] <= prior["day"]):
        raise ValueError("Record mastery and demonstrate independent transfer on a later day.")
    with db:
        db.execute("INSERT INTO judgements VALUES (?,?,?,?)",
                   (day.isoformat(), skill, state, evidence.strip()))


def report(db, day):
    history = latest(db, "attempts")
    marks = latest(db, "judgements")
    counts = dict(db.execute("SELECT outcome,count(*) FROM attempts GROUP BY outcome"))
    print(f"{len(history)}/{len(TASKS)} activities attempted")
    print(" | ".join(f"{k} {counts.get(k, 0)}" for k in OUTCOMES))
    print("Due today or overdue", sum(r["due"] <= day.isoformat() for r in history.values()))
    for skill in sorted({r["skill"] for r in history.values()}):
        mark = marks.get(skill)
        state = mark["state"] if mark else "M0"
        due = min(r["due"] for r in history.values() if r["skill"] == skill)
        flag = "overdue" if due < day.isoformat() else "due" if due == day.isoformat() else ""
        print(skill, state, TABLES["mastery"][state]["name"], due, flag)


def practise(db, day, batch):
    answers = {}
    for key in batch:
        task = TASKS[key]
        print(key, task["level"], task["prompt"])
        answer = input("Answer or private work reference (blank cancels session)> ").strip()
        if not answer:
            return
        print("Criterion:", task["criterion"])
        result = input("independent / assisted / failed> ").strip()
        note = input("Correction or help received (optional for independent)> ").strip()
        answers[key] = answer, result, note
    save(db, day, answers)
    updated = latest(db, "attempts")
    for key in answers:
        print(key, "next review", updated[key]["due"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="default")
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("plan", "report", "history"):
        commands.add_parser(cmd)
    commands.add_parser("study").add_argument("activity", nargs="?")
    mark = commands.add_parser("assess")
    mark.add_argument("skill")
    mark.add_argument("state", choices=TABLES["mastery"])
    args = parser.parse_args()
    today = date.today()
    try:
        with closing(connect(args.profile)) as db:
            if args.command == "report":
                report(db, today)
            elif args.command == "history":
                for table in ("attempts", "judgements"):
                    for row in db.execute("SELECT * FROM " + table + " ORDER BY rowid"):
                        print(dict(row))
            elif args.command == "assess":
                print(TABLES["mastery"][args.state]["criterion"])
                assess(db, today, args.skill, args.state, input("Evidence and rationale> "))
                print("Recorded", args.skill, args.state)
            else:
                batches = plan(db, today, getattr(args, "activity", None))
                if not batches:
                    print("No eligible session today. Check report for review dates.")
                elif args.command == "study":
                    practise(db, today, batches[0])
                else:
                    for batch in batches:
                        print(PATHS[batch[0]][2], *batch)
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.error(str(error))
    except (EOFError, KeyboardInterrupt):
        print("Stopped. Check history for saved attempts.")


if __name__ == "__main__":
    main()
