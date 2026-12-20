# CELS-005 · General foundations

Review candidate only. Nothing here changes the adopted level ladder, mastery states, project priorities, HFIL status, ROSE records or learner database.

## Reproduce from the repository root

Use Python 3.11+ and Node 22+.

```sh
python3 -B validate.py
python3 -B -m unittest -v
python3 -B -m proposals.cels005.audit_general > /tmp/cels-general.json
python3 -B -m proposals.cels005.graph
node proposals/cels005/test.cjs
```

- CELS-001 checks structure, priorities, authority and review transitions.
- CELS-002 follows primary activity links to their owning subjects. Its 11 General subjects have 13 skills. Only Arabic has an L01 activity. Six subskills lack a primary activity link. Update the snapshot expectations deliberately when the catalogue changes.
- CELS-003 runs by opening CELS-003.html offline. Try an answer with and without help, skip and report an access barrier. Only incorrect or assisted answers can be added to the session error book. Restart keeps notes. Reload clears them. Downloads are unencrypted and contain only selected notes. Dates are suggestions. No reminders, database writes or mastery changes occur.
- CELS-004 generates CELS-004.json and CELS-004.canvas from the current audit. The 13 optional readiness nodes are local to this proposal. Four related practice links are excluded from prerequisite ordering. The recommendation function accepts the five diagnostic result labels and optional mastery judgements. The browser demo does not invoke the Python function. The Canvas export contains no learner records.

## Acceptance and remaining checks

The Python tests compare the checked-in graph and Canvas against regenerated data. The Node test simulates controls and covers 80 paths, including year rollover, export and removal. These checks cannot establish mobile or assistive technology usability.

With Python Playwright and its Chromium installed, run `python3 proposals/cels005/browser_acceptance.py`. CELS-006 runs the browser test in GitHub Actions alongside curriculum validation and regressions. The local environment lacked Chromium.

### Error log

[Run 1](https://github.com/jonesydotexe/cels/actions/runs/50575434090) detected horizontal overflow on the enlarged independent-answer heading at 320 CSS pixels. The narrow layout now scales the heading relative to learner text size and permits long words to wrap. The original width check also covers the introduction, first question and expanded error book.

 Check real touch and screen reader use, Think rendering and learner suitability before adoption. No learning outcomes have been validated.
