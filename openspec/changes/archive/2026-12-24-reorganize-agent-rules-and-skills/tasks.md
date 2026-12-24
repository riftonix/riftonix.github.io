# Tasks

## 1. Split and Update Rule Files (`static/.well-known/rules/`)

*Estimated volume: Documentation ~+560 / -340, Code (`index.json`) ~+28 / -5.*

- [x] 1.1 Refactor `static/.well-known/rules/common.md` to add a top `Companion Rule Files` block linking to `https://riftonix.io/.well-known/rules/{communication,specs,coding,infra}.md` (and `index.json`) with fetch-first/chat-suggestion instructions, replace `Em Dashes` with `Character Restrictions` (prohibiting em/en dashes and Cyrillic `ё`/`Ё` except in immutable technical literals), retain the remaining six core rules (`Language`, `Do Not Make Unrequested Changes`, `Do Not Run External or Heavy Operations`, `Secret Files`, `Explicit Overrides of Repository Instructions`, `Do Not Change Agent Instructions or Skills Without an Explicit Request`), add section 8 (`Post-Implementation Change Summary` covering localized `Done`, Variant B git line-count table with `Outside summary` note, non-git target listing, and optional `Next steps` omitted when nothing remains), update internal cross-references, and verify all headings, anchors, URLs, and character restrictions.
- [x] 1.2 Create `static/.well-known/rules/communication.md` containing updated `Narrative Style` (high-level prose with human-readable end-of-item links), new `Interfaces and Examples`, new `Problem Reporting` (reproduction, corrected example, likelihood), new `Diagrams and Visualization` (Mermaid, table/ASCII fallback, reuse check), updated `Short-Form Work Communication` (without PR/MR), updated `Issue Tracker Ticket Creation`, updated `External Chats, Comments, and PR/MR Descriptions` (preserve empty PR/MR template, offer in chat to fill, structured format per reference PR), and migrated `Use Outline When Available`, then verify links and absence of em/en dashes.
- [x] 1.3 Create `static/.well-known/rules/specs.md` containing updated `OpenSpec Documentation Sync` (diagram preservation/reuse), updated `OpenSpec Artifact Structure` (estimated change volume, mandatory interface examples, diagrams), and updated `Standalone Specification Structure` (interface examples, diagrams), then verify all cross-file links to `common.md` and `communication.md` and absence of em/en dashes.
- [x] 1.4 Create `static/.well-known/rules/coding.md` containing new `Code Simplicity, Reuse, and Self-Review` (discovery-first reuse, no defensive bloat, diff self-review) and updated `Commit Messages` (match author's prior commit style; warn and confirm in chat on divergence from Conventional Commits), then verify links and absence of em/en dashes.
- [x] 1.5 Create `static/.well-known/rules/infra.md` migrating `Kubernetes Operations Safety` and `Prefer OpenTofu`, and verify links and absence of em/en dashes.
- [x] 1.6 Update `static/.well-known/rules/index.json` to register all five rule files (`common`, `communication`, `specs`, `coding`, `infra`) and verify valid JSON and that every `path` and `files` entry resolves to an existing file on disk.

## 2. Add Upstream Third-Party Skills (`static/.well-known/skills/`)

*Estimated volume: Code (skill files & `index.json`) ~+220 / -0.*

- [x] 2.1 Fetch verbatim upstream `karpathy-guidelines` skill files from `multica-ai/andrej-karpathy-skills` into `static/.well-known/skills/karpathy-guidelines/` and verify `SKILL.md` frontmatter and file completeness.
- [x] 2.2 Fetch verbatim upstream `helm-chart-scaffolding` skill files from the selected upstream repository (`wshobson/agents` or `davila7/claude-code-templates`) into `static/.well-known/skills/helm-chart-scaffolding/` and verify `SKILL.md` frontmatter and file completeness.
- [x] 2.3 Fetch verbatim upstream `python-project-structure` and `python-design-patterns` (`wshobson/agents`) plus `golang-project-layout` and `golang-design-patterns` (`samber/cc-skills-golang`) into `static/.well-known/skills/`, remove `static/.well-known/skills/code-that-fits-in-your-head/` and its catalog entry, register all six new skills in `static/.well-known/skills/index.json`, and verify JSON validity and that every indexed `path` and `files` item resolves to an existing file.

## 3. Cross-Catalog Verification

- [x] 3.1 Run automated checks across `static/.well-known/rules/` and `static/.well-known/skills/` verifying: zero unintended em/en dashes or Cyrillic `ё`/`Ё` in all five rule files (allowing only explicit Unicode/character examples inside `Character Restrictions`), valid `https://riftonix.io/.well-known/rules/*.md` companion URLs matching `rules/index.json`, zero broken relative Markdown links/anchors across rule files, valid JSON in both `index.json` manifests, and 100% parity with all 18 original rules from `common.md`.

## Workflow follow-up

- Archive the change after implementation and review are complete.
- Operator manually updates external client configurations to load the new rule files.
