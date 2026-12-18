# Curriculum audit · 16 December 2026

Baseline 2889b6d. Run `python3 -B audit.py` for the current JSON inventory. The report counts a subject once if any project names it, grouped by its owning domain. A link shows intended use. It does not establish that a task assesses the skill or that anyone has demonstrated it.

All 32 disciplines have subjects. Each of the 37 subject records resolves to one discipline and one domain. No repeated IDs or normalised subject names were found. Of 16 project references, 14 are distinct. Arithmetic supports Home and Food. Programming supports Education and Infrastructure. Both examples reuse one record.

## Proposed exercises for the 23 gaps

These ideas have no effect on project links or priorities. Each exercise should produce an artefact and a criterion before registration.

| Owner | Linked / total | Candidate evidence |
| --- | --- | --- |
| General | 3 / 11 | For ROSE, compare Spanish, Arabic and Chinese glosses against cited examples. Use epistemology and formal logic to distinguish evidence from inference. For energy, derive an algebraic cost formula and summarise variation with statistics. For harmony, annotate a chord change in a language exercise set to music. |
| Home | 1 / 3 | Compare two tariffs at fixed consumption and show the effect on a monthly budget. |
| Defence | 2 / 3 | Allocate time across a walking itinerary and reconcile the planned total for resource planning. |
| Medics | 2 / 4 | Connect a cell biology diagram to a named tissue. Separately evaluate the source and denominator of a published public health statistic. |
| Care | 1 / 4 | Use fictional cases to compare developmental needs and social institutions. Explain where consent is needed before sharing case information. |
| Education | 2 / 4 | Write a retrieval lesson and a scoring rubric. Score two synthetic answers against the rubric. |
| Food | 1 / 4 | Trace a crop from production to cooking. Compare food composition on a common mass basis and cite the data. |
| Infrastructure | 2 / 4 | Parse synthetic electronics sensor logs and graph an ecological observation series with missing samples identified. |

## Reconciliation decisions still open

The 16 December operations table supplies the 32 discipline placements. The earlier 13 December seven-domain discussion treated English, mathematics and physical education as transferable. Keeping one registry owner permits use in any domain. Personal drill exclusions are not curriculum exclusions.

Earlier topics without exact labels include administration, resilience, security, emergency preparedness, first aid, relationships, welfare, food science, construction and transport. Decide whether each needs a subject, an alias or a narrower skill. No complete approved inventory was available. An absent label alone does not establish a missing requirement.

The catalogue mixes broad subjects such as English with narrow tasks such as tariff comparison. Define the subject versus skill boundary before expanding it. Review synonyms manually. A structurally valid reassignment can still be educationally wrong.

The coverage regression test pins the current counts and shared examples. When a project link changes intentionally, review the JSON diff and update the test and dated baseline together.

## Revision 4 follow-up

The table above records the original audit. Nine additional subject links now have activities, bringing project coverage to 23 of 37 subjects. Fourteen remain unlinked. Run `python3 -B audit.py` for current gaps. Project links alone do not imply assessed performance.

## Revision 5 follow-up

All eight projects now have six tasks each. Of 37 subjects, 32 have project links. Algebra, statistics, epistemology, formal logic and harmony remain unlinked in General. These counts measure explicit curriculum links only.

## Revision 6 · 18 December 2026

All 37 provisional subjects now have an explicit activity. ROSE covers epistemology and harmony. The energy project uses algebra, the error book uses formal logic and the lookup benchmark uses statistics. Each retains its original General owner. No historical gaps above remain open within this catalogue.
