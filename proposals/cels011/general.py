"""Optional General practice, outside the one-activity-per-project registry."""
import json
from graphlib import TopologicalSorter
from pathlib import Path

LEVELS = ("L01", "L02", "L03", "L04", "L05", "L06")
STRANDS = {"Literacy": ("sentence-construction",)*6,
           "Numeracy": ("addition", "addition", "subtraction") + ("linear-equations",)*3,
           "Reasoning": ("deductive-reasoning",)*6}


def validate(data, graph, tables):
    def require(value, reason):
        if not value:
            raise ValueError(reason)

    require(data["status"] == "proposed" and data["domain"] == "general", "authority")
    nodes = {n["id"]: n["kind"] for n in graph["nodes"]}
    units = data["units"]
    require(len(units) == len(STRANDS)*len(LEVELS), "coverage")
    paths, prompts, deps = {}, set(), {}
    for u in units:
        key, strand, level = u["id"], u["strand"], u["level"]
        require(strand in STRANDS and level in LEVELS and level in tables["levels"], "scope")
        index = LEVELS.index(level)
        skill = "k-" + STRANDS[strand][index]
        require(key == strand[:3].lower()+"-"+level[1:] and key not in deps, "identifier")
        require(u["skill"] == skill and nodes.get(skill) == "skill", "skill")
        subject = tables["skills"][skill]["subject"]
        discipline = tables["subjects"][subject]["discipline"]
        require(tables["disciplines"][discipline]["domain"] == "general", "owner")
        for field in ("title","question","hint","why","task","criterion","model"):
            require(type(u[field]) is str and u[field].strip(), field)
        for field in ("question","task"):
            require(u[field] not in prompts, "duplicate prompt")
            prompts.add(u[field])
        options = u["choices"]
        require(type(options) is list and len(options) == 3 and
                all(type(x) is str and x.strip() for x in options)
                and len({x.strip().casefold() for x in options}) == 3, "choices")
        require(type(u["answer"]) is int and 0 <= u["answer"] < 3, "answer")
        require(type(u["before"]) is list and u["before"] and
                len(set(u["before"])) == len(u["before"]), "prerequisites")
        deps[key] = u["before"]
        paths[strand, level] = u
    tuple(TopologicalSorter(deps).static_order())
    for (strand, level), u in paths.items():
        index = LEVELS.index(level)
        prev = paths[strand, LEVELS[index-1]] if index else None
        expected = [prev["id"]] if prev else []
        if not prev or prev["skill"] != u["skill"]:
            prep = "prep-" + u["skill"][2:]
            require(nodes.get(prep) == "readiness", "unknown readiness")
            expected.append(prep)
        require(u["before"] == expected, "missing or unexpected prerequisite")
    return units


def load(graph, tables):
    data = json.loads(Path(__file__).with_name("general.json").read_text(encoding="utf8"))
    units = validate(data, graph, tables)
    support = {n["id"]: n["support"] for n in graph["nodes"] if n["kind"] == "readiness"}
    return [dict(u, objective=tables["levels"][u["level"]]["objective"],
                 support=[support[k] for k in u["before"] if k in support]) for u in units]
