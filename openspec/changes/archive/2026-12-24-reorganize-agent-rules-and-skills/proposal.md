# Reorganize Agent Rules and Add Third-Party Skills

## Why

### Initial Requirements and Drivers
All assistant rules currently live in a single 431-line file (`static/.well-known/rules/common.md`) that mixes core safety constraints, communication style, OpenSpec templates, Git conventions, and infrastructure operations. Expanding these rules to address recurring quality gaps in agent output would make a single file hard to maintain and degrade rule adherence.

### Current Solution
- `static/.well-known/rules/common.md` contains 18 rules in one file, referenced by a single entry in `static/.well-known/rules/index.json`.
- `static/.well-known/skills/` includes `code-that-fits-in-your-head` (a large multi-reference skill) and `k8s-helm` (focused on release operations via `kubectl-mcp-server` rather than chart authoring).

### Business Problems
- Agents generate verbose explanations mixed with raw code identifiers and file paths instead of clear high-level summaries with references grouped at the end of each point.
- Agents omit concrete input/output interface examples, architecture diagrams, and realistic reproduction/likelihood assessments when reporting issues.
- Agents over-engineer implementations with defensive bloat for unrealistic edge cases and fail to search for existing reusable code first.
- Changes lack planned volume estimates in specs and structured post-implementation change summaries in chat.
- PR/MR creation currently strips repository templates instead of preserving an empty template and offering to populate it.

## What Changes

### Goals
- Split `static/.well-known/rules/common.md` into five cohesive rule files (`common.md`, `communication.md`, `specs.md`, `coding.md`, `infra.md`), register all five in `static/.well-known/rules/index.json`, and add a top-of-file companion index in `common.md` linking to `https://riftonix.io/.well-known/rules/*.md` so agents can fetch missing rule files on demand.
- Generalize the `Em Dashes` rule into `Character Restrictions` covering both em/en dashes and Cyrillic `ё`/`Ё` (with an exception only for immutable technical strings where replacement would break code or tests).
- Standardize readable, high-level communication across chat, PR/MR descriptions, tracker tickets, comments, and documentation (structured explanations with end-of-item links, interface I/O examples, reproducible issue reports with likelihood, and Mermaid/fallback diagrams with reuse checks).
- Add planned change-volume estimates to OpenSpec artifacts and post-implementation change summaries to chat (three categories: Code, Tests, Documentation, plus a concise "outside summary" note for `openspec/` and lock/generated files when changed).
- Reinforce engineering discipline directly in rules (discovery-first code reuse, simplicity without speculative defensive bloat, fresh-eyes diff self-review) and align commit style with the author's prior commits when present.
- Update PR/MR creation rules to preserve an empty repository template by default, offer in chat to populate it, and use the structured narrative and diagram style when populated.
- Add upstream ready-made skills `karpathy-guidelines`, `helm-chart-scaffolding`, `python-project-structure`, `python-design-patterns`, `golang-project-layout`, and `golang-design-patterns` under `static/.well-known/skills/`, remove `code-that-fits-in-your-head` to avoid trigger conflicts and bloat, and update `static/.well-known/skills/index.json`.

### Scope
- Reorganizing and updating rule files under `static/.well-known/rules/` and `static/.well-known/rules/index.json`.
- Adding `karpathy-guidelines`, `helm-chart-scaffolding`, `python-project-structure`, `python-design-patterns`, `golang-project-layout`, and `golang-design-patterns`, removing `code-that-fits-in-your-head`, and updating `static/.well-known/skills/index.json`.

### Non-Goals
- Updating external client/editor configuration files that reference `.well-known/rules/` (handled manually by the operator).
- Forking or customizing the contents of the added third-party skills (gaps are addressed in `coding.md` rules instead).
- Removing unrelated existing skills such as `k8s-helm`.
- Adding `code-simplifier` (kept out of scope unless explicitly requested).

## Capabilities

### New Capabilities
- `agent-rules-catalog`: Defines the modular rule file structure, `index.json` catalog contract, communication and visualization standards, change-volume reporting, PR/MR creation behavior, commit style matching, and coding discipline rules published under `static/.well-known/rules/`.
- `agent-skills-catalog`: Defines the registration and packaging of third-party agent skills (`karpathy-guidelines`, `helm-chart-scaffolding`, `python-project-structure`, `python-design-patterns`, `golang-project-layout`, and `golang-design-patterns`) published under `static/.well-known/skills/` and `static/.well-known/skills/index.json`.

### Modified Capabilities
- None.

## Impact

### Users and Business Processes
- **BREAKING** for consumers that load only `.well-known/rules/common.md`: rules moved to `communication.md`, `specs.md`, `coding.md`, and `infra.md` should be added to client configurations (mitigated by companion links in `common.md` instructing agents to fetch or request missing files).
- Improves reviewability of agent responses, OpenSpec proposals, PR/MR descriptions, tickets, and generated code/Helm charts.

### Systems and Components
- `static/.well-known/rules/common.md` (reduced to core rules + chat change summary).
- New rule files: `static/.well-known/rules/communication.md`, `static/.well-known/rules/specs.md`, `static/.well-known/rules/coding.md`, `static/.well-known/rules/infra.md`.
- `static/.well-known/rules/index.json` (updated with five rule entries).
- `static/.well-known/skills/karpathy-guidelines/` and `static/.well-known/skills/helm-chart-scaffolding/` (new directories) plus `static/.well-known/skills/index.json`.

### Operational Impact
- Hugo static site build (`verify-site` / `render-site`) continues to serve `static/.well-known/**` as static assets without pipeline changes.
- Estimated implementation volume (excluding `openspec/` planning artifacts):

| Category | Added (est.) | Removed (est.) |
| --- | --- | --- |
| Code (indexes & skill assets) | ~+250 | ~-5 |
| Tests | ~+0 | ~-0 |
| Documentation (rule files) | ~+560 | ~-340 |

*Note: Exact added lines for upstream skill files depend on the fetched upstream `SKILL.md` and reference files.*
