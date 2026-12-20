"""Print learner prompts, optionally with marking criteria."""
import argparse
from validate import validate


def render(tables, project, answers=False):
    rows = (r for r in tables["activities"].values() if r["project"] == project)
    for row in sorted(rows, key=lambda r: (r["level"], r["id"])):
        print(f"## {row['level']} · {row['name']} ({row['id']})\n")
        print(row["prompt"], end="\n\n")
        if answers:
            print(f"**{row['subskill']}** — {row['criterion']}\n")


if __name__ == "__main__":
    tables = validate()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=sorted({r["project"] for r in tables["activities"].values()}))
    parser.add_argument("--answers", action="store_true")
    args = parser.parse_args()
    render(tables, args.project, args.answers)
