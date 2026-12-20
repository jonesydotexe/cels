# CELS-021 · General alpha readiness

20 December 2026 · Target 31 May 2027 · Proposed gates for the local study client

**Decision — continue internal testing.** The integrated learner journey is suitable for synthetic exercises. Public alpha readiness remains unverified. This review covers draft PR 1 at fba0653aed1a0160a2e52751fb294aa90bc7dec1 plus the changes described below. The public demo and local client have different capabilities. A successful Pages preview cannot establish readiness of the local learning system.

## Scope and evidence

| Area | Verified in source or automated tests | Limitation |
|---|---|---|
| Architecture | 8 domains, 12 levels, 6 mastery states, 5 pathways, 96 project activities. MAIN high priorities remain ROSE, Domestic Energy Laboratory, error book and anthro.software. | HFIL and proposed material remain separate. |
| General | 18 units across literacy, numeracy and reasoning at L01–L06. Each has one diagnostic, two alternatives and one self-check. | Five skill IDs cover these units. All six literacy units share one ID, as do all six reasoning units. The General bank has no L07–L12 units. |
| Adaptation | Due work, repeated support, optional prerequisites and session diagnostics inform suggestions. Saved retention checks cycle between A and B. | Repeated questions can test recall of the answer. Unsaved exposure disappears on reload. Two correct answers cannot establish transfer or M5. |
| Vocabulary and graph | Eight English roots through U8 matched the pinned Phase 4 projection byte for byte. Think export has 26 nodes and 17 links. | Original ROSE CSV not independently checked. No live Think sync. The graph represents 13 skills and 13 readiness nodes, not individual unit progression. |
| Privacy and recovery | Local loopback client, per-result consent for General, separate retention stream, profile isolation and validated restore to a new alias. | Local profiles and exports are unencrypted. Separate aliases do not protect against someone with access to the same OS account. |
| Accessibility | Chromium keyboard, axe, responsive layout and emulated touch checks. | Manual screen-reader, real zoom, contrast and physical device checks remain open. See [accessibility review](cels005/ACCESSIBILITY.md). |

## Findings from the integrated journey

1. **Deletion scope.** Reproduced with a synthetic profile by saving a failed lit-01 diagnostic and a separate A result, then removing the diagnostic. Retention remained due despite wording implying all results would disappear. This revision clarifies the confirmation, preserves both deletion controls and adds a regression for independent consent. Backups remain separate copies.
2. **Recovery coverage.** The browser fixture previously exercised v3 only. This revision keeps v3 and adds a mixed v4 profile with retention, General, ROSE, foundation, attempts and judgements. Both must match the source after restoration.
3. **First visit and return.** A new profile has no direct General link on Today until a General result exists. Review links go to a catalogue, so the learner must locate the item again. The local client requires Python and a profile launch. A public distribution route remains undecided.
4. **Evidence quality.** The current items sample objectives. For example, the two alternatives for comparing plans reuse the same break-even structure. Add a different context with a constructed response and rubric before making transfer claims. Review the potentially ambiguous “guest member” example in rea-06.

## Proposed acceptance gates

These thresholds are planning proposals. They do not amend levels, award qualifications or establish WCAG conformance.

| Target | Pass condition | Evidence required |
|---|---|---|
| 31 January 2027 | A fresh profile can reach General in one activation from Today. Each due link identifies the matching unit and review type. | Keyboard and narrow-screen browser tests for fresh, saved and retention-only profiles. |
| 28 February | Review all 54 keyed items and 18 practice rubrics for accuracy, ambiguity, accessibility and objective fit. Resolve every critical finding. | Dated educator review by unit. Record proposed scope explicitly as L01–L06 unless expanded. |
| 31 March | Each strand has at least one unfamiliar constructed transfer task with a rubric. No automatic promotion from choice scores. | Three reviewed tasks and negative judgement tests. |
| 30 April | Complete first use, skip, assisted attempt, due review, deletion and recovery with keyboard, desktop screen reader and mobile screen reader. Zero blocking failures. | Manual results per device and browser, including 200% and 400% zoom where supported. Resolve or document all axe incomplete findings. Physical testing remains deferred until authorised. |
| 15 May | At least four of five consenting pilot learners complete the first check, locate feedback and return to a due item without coaching. All five can identify what is saved and how to remove it. | Anonymous task counts and observed barriers only. No real learner files in CI. This is a usability screen, not evidence of learning gains. |
| 31 May | Document a supported install or access route. Verify on a clean environment. All gates above reviewed, zero unresolved data-loss, privacy or access blockers, all required checks green on the candidate revision. | Release decision with exact revision, test links, outstanding limitations and recovery instructions. Separate authorisation for release. |

## Next independently testable 20-minute units

- CELS-022 · Add the direct General entry point and verify first-use navigation without writes.
- CELS-023 · Route General and retention reviews to the requested unit. Verify stale links fall back safely.
- CELS-024 · Review the six reasoning units for ambiguous premises and add a structured educator checklist.

Reproduce from the checkout root with Python 3.11 and Node 22.

```sh
python -B validate.py
python -B -m unittest discover
node proposals/cels005/test.cjs
```

Use the existing CELS validation workflow for Chromium, mobile emulation and axe. Record the exact run against the reviewed revision before relying on its results.
