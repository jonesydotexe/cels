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
