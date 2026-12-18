# CELS

**DEV · Curriculum and activity tools** · [CommonWorks registry](https://github.com/jonesydotexe/commonworks/blob/dev/manifest.toml)

## Getting started

Run `python3 -B activities.py rose` with Python 3.11 or later to print a sample activity set. The project ID selects a CELS exercise.

## Keyboard, mouse and touch

Run `python3 -B study.py` from the checkout with Python 3.11+ and SQLite. It opens the default browser on this computer. Use `--profile demo` to choose an alias shared with learn.py or `--no-browser` to print the local link only. Keep that link private. Stop with Ctrl+C in the terminal when finished.

| Key | Action |
| --- | --- |
| 1–5 | Today, Reviews, Browse, Progress or Errors |
| S | Start the next subject |
| / | Focus curriculum search |
| Tab or Shift + Tab | Move between controls |
| Enter or Space | Activate the focused button |
| Ctrl + Enter | Submit the current form |
| Escape | Close help or request to leave a session |
| ? | Show keyboard help |

Single-key navigation pauses during study and text entry. Click or tap any activity to begin. Reveal the criterion after writing a response, choose an outcome, then save. The whole subject saves together. Expand a skill in Progress to record a judgement. Errors lists assisted and failed attempts. Reload between sessions after CLI changes or a date change.

The interface uses a temporary loopback server with no external assets. It works on touch devices running the server locally. A phone cannot connect to a server running on a separate computer. Records are unencrypted. Use a trusted local browser and keep a single profile window open. Closing the tab does not stop the process.

## Offline practice

Use a UTF-8 terminal from the repository root. Python 3.11+ with SQLite is sufficient.

```sh
python3 -B learn.py plan
python3 -B learn.py study
python3 -B learn.py report
```

Study presents one subject session. Answer before reading the criterion, then record your outcome. Repeat study for the next subject. Use [profile instructions](profiles/readme.md) for advanced access, evidence and storage details.

## Verification

Run `python3 -B validate.py` and `python3 -B -m unittest -v` from the repository root. See the curriculum audit below for coverage gaps.

Keep changes on `dev`. Merging into `main` requires explicit approval.

CELS is the CommonWorks framework for education and competency development. Learners build something, demonstrate a skill and revisit it after a delay. Start with the [manifest](manifest.toml) for machine-readable scope and the [implementation report](implementation.md) for authority and limits.

## Try a project

Open the [portfolio](projects/projects.tsv). For the Domestic Energy Laboratory use synthetic readings of 104 and 119 kWh one day apart. Ask the learner to calculate usage, explain the unit and identify what needs checking if the next reading falls to 5. Expect 15 kWh for the first interval. Flag the drop for investigation before calculating further usage.

Follow the [learning cycle](core/method.md), choose a [level](progression/readme.md) and [pathway](pathways/readme.md), then record [evidence](assessment/readme.md) privately. See the [profile example](profiles/readme.md).

No installation or network access is needed. The validator prints row counts and exits nonzero on failure. See the [change history](changelog.md).

## Curriculum coverage

See the [audit](registry/audit.md) for proposed exercises and unresolved allocations. Run `python3 -B audit.py` to list unlinked and shared subjects by owner as JSON.

## Curriculum hierarchy

See the [five-tier proposal](registry/hierarchy.md) for naming and compatibility. Run `python3 -B hierarchy.py` to export the full ownership paths as TSV.

## Run an activity set

Choose a project ID from the [portfolio](projects/projects.tsv) or run `python3 -B activities.py --help` to list all eight. Use a UTF-8 terminal. The first command prints learner prompts. The second includes criteria for review.

```sh
python3 -B activities.py rose
python3 -B activities.py rose --answers
```

The [activity registry](projects/activities.tsv) contains twelve proposed tasks per project, one per level L01–L12. Each row identifies one primary subskill. Follow its parent links for the assessed skill and subject. The examples use synthetic data. For the error book replay import schedule from assessment.review and use the days in temporal/review.toml.

Save work privately by activity ID, date and assistance received. Check each criterion after the attempt. Revisit the same skill with changed inputs before judging mastery.

## L12 evidence protocol

Treat the final task as a research brief. State a testable contribution and compare it with the closest prior work, citing sources and recording the search limits. Freeze the baseline and evaluation criteria before testing. Provide inputs, versions, commands, outputs and counterexamples. Separate synthetic results from observations.

An independent reviewer must reproduce the comparison and assess the originality claim. Record unresolved objections. Report a null result honestly and leave originality unverified if evidence is insufficient. Completing a worksheet confers no qualification.

## Licence

[The Unlicense](LICENSE).
