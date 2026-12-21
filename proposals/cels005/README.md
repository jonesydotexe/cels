# CELS-005 · General foundations

Review candidate only. Nothing here changes the adopted level ladder, mastery states, project priorities, HFIL status, ROSE records or mastery judgements.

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
- CELS-004 generates CELS-004.json and CELS-004.canvas from the current audit. The 13 optional readiness nodes are local to this proposal. Four related practice links are excluded from prerequisite ordering. The recommendation function accepts the five diagnostic result labels and optional mastery judgements. The standalone file stays session-only. Study mode uses the Python recommender. The Canvas export contains no learner records.

## Acceptance and remaining checks

The Python tests compare the checked-in graph and Canvas against regenerated data. The Node test simulates controls and covers 80 paths, including year rollover, export and removal. These checks cannot establish mobile or assistive technology usability.

With Python Playwright and its Chromium installed, run `python3 proposals/cels005/browser_acceptance.py`. CELS-006 runs the browser test in GitHub Actions alongside curriculum validation and regressions. The local environment lacked Chromium.

### Error log

[Run 1](https://github.com/jonesydotexe/cels/actions/runs/50575434090) detected horizontal overflow on the enlarged independent-answer heading at 320 CSS pixels. The narrow layout now scales the heading relative to learner text size and permits long words to wrap. The original width check also covers the introduction, first question and expanded error book.

 Check real touch and screen reader use, Think rendering and learner suitability before adoption. No learning outcomes have been validated.

## CELS-007 · Integrated mode

Run `python3 -B study.py --profile demo` and follow **Foundations & reviews**. The server issues advice for every supported outcome up front. Until you explicitly save, the selected outcome remains in the browser. Skip and access barriers never change dates. Saving sends the outcome to the local process only. An optional foundation_cards table in the active profile stores skill, stage and due date only. It does not write attempts or judgements. The separate error book remains temporary with opt-in JSON export.

First save schedules tomorrow. Due cards appear on the Foundations screen. Each update needs a fresh save. The existing scheduler advances independent answers, backs up assisted answers and resets failures. Unanswered cards remain due. Remove a card to stop its reviews. Reopen the screen after midnight. Foundation practice has its own queue, separate from the main subject planner.

Aliases separate local files, with no encryption or user authentication. Use a trusted device, a separate OS account on shared computers and one private session per profile. Stop the server after use. Test the integration with `python3 -B -m proposals.cels005.browser_reviews` after installing Playwright Chromium.

## CELS-008 · Local learner backup and recovery

Use Python 3.11+ from the repository root. Close study sessions first. Replace the example aliases and choose a private output path outside this checkout and the profile directory.

```sh
python3 -B learner_backup.py export "$HOME/cels-backup.json" --profile demo
python3 -B learner_backup.py check "$HOME/cels-backup.json"
python3 -B learner_backup.py restore "$HOME/cels-backup.json" --new-profile recovered
python3 -B study.py --profile recovered
```

Check the recovered attempts, judgements and review dates before relying on the new profile. Keep the original until recovery has been verified. Restore always creates a new profile. No operation merges, switches or replaces existing profiles. For damaged storage, keep the damaged database separate and restore the last known good export. The tool does not repair broken SQLite files.

The v1 UTF-8 JSON archive includes persistent attempts, responses, corrections, evidence, mastery judgements and saved foundation reviews. It omits the profile alias, browser session, tokens and temporary notes. Free text can identify you. This is plaintext. Keep it outside Git and use private encrypted storage for transport. SHA-256 detects accidental damage only. Trust the source before importing. Validation checks structure and consistency, not the truth of learner evidence.

The check command reads at most 32 MiB plus one byte and reports only record counts. Use the same curriculum revision and interval settings for recovery. Unknown versions, incompatible tasks and invalid schedules are rejected. Restore builds a temporary database, checks SQLite integrity and compares the records before publication. The destination filesystem must support hard links. On failure keep the original and try a new path or alias. Run the synthetic recovery suite with `python3 -B -m unittest -v test_learner_backup`.

## CELS-009 · Browser backup and recovery

Run the local study server and open **Backup and recovery** below the study area. Check the active alias. Confirm the unencrypted export before downloading. The browser chooses the download location. Move the file to private storage.

Choose a trusted v1 backup, enter an unused alias and select **Validate and preview**. The local server checks the archive without staging it on disk. The preview shows counts only. Check the destination and confirm creation. Cancelling clears the form. Changing the alias or file requires a fresh preview. A server session keeps one short-lived preview ticket, bound to the file digest and destination. An attempted restore consumes it. After ten minutes, preview again. Restore repeats validation before creating a new profile. It never switches the active session.

Test with `python3 -B browser_backup.py` after installing Playwright and Chromium. This exercises the actual loopback server at emulated mobile sizes with synthetic data. Physical devices and screen readers require separate checks.
