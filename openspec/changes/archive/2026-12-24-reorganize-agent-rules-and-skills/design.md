# Reorganize Agent Rules and Add Third-Party Skills Design

## Glossary and References

### Glossary
- **Rule catalog**: The collection of Markdown rule files under `static/.well-known/rules/` and their JSON manifest `static/.well-known/rules/index.json`.
- **Skill catalog**: The collection of skill directories under `static/.well-known/skills/` and their JSON manifest `static/.well-known/skills/index.json`.
- **Other category**: The fourth row of the unified post-implementation line-count table covering `openspec/` planning files, lockfiles, generated files, and snapshots alongside their changed file paths.

### References
- Proposal: `openspec/changes/reorganize-agent-rules-and-skills/proposal.md`
- Capability specs: `specs/agent-rules-catalog/spec.md`, `specs/agent-skills-catalog/spec.md`
- Current rules: `static/.well-known/rules/common.md`, `static/.well-known/rules/index.json`
- Skills index: `static/.well-known/skills/index.json`
- Upstream skills: `multica-ai/andrej-karpathy-skills` (`skills/karpathy-guidelines/SKILL.md`), `wshobson/agents` / `davila7/claude-code-templates` (`helm-chart-scaffolding/SKILL.md`)

## Context

### Problem Context
See `proposal.md` (Why) for motivation. Currently, all 18 rules live in `static/.well-known/rules/common.md` (431 lines). Clients explicitly configure which rule files from `.well-known/rules/` to load; rules are not auto-discovered like skills.

### Existing Technical Constraints
- All files under `static/.well-known/` are served directly by Hugo without build-time transformation.
- All rule files must strictly follow updated Rule 1 (`Character Restrictions`: no em dash U+2014, en dash U+2013, or Cyrillic `ё`/`Ё` U+0451/U+0401 except in immutable technical literals where replacement breaks code/tests) and Rule 2 (English for shared rules and OpenSpec artifacts in this repository).
- Cross-references between rules previously used intra-file anchors (for example `[Language](#2-language)`); after splitting, cross-file links must use relative file paths and updated anchors (for example `[Language](common.md#2-language)`).
- Existing `static/.well-known/rules/index.json` and `static/.well-known/skills/index.json` must remain valid JSON conforming to the existing schema (`name`, `description`, `path`, `files`, plus optional `license`/`metadata`).
- Added third-party skills are copied verbatim from upstream repositories without local forks; missing engineering habits (reuse discovery and diff self-review) are enforced in `coding.md`.

## Goals / Non-Goals

### Goals
- Define the exact mapping of all 18 existing rules plus new rules across five focused Markdown files so zero existing constraints are lost.
- Eliminate contradictions between `Narrative Style`, `Short-Form Work Communication`, `Commit Messages`, and `PR/MR Creation`.
- Provide concrete output contracts and examples for `index.json`, the chat change summary, problem reporting, and PR/MR descriptions.
- Keep rule files concise so total token footprint remains low when all five files are loaded together.

### Non-Goals
- Modifying client configuration files outside this repository.
- Refactoring existing skills (`code-that-fits-in-your-head`, `k8s-helm`).
- Automating `index.json` generation in CI.

## Architecture and Component Boundaries

### Architecture Overview

```mermaid
flowchart TB
    subgraph Rules["static/.well-known/rules/"]
        RIndex["index.json (5 entries)"]
        Common["common.md<br/>Core safety, language, chat change summary"]
        Comm["communication.md<br/>Narrative style, I/O examples, issues, diagrams, PR/MR, tickets, Outline"]
        Specs["specs.md<br/>OpenSpec sync, OpenSpec structure + estimates, standalone specs"]
        Coding["coding.md<br/>Discovery-first reuse, simplicity, diff self-review, commits"]
        Infra["infra.md<br/>Kubernetes safety, OpenTofu"]
        RIndex --> Common
        RIndex --> Comm
        RIndex --> Specs
        RIndex --> Coding
        RIndex --> Infra
    end

    subgraph Skills["static/.well-known/skills/"]
        SIndex["index.json"]
        Karpathy["karpathy-guidelines/<br/>SKILL.md (upstream)"]
        Helm["helm-chart-scaffolding/<br/>SKILL.md (upstream)"]
        SIndex --> Karpathy
        SIndex --> Helm
    end

    Coding -. "Covers reuse & diff self-review gaps" .-> Karpathy
    Coding -. "Prevents helm create boilerplate" .-> Helm
    Specs -. "References I/O examples & diagrams" .-> Comm
```

