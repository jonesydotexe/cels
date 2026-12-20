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

## Learner boundary

Results are temporary. Answers, skips and hints are never posted or added to the learner database, scheduled reviews, error history or mastery judgements. No timed tasks. The answer key is inspectable. The lesson is for low-stakes practice. Human review of wording, assistive technology and learning effectiveness remains open.
