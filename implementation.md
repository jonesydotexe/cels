# Implementation report · 16 December 2026

## Evidence and authority

- The assignment and CommonWorks instructions establish eight domains, twelve levels, six states, five pathways, single subject ownership, project-based learning, digital-first practice, adaptive review and the separate dormant HFIL fork.
- CommonWorks DEV documentation 0.1.0-dev.1 supplied the restored MAIN portfolio through its manifest and decisions. The roadmap informed proposed acceptance tasks. MAIN describes portfolio authority only.
- The 3 December learning instructions supplied the mastery names, evidence and inactivity rules. The 13 December learning cycle and 16 December operations excerpts supplied the proposed stage table, route names and discipline allocations. The later eight-domain scheme supersedes the earlier combined Home/General grouping here.
- Prior discussions were available as excerpts. The 32 discipline placements are recovered proposals. The 37 subject entries form a provisional working catalogue. A complete approved subject list was unavailable. Evidence examples, route guidance, ID conventions, transition rules and scheduling defaults remain DEV proposals.

## Scope and verification

The starting commit 143dec6 contained the Unlicense and a language-focused README. The licence is retained. The new overview describes CELS. No research study, learner database, user interface, accreditation or external integration is implemented.

Local Python 3.12 validation and four unittest methods passed. Tests exercise malformed data, references, priority protection, review transitions and daily selection. Reproduce with the commands in the overview. Checks enforce structural integrity and selected policy invariants. They cannot detect every synonym, verify learning outcomes or establish educational equivalence. POSIX execution has not been independently tested.

Before adoption, reconcile the subject catalogue with an approved source, review stage and pathway terminology, and trial the assessment criteria with synthetic cases. Explicit approval is required for any merge.

## DEV revision 2

The [curriculum audit](registry/audit.md) adds a coverage report and a fifth test method. The initial four-test result above applies to revision 1. The updated suite passed locally with five methods. Subject ownership and portfolio data are unchanged.

## DEV revision 3

The proposed [five-tier hierarchy](registry/hierarchy.md) covers all registered subjects with example tasks. Six test methods passed locally. The data is a starting sample. Most subjects have only one skill. No learning outcome or project coverage increase is claimed.

## DEV revision 4

The four high-priority projects each have six proposed activities spanning L01–L06. Together they target 17 distinct subjects across 18 project-subject links because programming is shared. Eight tests passed locally, including hierarchy alignment and scheduler replay. The content is a sample. L07–L12 and the other four projects have no activity rows yet. Criteria require human review. No learner results are recorded.

## DEV revision 5

Defence and Food retain medium priority. Medics and Care retain low priority. Each now has six activities. The 48 tasks cover L01–L06 across eight projects. All are proposed examples. The walking log, stock ledger, reference sequences and service directory scenarios use classroom data. For delayed recall, keep the reference out of sight during reconstruction and record any help separately. No learner results or external provider checks are claimed. L07–L12 remain unpopulated in the activity registry.

## DEV revision 6 · 18 December 2026

Each project now includes evaluation, synthesis, investigation, specialist work, hypothesis formulation and an original research brief. All 96 prompts are DEV proposals. The 37 registered subjects each have an activity. This checks reach within the provisional catalogue only. Task difficulty, qualification mapping and educational effectiveness remain unverified. No L12 research has been conducted here.

## DEV revision 7 · 18 December 2026

The offline CLI uses the existing interval function and a subject queue that groups due activities. Six learner tests cover persistence, isolation, limits, schedule changes, delayed judgement, interactive input and rollback. The session uses local calendar dates. It assumes stable registry IDs and one person operating each profile. There is no migration tool for renamed activities. The program records self-reports and cannot verify independent work or research claims.

## DEV revision 8 · 18 December 2026

The optional browser interface reuses the CLI database and scheduling functions. The server serves three fixed assets and checks the host, origin and a per-launch session token for API calls. It binds only to IPv4 loopback. Local browser users with the link can access the selected profile.

Nineteen automated tests passed locally. Additional Edge checks exercised keyboard-only submission, mouse navigation, judgement recording and touch submission at 360 CSS pixels. Touch was emulated. Physical devices, screen readers and other browser engines remain unverified. The browser checks used temporary synthetic data and are separate from the Python suite.