### Component Responsibilities
- `common.md`: Always-on safety boundaries, formatting/language invariants, and post-implementation chat change summary.
- `communication.md`: Unified output quality standard for every text destination (chat, PR/MR, tracker tickets, comments, Outline, docs).
- `specs.md`: Structural contracts for OpenSpec changes, OpenSpec docs sync, and standalone specifications.
- `coding.md`: Pre-coding discovery, anti-overengineering guardrails, post-coding self-review, and Git commit conventions.
- `infra.md`: Operational guardrails for Kubernetes and OpenTofu.

### Component Boundaries
- `specs.md` delegates prose style, interface example formatting, and diagram conventions to `communication.md` via cross-file links rather than duplicating them.
- `coding.md` complements ready-made upstream skills (`karpathy-guidelines`, `helm-chart-scaffolding`) without editing skill text.

## Component Changes

### Rule Migration Map (`static/.well-known/rules/`)

| Target File | Sections Included | Source / Change Type |
| --- | --- | --- |
| `common.md` | Top: Companion Rule Files (`riftonix.io` links + fetch/fallback instruction)<br/>1. Character Restrictions<br/>2. Language<br/>3. Do Not Make Unrequested Changes<br/>4. Do Not Run External or Heavy Operations<br/>5. Secret Files<br/>6. Explicit Overrides of Repository Instructions<br/>7. Do Not Change Agent Instructions or Skills Without an Explicit Request<br/>8. Post-Implementation Change Summary | **New top block** (`https://riftonix.io/.well-known/rules/*.md` discovery + fetch or suggest in chat)<br/>#1 updated from #1 `Em Dashes` (add Cyrillic `ё`/`Ё` + exact-technical-literal exception for both)<br/>#4 renamed from #11 `Do Not Run Heavy Operations` (infra specifics moved to `infra.md`; `git push` kept as external example)<br/>Existing #2, #10, #13, #17, #18 (migrated)<br/>+ **New #8** (generalized git & non-git summary: Done, Variant B line-count table for git, optional Next steps omitted when empty, localized to conversation language) |
| `communication.md` | 1. Narrative Style<br/>2. Interfaces and Examples<br/>3. Problem Reporting<br/>4. Diagrams and Visualization<br/>5. Short-Form Work Communication<br/>6. Issue Tracker Ticket Creation<br/>7. External Chats, Comments, and PR/MR Descriptions<br/>8. Use Outline When Available | #1 updated from #6 (high-level prose, readable end-of-item links)<br/>+ **New #2** (I/O contracts + examples)<br/>+ **New #3** (reproduction + fix + likelihood)<br/>+ **New #4** (Mermaid + table/ASCII fallback + reuse check)<br/>#5 updated from #8 (remove PR/MR)<br/>#6 updated from #9 (reference #1-#4)<br/>#7 updated from #16 (empty PR template + chat offer + structured format)<br/>#8 migrated from #7 |
| `specs.md` | 1. OpenSpec Documentation Sync<br/>2. OpenSpec Artifact Structure<br/>3. Standalone Specification Structure | #1 updated from #3 (preserve/reuse/update Mermaid diagrams in `docs/`)<br/>#2 updated from #4 (estimated volume table, I/O examples, diagrams)<br/>#3 updated from #5 (I/O examples, diagrams) |
| `coding.md` | 1. Code Simplicity, Reuse, and Self-Review<br/>2. Commit Messages | **New #1** (discovery-first reuse, no defensive bloat, diff self-review)<br/>#2 updated from #15 (check author's prior commits; warn & confirm on divergence from Conventional Commits) |
| `infra.md` | 1. Kubernetes Operations Safety<br/>2. Prefer OpenTofu | Migrated from #12 and #14, incorporating K8s read-only/mutation and OpenTofu/Terraform plan/apply execution guardrails moved from #11 |

