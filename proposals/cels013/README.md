# CELS-013 · ROSE English practice

From the local study server open Foundations & reviews → ROSE English · U1–U8. Select recognition or retrieval at U1, U2, U4 or U8. The cumulative stage limits the target set. Instructional English and examples are unrestricted. Recognition tests one use in context. Retrieval accepts case and surrounding whitespace differences, preserving canonical lowercase i. These prompts are proposed teaching materials. No experimental grammar, extension records or candidate rankings enter the lesson.

## Provenance

The eight records in roots.json are an offline projection from AnthroSoftware-Phase4.zip, core/lexical/service.mjs, using forCELS. The package identifies rose_u_512_ordered.csv as the source. This unit checked the packaged registry, without independently verifying the original CSV. The illustrative public demo is not a source. No live service dependency or cross-repository checkout is required.

To check the projection from the repository root with the trusted Phase 4 archive extracted separately, run the following commands. The projector verifies the four pinned modules, checks all ten stage sizes and tests that a local extension cannot enter the default stage search.

```sh
node proposals/cels013/project.mjs /path/to/phase4/core/lexical > /tmp/cels-roots.json
cmp /tmp/cels-roots.json proposals/cels013/roots.json
python3 -B -m unittest -v proposals.cels013.test_rose
```

A source change requires deliberate review of pins, IDs, stages and examples. CI checks the projection and browser behaviour without access to the separate archive.

## CELS-014 · Optional history

Choose a stage and mode or use a suggested root within the selected stage. Suggestions favour the oldest due date, then failed and assisted attempts on ties, then canonical rank. Failed reviews lead to recognition, other due reviews to retrieval. Once due work is clear, suggestions introduce the first unseen root. All stages stay available.

Use **Save ROSE result** to record a single assessed outcome. Skips, access barriers, typed answers and selected options remain unsaved. The profile stores the canonical ID, date, mode, outcome, interval stage and due date. Both modes share a schedule. The first review is tomorrow. Independent reviews advance, hints move back one stage and failures reset to one day. The intervals are 1, 3, 7, 14, 30, 60 and 120 days. Early practice never moves a date. Refresh after midnight or a conflicting save.

The ROSE error book reconstructs corrections from the approved root and proposed example. Removal clears all history for that root in the active profile after confirmation. It does not change backups or mastery. Aliases use separate unencrypted databases. Backups with the ROSE table use v3. Previous v1 and v2 files remain supported. These are optional learning aids with inspectable answer keys. Human validation remains pending.
