"""Report explicit project links. No inferred coverage or learner scores."""
from collections import defaultdict
from validate import validate


def coverage(tables):
    links = defaultdict(list)
    for project, row in tables["projects"].items():
        for subject in row["subjects"].split(","):
            links[subject].append(project)
    result = {}
    for domain in tables["domains"]:
        owned = {key: links[key] for key, row in tables["subjects"].items()
                 if tables["disciplines"][row["discipline"]]["domain"] == domain}
        result[domain] = {
            "total": len(owned),
            "linked": sum(bool(v) for v in owned.values()),
            "shared": sorted(k for k, v in owned.items() if len(v) > 1),
            "unlinked": sorted(k for k, v in owned.items() if not v),
        }
    return result


if __name__ == "__main__":
    import json
    print(json.dumps(coverage(validate()), indent=2))