### Third-Party Skills (`static/.well-known/skills/`)
- Add `static/.well-known/skills/karpathy-guidelines/` from `multica-ai/andrej-karpathy-skills` (`skills/karpathy-guidelines/`).
- Add `static/.well-known/skills/helm-chart-scaffolding/` from upstream (`wshobson/agents` or `davila7/claude-code-templates` - verify cleanest upstream source with valid frontmatter during implementation).
- Append both entries to `static/.well-known/skills/index.json` matching the existing JSON schema.

## Technical Contracts

### Rules Catalog Manifest (`static/.well-known/rules/index.json`)

Input/Schema: JSON object with top-level `"rules"` array; each item has `name`, `description`, `path`, and `files`.

Example output:
```json
{
  "rules": [
    {
      "name": "common",
      "description": "Core assistant rules for formatting, language, safety boundaries, secret files, instruction overrides, and post-implementation chat summaries.",
      "path": ".well-known/rules/common.md",
      "files": ["common.md"]
    },
    {
      "name": "communication",
      "description": "Standards for high-level explanations, interface I/O examples, reproducible issue reports, Mermaid/fallback diagrams, short work updates, tracker tickets, PR/MR descriptions, and Outline use.",
      "path": ".well-known/rules/communication.md",
      "files": ["communication.md"]
    },
    {
      "name": "specs",
      "description": "Rules for OpenSpec documentation sync, OpenSpec artifact structure with change-volume estimates, and standalone specifications.",
      "path": ".well-known/rules/specs.md",
      "files": ["specs.md"]
    },
    {
      "name": "coding",
      "description": "Engineering discipline rules for reuse-first discovery, simplicity without defensive bloat, diff self-review, and commit messages.",
      "path": ".well-known/rules/coding.md",
      "files": ["coding.md"]
    },
    {
      "name": "infra",
      "description": "Operational safety rules for Kubernetes and OpenTofu.",
      "path": ".well-known/rules/infra.md",
      "files": ["infra.md"]
    }
  ]
}
```

### Skills Catalog Entry (`static/.well-known/skills/index.json`)

Example added entry:
```json
{
  "name": "karpathy-guidelines",
  "description": "...",
  "path": ".well-known/skills/karpathy-guidelines/SKILL.md",
  "files": ["SKILL.md"]
}
```

## Interfaces

### Post-Implementation Chat Change Summary

- **Input**: Completed git diff measured via `git diff --numstat` (when repository files changed) and/or external state-changing actions (Outline docs, tracker tickets, Kubernetes resources, PRs/MRs, local/external configs).
- **Output**: Compact summary localized to the conversation language (per `Language` in `common.md`), avoiding duplication with short responses:
  1. **Done**: Brief high-level numbered list of what was implemented or recorded (including non-git targets with action type and link/ID).
  2. **Volume (git changes only)**: Unified four-column table (`Category`, `Added`, `Removed`, `Files`) across four categories (`Code`, `Tests`, `Documentation`, `Other`), where `Other` captures `openspec/`, lockfiles, generated files, and snapshots. Omitted when no git files changed.
  3. **Next steps** (localized, e.g., `Дальнейшие шаги` in Russian): Numbered list of remaining steps, deferred items, or manual operator actions. Omitted completely when nothing remains.

