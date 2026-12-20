# Private learner records

Keep profiles outside the checkout. Use a local reference for an artefact and exclude names, contact details, locations and health data. The following fictional example illustrates the proposed fields.

| Field | Example |
| --- | --- |
| Project and context | domestic-energy-laboratory / home |
| Subject and skill | s-arithmetic / k-subtraction |
| Subskill | u-subtraction-01 |
| Level and route | L04 / p-technical |
| Prompt and criterion | Find usage from 104 to 119 kWh with correct units |
| Response and support | 15 kWh, independent |
| Evidence and correction | local worksheet A, no correction |
| Mastery | M0 pending verification with varied tasks |
| Attempt and next review | 2026-01-01 / 2026-01-02 |
| Review stage and status | 0 / scheduled |

## Offline learner · DEV

Use the same alias on every invocation. Omitting the profile option selects default. The following example selects ROSE directly. Choose your own judgement after inspecting evidence.

```sh
python3 -B learn.py --profile demo plan
python3 -B learn.py --profile demo study a-script-recognition
python3 -B learn.py --profile demo report
python3 -B learn.py --profile demo history
python3 -B learn.py --profile demo assess k-script-recognition M2
```

- Enter a response or a reference to work stored elsewhere. A blank response cancels the entire subject session. Use independent, assisted or failed. Record any hint or correction for the last two outcomes. A session saves together after all responses validate.
- Plan groups due activities by subject, oldest first. It then favours unseen activities in skills marked M1 or M2 before other unseen work, breaking ties by level and ID. It excludes subjects already studied today. Unfinished reviews carry forward. Direct selection enables advanced or early practice within the same five-subject limit and includes due activities for that subject. An early repeat also changes the schedule.
- The first attempt starts at one day. Later attempts use [review intervals](../temporal/review.toml) from the local attempt date. Reviews track activities. Judgements track skills. Report shows the earliest review for each attempted skill. History prints full private entries.
- Use [mastery criteria](../assessment/mastery.tsv) to assess a skill with evidence and a rationale. M0 is the default. M3–M5 require the latest attempt to be independent. M5 also requires a later independent attempt after M4 or M5. The assessor must verify variety, transfer and evidence quality manually. Repeating a memorised answer is insufficient.
- Each alias uses an unencrypted SQLite file in `~/.cels/learner-ALIAS.sqlite3`. Aliases separate records within one OS account and provide no authentication. Avoid identifiers and sensitive text. Use a private home directory outside the checkout. Back up the file while the program is closed. No network service, reminder daemon or automatic grading runs.
