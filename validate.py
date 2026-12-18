"""Validate the full CELS snapshot with Python 3.11+."""
import csv
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = {
    "projects/activities.tsv": "id name project level subskill prompt criterion",
    "registry/skills.tsv": "id name subject",
    "registry/subskills.tsv": "id name skill",
    "domains/domains.tsv": "id name",
    "registry/disciplines.tsv": "id name domain",
    "registry/subjects.tsv": "id name discipline",
    "progression/levels.tsv": "id name objective evidence",
    "assessment/mastery.tsv": "id name criterion",
    "pathways/pathways.tsv": "id name evidence",
    "projects/projects.tsv": "id name domain priority subjects acceptance",
}
DOMAINS = "General Home Defence Medics Care Education Food Infrastructure".split()
PROJECTS = "rose domestic-energy-laboratory navigation-conditioning anatomy-physiology social-care-mapping errorbook household-food-management anthro.software".split()
PRIORITIES = "high high medium low low high medium high".split()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate(root=ROOT):
    configs = {p.relative_to(root).as_posix(): tomllib.loads(p.read_text(encoding="utf8"))
               for p in root.rglob("*.toml")}
    manifest = configs["manifest.toml"]
    require(manifest["id"] == "cels" and manifest["branch"] == "dev", "identity")
    for key in ("digital_first", "analogue_optional", "project_based"):
        require(manifest[key] is True, key)
    require(manifest["tables"] == {Path(p).stem: p for p in SCHEMA}, "table paths")
    require({p.relative_to(root).as_posix() for p in root.rglob("*.tsv")} == set(SCHEMA),
            "unregistered or missing TSV")
    fork = configs[manifest["research"]]
    require(fork["id"] == "hfil" and fork["fork_of"] == manifest["id"]
            and fork["branch"] == "FORK" and fork["active"] is False
            and fork["starred"] is True and fork["status"] == "dormant", "HFIL")
    review = configs[manifest["review"]]
    days = review["days"]
    require(isinstance(days, list) and days and all(type(n) is int and n > 0 for n in days)
            and days == sorted(set(days)) and days[0] == 1, "intervals")
    require(type(review["daily_subject_limit"]) is int and review["daily_subject_limit"] > 0
            and review["repeat_subject"] is False, "daily policy")
    tables = {}
    ids = {manifest["id"], fork["id"]}
    for path, schema in SCHEMA.items():
        rows = tables[Path(path).stem] = {}
        names = set()
        with (root / path).open(encoding="utf8", newline="") as stream:
            reader = csv.reader(stream, delimiter="\t", strict=True)
            fields = schema.split()
            require(next(reader, None) == fields, path)
            for line, values in enumerate(reader, 2):
                where = f"{path}:{line}"
                require(len(values) == len(fields) and all(v.strip() == v and v for v in values), where)
                row = dict(zip(fields, values))
                key = row["id"]
                name = " ".join(row["name"].casefold().split())
                require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*", key)
                        and key.casefold() not in ids, "identifier " + where)
                require(name not in names, "duplicate name " + where)
                names.add(name)
                ids.add(key.casefold())
                rows[key] = row
        require(rows, path)
    domains = tables["domains"]
    require({k: r["name"] for k, r in domains.items()} == {x.lower(): x for x in DOMAINS}, "domains")
    require(list(tables["levels"]) == [f"L{i:02}" for i in range(1, 13)], "levels")
    states = "Unassessed Beginner Understanding Proficient Mastered Consolidated".split()
    require([(k, r["name"]) for k, r in tables["mastery"].items()] ==
            [(f"M{i}", n) for i, n in enumerate(states)], "mastery")
    require(len(tables["pathways"]) == 5, "pathways")
    for child, field, parent in (("subskills", "skill", "skills"),
                                 ("skills", "subject", "subjects"),
                                 ("subjects", "discipline", "disciplines"),
                                 ("disciplines", "domain", "domains")):
        require({r[field] for r in tables[child].values()} == set(tables[parent]), child)
    for table, prefix in (("skills", "k-"), ("subskills", "u-"), ("subjects", "s-"), ("disciplines", "d-"), ("pathways", "p-")):
        for key in tables[table]:
            require(re.fullmatch(prefix + r"[a-z0-9]+(?:-[a-z0-9]+)*", key), key)
    projects = tables["projects"]
    require(set(projects) == set(PROJECTS), "portfolio")
    for key, domain, priority in zip(PROJECTS, DOMAINS, PRIORITIES):
        row = projects[key]
        require((row["domain"], row["priority"]) == (domain.lower(), priority), key)
        refs = row["subjects"].split(",")
        require(len(set(refs)) == len(refs) and set(refs) <= tables["subjects"].keys(), key)
    used = set()
    coverage = {key: set() for key in projects}
    for key, row in tables["activities"].items():
        project = row["project"]
        leaf = row["subskill"]
        require(re.fullmatch(r"a-[a-z0-9]+(?:-[a-z0-9]+)*", key), key)
        require(project in projects and row["level"] in tables["levels"]
                and leaf in tables["subskills"], key)
        skill = tables["subskills"][leaf]["skill"]
        subject = tables["skills"][skill]["subject"]
        require(subject in projects[project]["subjects"].split(","), key + " subject outside project")
        used.add(subject)
        require(row["level"] not in coverage[project], key + " duplicate project level")
        coverage[project].add(row["level"])
    require(used == set(tables["subjects"]), "subject without activity")
    for project, levels in coverage.items():
        require(set(tables["levels"]) == levels, project + " missing level")
    return tables


if __name__ == "__main__":
    for table, records in validate().items():
        print(table, len(records))
