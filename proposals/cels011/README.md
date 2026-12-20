# CELS-011 · Proposed General practice

Start the local study server with `python3 -B study.py --profile demo`. Choose **Foundations & reviews** then **General practice · L01–L03**. Select any starting point. The original four-question diagnostic and its optional saved reviews remain available separately.

| Strand | L01 · Recognise | L02 · Describe | L03 · Understand |
| --- | --- | --- | --- |
| Literacy | Identify the action | Preserve actor and object | Explain a role reversal |
| Numeracy | Choose a total | Explain making ten | Explain a difference and check by addition |
| Reasoning | Recognise a conclusion | Describe a two-rule chain | Test a reversed implication with a counterexample |

Each of the nine units combines one multiple-choice diagnostic with an independent response task, criterion and worked example. The learner compares their own response. A correct choice alone cannot establish competence. The optional hint distinguishes assisted answers. Skips and access barriers remain unassessed. Nothing in the new section writes to the learner profile or changes the review schedule. The browser receives all items at once, so the answer key is inspectable.

The JSON catalogue references the existing General skills and CELS-004 readiness nodes. Each L02 or L03 unit suggests the preceding unit in its strand. Numeracy L03 adds a subtraction warm-up. These suggestions never lock a level. They do not alter the 96 project activities, canonical ROSE material or HFIL. Level placement and educational effectiveness require learner and educator review.

Run `python3 -B -m unittest -v proposals.cels011.test_general_units` from the root. The accessibility browser suite also checks each diagnostic, practice disclosure, hint, access barrier, skip, wrong answer and optional navigation path using synthetic data.