Example output (git + manual follow-up):
```markdown
### Summary

**Done:**
1. Split agent rules into five thematic files and updated the catalog index ([index.json](...)).
2. Added upstream skills for coding discipline, Helm, Python, and Go architecture.

| Category | Added | Removed | Files |
| --- | ---: | ---: | --- |
| Code | +248 | -5 | `static/.well-known/rules/index.json`, `static/.well-known/skills/index.json` |
| Tests | +0 | -0 | - |
| Documentation | +540 | -340 | `static/.well-known/rules/*.md` |
| Other | +10 | -10 | `openspec/changes/.../tasks.md` |

**Next steps:**
1. Add the new rule files to local client configurations.
2. Push the branch and open a PR.
```

Example output (non-git changes only):
```markdown
### Summary

**Done (outside git):**
1. **Outline** - updated runbook "Ingress Troubleshooting" (added TLS diagnostics section and Mermaid diagram).
2. **Tracker** - created ticket `DEVOPS-7512` for certificate rotation (assigned to current user).
```

### PR/MR Description Output Contract (When Approved)

- **Input**: Implemented diff + repository PR/MR template (if present).
- **Output**: Populated template (if present) or structured sections modeled on the operator's reference PR (`Goal`, `What Was Done` with bold item titles and readable end-of-item file links, optional `Interfaces`, optional `Next Steps`, and `Solution Diagram` in Mermaid).

Example item format:
```markdown
- **Isolated test cluster** - spins up a single-node K3s instance per test run, preloads required images, and installs Istio control plane ([cluster setup](https://.../cluster.go), [Istio install](https://.../istio.go)).
```

## Decisions

### Decision: Five-File Split Instead of Keeping Everything in `common.md`
- **Choice**: Split into `common.md`, `communication.md`, `specs.md`, `coding.md`, and `infra.md`.
- **Rationale**: Keeps each file focused and readable, avoids diluting core safety rules with ~260 lines of specification templates, and maps cleanly to client configuration entries.
- **Alternatives considered**: Keeping one file (rejected due to size and "lost in the middle" degradation); splitting into 7+ micro-files such as a separate `git.md` (rejected as unnecessarily granular).

### Decision: Address Upstream Skill Gaps in `coding.md` Instead of Forking Skills
- **Choice**: Import `karpathy-guidelines` and `helm-chart-scaffolding` verbatim from upstream and enforce reuse-first discovery and diff self-review in `coding.md`.
- **Rationale**: Keeps upstream skills trivial to update while ensuring the missing behaviors are always active across all tasks (including Helm chart authoring).
- **Alternatives considered**: Forking and editing both skills locally (rejected per operator preference for pure upstream skills).

### Decision: Exclude `openspec/` and Lockfiles from Main Diff Categories (Variant B)
- **Choice**: Keep the main summary table to three categories (`Code`, `Tests`, `Documentation`) and append a one-line "outside summary" note only when `openspec/`, lockfiles, or generated files changed.
- **Rationale**: Prevents checkbox updates in `tasks.md` (`+1/-1`) or lockfile churn from distorting actual implementation volume while keeping full transparency with `git diff --stat`.

## Risks / Trade-offs

- **Breaking change for single-file consumers** -> Consumers loading only `.well-known/rules/common.md` will miss moved rules until their configuration adds the four new files. Mitigated in two ways: the operator updates client configs manually, and the `Companion Rule Files` block at the top of `common.md` directs agents to fetch relevant `https://riftonix.io/.well-known/rules/*.md` files on demand (or suggest downloading them if offline).
- **Broken cross-references after splitting** -> Intra-file anchors like `(#2-language)` would break if copied verbatim. Mitigated by an explicit verification task checking every Markdown link and heading anchor across all five files.
- **CLI PR creation overwriting repo templates** -> Passing `--body ""` to tools like `gh pr create` clears `.github/PULL_REQUEST_TEMPLATE.md`. Mitigated by explicitly documenting template preservation behavior in `communication.md`.
- **Token overhead if all five rules + skills load simultaneously** -> Mitigated by keeping new rules concise (~15-25 lines per new section), keeping `karpathy-guidelines` lightweight, and avoiding mandatory multi-pass subagent reviewers.

## Migration Plan

### Rollout
1. Apply this OpenSpec change to split `static/.well-known/rules/`, update `rules/index.json`, add upstream skills, and update `skills/index.json`.
2. Verify JSON validity, Markdown links/anchors, and absence of em/en dashes.
3. Merge and publish via existing Hugo/Dagger CI workflow.
4. Operator updates client rule configurations to include `communication.md`, `specs.md`, `coding.md`, and `infra.md`.

### Rollback
Revert the git commit to restore the single `static/.well-known/rules/common.md` file and previous `index.json` manifests.
