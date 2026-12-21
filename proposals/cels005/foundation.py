"""Optional, profile-bound review cards. Never write attempts or judgements."""
from datetime import timedelta
import json
from pathlib import Path

from assessment.review import schedule
from learn import RULES, TABLES, latest
from proposals.cels011.variants import attach
from proposals.cels011.general import load as load_general
from proposals.cels013.lesson import LESSON
from proposals.cels013.progress import snapshot as rose_snapshot
from .graph import recommend, validate

HERE = Path(__file__).parent
GRAPH = json.loads((HERE / "CELS-004.json").read_text(encoding="utf8"))
validate(GRAPH)
GENERAL = attach(load_general(GRAPH, TABLES))
NODES = {node["id"]: node for node in GRAPH["nodes"]}
SKILLS = ("k-sentence-construction", "k-addition", "k-vocabulary-audit", "k-subtraction")
OUTCOMES = {"Correct independently": "independent", "Correct with a hint": "assisted",
            "Needs practice": "failed"}


def assets():
    """Serve the standalone diagnostic under the existing external-only CSP."""
    html = (HERE / "CELS-003.html").read_text(encoding="utf8")
    head, tail = html.split("<style>")
    css, body = tail.split("</style>")
    css += """
    #rose-word{display:block;width:100%;min-height:48px;margin:.6rem 0;padding:.5rem;
      box-sizing:border-box;font:inherit;color:inherit;border:2px solid #536979;border-radius:.5rem}
    #rose-word:focus-visible{outline:3px solid #873600;outline-offset:3px}
    """
    body, script = body.split("<script>")
    script, end = script.split("</script>")
    head = '\n'.join(line for line in head.splitlines() if not line.startswith('<meta http-equiv='))
    page = (head + '<link rel="stylesheet" href="/foundation.css">' + body
            + '<script src="/foundation.js"></script><script src="/rose.js"></script><script src="/reviews.js"></script>' + end)
    return {"/foundation": (page, "text/html"), "/foundation.css": (css, "text/css"),
            "/foundation.js": (script, "text/javascript"),
            "/rose.js": ((HERE.parent / "cels013" / "rose.js").read_text(encoding="utf8"), "text/javascript"),
            "/reviews.js": ((HERE / "reviews.js").read_text(encoding="utf8"), "text/javascript")}


def cards(db):
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='foundation_cards'").fetchone():
        return {}
    return {row["skill"]: dict(row) for row in db.execute("SELECT * FROM foundation_cards")}


def snapshot(db, day):
    from proposals.cels011.progress import progress
    marks = {k: r["state"] for k, r in latest(db, "judgements").items() if k in NODES and NODES[k]["kind"] == "skill"}
    advice = {}
    for skill in SKILLS:
        advice[skill] = {}
        for status in OUTCOMES:
            result = recommend(GRAPH, skill, status, marks)
            if result["action"] == "worked_example_then_retry":
                tip = " ".join(NODES[k]["support"] for k in result["suggestions"])
            else:
                tip = ("Try a new setting for " if result["action"] == "try_transfer"
                       else "Explore ") + NODES[skill]["name"] + "."
                for k in result["related"]:
                    tip += " Related practice: " + NODES[k]["name"] + "."
            advice[skill][status] = tip
    return dict(day=day.isoformat(), cards=cards(db), advice=advice, general=GENERAL, rose=LESSON,
                rose_progress=rose_snapshot(db, day), progress=progress(db, day))


def change(db, day, data):
    op = data["op"]
    expected = {"op", "day", "skill", "consent", "previous"}
    if op == "foundation-save":
        expected.add("status")
    if (op not in ("foundation-save", "foundation-remove") or set(data) != expected
            or data["consent"] is not True or data["day"] != day.isoformat()
            or data["skill"] not in SKILLS):
        raise ValueError("Invalid review request")
    skill = data["skill"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = cards(db).get(skill)
        if data["previous"] != (old and old["due"]):
            raise ValueError("Review changed. Reload first.")
        if op == "foundation-remove":
            if not old:
                raise ValueError("Missing card")
            db.execute("DELETE FROM foundation_cards WHERE skill=?", (skill,))
        else:
            status = data["status"]
            if not isinstance(status, str) or status not in OUTCOMES:
                raise ValueError("Unassessed answers cannot be saved")
            days = RULES["days"]
            if old:
                if old["due"] > day.isoformat():
                    raise ValueError("Review is not due")
                stage, due = schedule(day, old["stage"], OUTCOMES[status], days)
            else:
                stage, due = 0, day + timedelta(days=days[0])
            db.execute("CREATE TABLE IF NOT EXISTS foundation_cards "
                       "(skill TEXT PRIMARY KEY, stage INTEGER NOT NULL, due TEXT NOT NULL)")
            db.execute("INSERT OR REPLACE INTO foundation_cards VALUES (?,?,?)",
                       (skill, stage, due.isoformat()))
    return cards(db)
