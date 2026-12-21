"""Proposed English cues keyed by canonical IDs. Never infer IDs from spelling."""
import json
from pathlib import Path

ROOTS = Path(__file__).with_name("roots.json")
STAGES = (1, 2, 4, 8)
WORDS = ("be", "not", "to", "or", "i", "you", "it", "is")
# Example, role in context, distractor, independent retrieval cue.
CUES = {
    "RV-001": ("Please be quiet.", "Asks for a state", "Names a person",
               "Use the base form of the verb of being. Try to ___ patient."),
    "RV-002": ("The shop is not open.", "Makes a negative statement", "Offers a choice",
               "Make this sentence negative. We are ___ ready."),
    "RV-003": ("We walk to school.", "Points towards a destination", "Refers to the speaker",
               "Supply the missing word for direction. From home ___ work."),
    "RV-004": ("Tea or coffee?", "Offers alternatives", "Denies both choices",
               "Offer a choice. Would you like rice ___ bread?"),
    "RV-005": ("I can swim.", "Refers to the speaker", "Refers to the listener",
               "Speak about yourself alone. ___ am here."),
    "RV-006": ("Can you help?", "Addresses the listener", "Names the speaker",
               "Address the person beside you. Can ___ hear me?"),
    "RV-007": ("The box fell. It broke.", "Refers back to the box", "Names the listener",
               "Refer back to the lamp. I bought a lamp. ___ works well."),
    "RV-008": ("The sky is blue.", "Links the sky to a description", "Offers two alternatives",
               "Describe one thing in the present. The door ___ open."),
}


def lesson(rows):
    if type(rows) is not list or len(rows) != len(WORDS):
        raise ValueError("Expected the U8 projection")
    result = []
    for rank, (row, word) in enumerate(zip(rows, WORDS), 1):
        key = f"RV-{rank:03d}"
        stage = next(n for n in STAGES if rank <= n)
        expected = dict(canonical_id=key, word=word, rank=rank, stage=stage)
        if (row != expected or type(row["stage"]) is not int or type(row["rank"]) is not int):
            raise ValueError("Invalid canonical record " + key)
        example, role, distractor, cue = CUES[key]
        result.append(dict(root=expected, example=example, role=role, distractor=distractor, cue=cue))
    return result


LESSON = lesson(json.loads(ROOTS.read_text(encoding="utf8")))
