# CELS-011 · Proposed General practice

Start the local study server with `python3 -B study.py --profile demo`. Choose **Foundations & reviews** then **General practice · L01–L06**. Select any starting point. The original four-question diagnostic and its optional saved reviews remain available separately.

| Strand | L01 · Recognise | L02 · Describe | L03 · Understand |
| --- | --- | --- | --- |
| Literacy | Identify the action | Preserve actor and object | Explain a role reversal |
| Numeracy | Choose a total | Explain making ten | Explain a difference and check by addition |
| Reasoning | Recognise a conclusion | Describe a two-rule chain | Test a reversed implication with a counterexample |

CELS-018 adds these proposed tasks. They sample the objectives and do not certify qualification equivalence.

| Strand | L04 · Apply | L05 · Analyse | L06 · Integrate |
|---|---|---|---|
| Literacy | Give instructions | Resolve ambiguity | Combine notices |
| Numeracy | Recover unit prices | Find a modelling error | Compare plans |
| Reasoning | Apply two conditions | Test a universal claim | Combine rules with exceptions |

Each of the 18 units combines one multiple-choice diagnostic with an independent response task, criterion and worked example. The learner compares their own response. A correct choice alone cannot establish competence. The optional hint distinguishes assisted answers. Skips and access barriers remain unassessed. The default path remains session-only. CELS-012 adds a separate save choice for each assessed diagnostic. The browser receives all items at once, so the answer key is inspectable.

The JSON catalogue references the existing General skills and CELS-004 readiness nodes. Each L02–L06 unit suggests the preceding unit in its strand. Numeracy adds subtraction readiness at L03 and linear equation readiness at L04. These suggestions never lock a level. They do not alter the 96 project activities, canonical ROSE material or HFIL. Level placement and educational effectiveness require learner and educator review.

Run `python3 -B -m unittest -v proposals.cels011.test_general_units` from the root. The accessibility browser suite also checks each diagnostic, practice disclosure, hint, access barrier, skip, wrong answer and optional navigation path using synthetic data.

## CELS-012 · Opt-in progress

Choose **Save General result** after an assessed diagnostic to record the unit ID, date, outcome, interval stage and due date in the named local profile. Raw choices, written work, skips and access barriers are never recorded. The answer key and correction come from the curriculum. Self-checking a practice task is separate from saving a diagnostic. No mastery judgement is inferred.

Each unit has its own history. A first save schedules tomorrow. On a due or overdue day an independent answer advances one interval, an assisted answer steps back one and a failed answer resets to tomorrow. Intervals are 1, 3, 7, 14, 30, 60 and 120 days after the actual attempt. Early practice never changes a date. Reopen after midnight or if another tab changes the same unit.

The catalogue suggests overdue work first. Otherwise it uses the latest outcome to offer a next unit, an earlier prerequisite or a worked example. All levels remain available. Open **General error book** to see assisted and failed outcomes with the corresponding explanation. Removing a unit's history clears its dates and corrections after confirmation. Previous backup copies are unaffected.

The study dashboard links to these records from Today, Progress, Reviews and Errors. General checks are separate from the daily subject count. Backups containing the General history table use version 2. Version 1 imports remain supported. An older client cannot read version 2. Profiles and exported files remain unencrypted.

## CELS-019 · Proposed reassessment

After answering a General check, choose **Try an unseen question**. Each unit has two alternatives in a fixed order. Opening an item consumes it for the lifetime of this page, including skips and access barriers. Only answered alternatives count towards the displayed result. Unsaved exposure disappears on reload. Questions and keys are delivered to the browser, so this is formative practice and cannot establish prior exposure across visits.

Two correct alternatives prompt a provisional M3 evidence review. Verify the learner’s explanation and independent work on a varied task before considering a judgement. One correct answer alone prompts an explanation. Errors suggest guided practice. This proposed threshold has no educational validation. No answer text is submitted and no mastery judgement is awarded.

## CELS-020 · Optional delayed checks

Save a scored alternative to start a separate schedule for that unit. The local profile keeps the unit, A/B identifier, outcome, date, stage and due date. No ongoing permission is assumed. Only a deliberate save records each result. Skips, access barriers and early practice cannot advance the schedule. Unsaved exposure cannot be recognised across reloads.

Return to General practice for due checks. A and B alternate, so later reviews reuse familiar questions. Two independent successes on separate dates prompt a transfer check. This cannot establish M5. Remove the unit’s retention history separately from its diagnostic history. Existing backup copies remain unchanged.

Profiles with a retention table export as version 4. Earlier archives remain importable. Older clients cannot import version 4. Profiles and backups are unencrypted.
