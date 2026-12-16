# Curriculum hierarchy · DEV proposal

Use the domain for primary stewardship, the discipline for the field of study and the subject for a coherent area that can support several skills. A skill is a reusable capability. A subskill states one observable action. A particular equation or reading belongs in a prompt, outside the catalogue.

For example, General → Mathematics → Algebra → Linear equations branches into solving an equation and verifying a solution. Assess these independently. A correct calculation alone does not demonstrate verification.

## Compatibility

Seven narrower subject labels now appear at skill level. Their original subject IDs remain stable for project links and historical records. Read the current label from the subject table. Never infer a name from an ID.

| Previous label | Revised subject |
| --- | --- |
| Tariff comparison | Consumer energy markets |
| Map reading | Cartography |
| Service mapping | Community services |
| Lesson design | Instructional design |
| Retrieval practice | Memory and learning |
| Rubric design | Educational measurement |
| Indexing | Information organisation |

An old subject-level attempt remains subject-level unless its evidence identifies a specific task. Do not award mastery across the wider subject automatically.

## Reproduce

Run `python3 -B hierarchy.py u-linear-equations-01` for one path or omit the argument for all paths. Each row follows a single parent reference from [subskill](subskills.tsv) to [skill](skills.tsv), [subject](subjects.tsv), [discipline](disciplines.tsv) and [domain](../domains/domains.tsv). Every parent needs at least one child. Add related records together. Define additional skills under existing subjects before proposing new subjects.

Projects still cite subjects. A linked subject does not imply that all its skills have been assessed. Progression levels, mastery states and pathways are separate dimensions.
