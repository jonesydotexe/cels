# Evidence and retention

Use [M0–M5](mastery.tsv) per skill. Record the prompt, target criterion, actual response, assistance, correction and evidence reference. Compare verified performance with the proposed criteria. Credit spontaneous practice on the same terms. Attendance, passive reading and repetition of an identical answer cannot establish mastery. Require independent recall and unfamiliar transfer for mastery, then delayed independent transfer for consolidation.

Keep the last verified judgement with its date. Mark overdue evidence for reassessment. Inactivity never lowers mastery. If new performance conflicts with earlier evidence, investigate the error with a varied task and document the reason for any revised judgement.

## Proposed scheduling policy

Start a new item at index zero with review due tomorrow. On an actual review call [schedule](review.py) with the attempt date, existing index, outcome and [days](../temporal/review.toml). Independent success advances one interval up to the cap. Assisted success moves back one. Failure resets to tomorrow. Calculate from the actual attempt date. An absence leaves the item due.

Use select with local calendar dates, the daily limit and already studied subject IDs. Prioritise oldest due reviews, weak skills and unexplored material in that order. A weak skill may be selected early. Combine due skills for one subject into a single session. Carry unselected items forward. The scheduler does not award mastery.
