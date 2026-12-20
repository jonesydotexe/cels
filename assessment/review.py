"""Pure scheduling functions. Stage indexes the current waiting interval."""
from datetime import timedelta


def schedule(day, stage, outcome, days):
    if not 0 <= stage < len(days):
        raise ValueError("unknown stage")
    if outcome == "independent":
        stage = min(stage + 1, len(days) - 1)
    elif outcome == "assisted":
        stage = max(stage - 1, 0)
    elif outcome == "failed":
        stage = 0
    else:
        raise ValueError("unknown outcome")
    return stage, day + timedelta(days=days[stage])


def select(day, items, limit, seen=()):
    """Items are (subject, due date or None, weak flag)."""
    used = set(seen)
    selected = []

    def rank(item):
        subject, due, weak = item
        group = 0 if due and due <= day else 1 if weak else 2
        return group, due or day, subject

    for item in sorted(items, key=rank):
        subject, due, weak = item
        if len(used) >= limit:
            break
        if subject in used or (due and due > day and not weak):
            continue
        selected.append(subject)
        used.add(subject)
    return selected
