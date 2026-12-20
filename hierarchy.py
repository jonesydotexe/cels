"""Print a tab-separated ownership path for one subskill or all subskills."""
import argparse
from validate import validate


def lineage(tables, subskill):
    skill = tables["subskills"][subskill]["skill"]
    subject = tables["skills"][skill]["subject"]
    discipline = tables["subjects"][subject]["discipline"]
    domain = tables["disciplines"][discipline]["domain"]
    return domain, discipline, subject, skill, subskill


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subskill", nargs="?")
    args = parser.parse_args()
    tables = validate()
    if args.subskill and args.subskill not in tables["subskills"]:
        parser.error("unknown subskill")
    print("domain", "discipline", "subject", "skill", "subskill", sep="\t")
    for key in [args.subskill] if args.subskill else tables["subskills"]:
        print(*lineage(tables, key), sep="\t")
