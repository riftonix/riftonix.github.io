# Agent Rules Catalog Delta Specification

## Purpose

Defines the modular organization, catalog index contract, and behavioral standards for published AI assistant rules served from `static/.well-known/rules/`.

## ADDED Requirements

### Requirement: Modular rule file organization and catalog index
The repository SHALL publish assistant rules under `static/.well-known/rules/` split across five thematic files: `common.md`, `communication.md`, `specs.md`, `coding.md`, and `infra.md`. The catalog index `static/.well-known/rules/index.json` SHALL register every published rule file with a unique `name`, a clear `description`, a relative `path` under `.well-known/rules/`, and a `files` list matching the published Markdown file.

#### Scenario: All five rule files are indexed
- **GIVEN** the published rules directory `static/.well-known/rules/`
- **WHEN** a consumer reads `static/.well-known/rules/index.json`
- **THEN** the `rules` array contains entries for `common`, `communication`, `specs`, `coding`, and `infra`
- **AND** every entry's `path` resolves to an existing Markdown file in `static/.well-known/rules/`

#### Scenario: Existing rules are preserved without silent loss
- **GIVEN** the 18 existing rules previously consolidated in `static/.well-known/rules/common.md`
- **WHEN** the rules are split across the five thematic files
- **THEN** every existing rule is present in its designated target file with cross-file links updated to point to the correct file and anchor

### Requirement: Core rules in common.md
`static/.well-known/rules/common.md` SHALL contain the universal baseline rules: Character Restrictions, Language, Do Not Make Unrequested Changes, Do Not Run External or Heavy Operations, Secret Files, Explicit Overrides of Repository Instructions, and Do Not Change Agent Instructions or Skills Without an Explicit Request.

#### Scenario: Core rules remain active in common.md
- **GIVEN** the split rules directory `static/.well-known/rules/`
- **WHEN** a consumer reads `static/.well-known/rules/common.md`
- **THEN** all seven baseline safety, character, and language rules are present with valid anchors

### Requirement: Companion rule discovery links in common.md
`static/.well-known/rules/common.md` SHALL include a top section listing the public `https://riftonix.io/.well-known/rules/` URLs and concise scopes for `communication.md`, `specs.md`, `coding.md`, and `infra.md` (plus `index.json`). It SHALL instruct agents that when a companion file is relevant and not loaded in context, they try to fetch it directly if network access is available, or suggest in chat that the user download or attach it.

#### Scenario: Agent can fetch missing companion rule
- **GIVEN** an agent has only `common.md` loaded and handles a Kubernetes or OpenSpec task
- **WHEN** the agent reads the companion rule links at the top of `common.md` and has network/fetch access
- **THEN** the agent attempts to fetch the relevant `https://riftonix.io/.well-known/rules/<name>.md` file before proceeding

#### Scenario: Network access is unavailable for companion rule
- **GIVEN** an agent has only `common.md` loaded and cannot fetch external URLs
- **WHEN** a companion rule file is relevant to the task
- **THEN** the agent informs the user in chat and suggests downloading or attaching the needed rule file

### Requirement: Character restrictions for dashes and Cyrillic yo
`Character Restrictions` in `static/.well-known/rules/common.md` SHALL replace `Em Dashes` and prohibit both em/en dashes (`U+2014`, `U+2013`; use ASCII `-`) and Cyrillic `ё`/`Ё` (`U+0451`, `U+0401`; use `е`/`Е`) across all generated text. Both restrictions SHALL allow an exception only for immutable exact technical literals (paths, identifiers, data keys, or literal test/search strings) where replacement would break code or tests.

#### Scenario: Normal prose and Russian text output
- **GIVEN** an agent writes prose, documentation, or chat replies in Russian or English
- **WHEN** the output is generated
- **THEN** the output contains no em dashes, no en dashes, and no Cyrillic `ё`/`Ё`

#### Scenario: Immutable technical string requires exact character
- **GIVEN** a codebase or test contains an exact file path, identifier, or literal match string containing an em/en dash or Cyrillic `ё`/`Ё`
- **WHEN** replacing that character would break execution or test assertions
- **THEN** the agent preserves the exact character only inside that technical literal while still avoiding prohibited characters in surrounding text

### Requirement: Post-implementation change summary in chat
`static/.well-known/rules/common.md` SHALL require a concise, localized post-change summary in chat after any implementation or state-changing work (git or non-git). It SHALL use numbered lists for `Done` and optional `Next steps` (omitted when empty), and for git changes include a unified four-column table (`Category`, `Added`, `Removed`, `Files`) across `Code`, `Tests`, `Documentation`, and `Other`.

#### Scenario: Git change summary after implementation
- **GIVEN** an agent completes implementation changes in a git repository (with or without OpenSpec)
- **WHEN** the agent presents the result in chat
- **THEN** the summary includes a numbered high-level list of what was done and a four-column line-count table (`Category`, `Added`, `Removed`, `Files`) across `Code`, `Tests`, `Documentation`, and `Other`, measured from diff tooling such as `git diff --numstat`
- **AND** `openspec/` files, lockfiles, and generated artifacts are reported in the `Other` row with their file paths
- **AND** headings, column headers, and category labels are rendered in the language of the conversation per `Language`

#### Scenario: Non-git-only change summary
- **GIVEN** an agent completes changes solely outside git (such as Outline documents, tracker tickets, Kubernetes resources, or external configs)
- **WHEN** the agent presents the result in chat
- **THEN** the agent omits the line-count table and instead lists each affected external target in the numbered `Done` list with its action type (`created`, `updated`, `deleted`), scope, and link or identifier

#### Scenario: Optional Next steps section
- **GIVEN** an agent presents a post-change summary in chat
- **WHEN** remaining plan steps, deferred items, or manual operator actions exist
- **THEN** the summary includes a localized numbered `Next steps` list (for example, `Дальнейшие шаги` in Russian)
- **WHEN** no follow-up or manual actions remain
- **THEN** the `Next steps` section is omitted completely

#### Scenario: Step-by-step vs batch OpenSpec reporting
- **GIVEN** an agent implements an OpenSpec change
- **WHEN** tasks are executed step by step
- **THEN** the agent reports the change summary after each step
- **WHEN** all tasks are executed in one pass
- **THEN** the agent may report a single combined summary at the end

### Requirement: Structured high-level communication and end-of-item evidence
`static/.well-known/rules/communication.md` SHALL require clear, high-level explanations across all agent text outputs (chat, PR/MR descriptions, tracker tickets, comments, Outline documents, and repository documentation), avoiding raw internal code identifiers, YAML keys, and file paths scattered through narrative prose except when they are part of an external interface contract. Supporting code links and evidence SHALL be grouped at the end of each item using human-readable link labels.

#### Scenario: Explaining a behavior change or incident
- **GIVEN** an agent writes an explanation in chat, a PR/MR, or a ticket
- **WHEN** the explanation describes behavior across multiple files or config keys
- **THEN** the body of each point describes the behavior and outcome at a high level
- **AND** links to specific files, lines, or symbols appear at the end of that point with readable anchor text

### Requirement: Explicit input and output interfaces with examples
`static/.well-known/rules/communication.md` and `static/.well-known/rules/specs.md` SHALL require explicit input and output interface definitions with at least one concrete example whenever a change introduces or modifies an external or public interface (such as a CLI, API, configuration/values schema, or public function). High-level external interfaces SHALL be documented in full with examples; internal implementation changes SHALL be summarized briefly.

#### Scenario: CLI or function contract change
- **GIVEN** a task or specification adds or modifies a CLI option or public function
- **WHEN** the agent documents the design in a specification or explains the change in chat or PR/MR
- **THEN** the text states the inputs, outputs, and at least one concrete usage/output example
- **AND** internal helper changes are summarized concisely without dumping full internal code

#### Scenario: Purely internal refactoring
- **GIVEN** a task changes internal implementation without altering external contracts
- **WHEN** the agent reports the change
- **THEN** the agent states that external interfaces are unchanged and briefly summarizes the internal change

### Requirement: Reproducible issue and review reporting with likelihood assessment
`static/.well-known/rules/communication.md` SHALL require every reported problem (in code reviews, audits, investigations, tickets, or comments) to include a concrete reproduction example (such as an erroneous configuration or failing input), a corrected example side by side when applicable, an explicit assessment of operational likelihood and fix pragmatism, and supporting code references at the end of the item.

#### Scenario: Reporting a configuration or logic defect in review
- **GIVEN** an agent identifies a potential bug during code review or analysis
- **WHEN** the agent reports the finding
- **THEN** the finding includes a high-level description, a concrete failing input or bad configuration, the corrected form (if applicable), an explicit likelihood rating (high/realistic, medium/edge case, or low/theoretical with fix-cost judgment), and evidence links at the end

### Requirement: Diagrams with reuse check and non-Mermaid fallback
`static/.well-known/rules/communication.md` and `static/.well-known/rules/specs.md` SHALL require visual diagrams when explaining architecture, data flows, component interactions, state transitions, or multi-step sequences. Agents SHALL prefer Mermaid where supported, provide a Markdown table or ASCII diagram as a fallback where Mermaid is unsupported, and check for existing diagrams before creating new ones so existing diagrams are referenced or updated rather than duplicated.

#### Scenario: Diagram already exists in documentation
- **GIVEN** a repository or Outline workspace already contains a relevant Mermaid diagram
- **WHEN** an agent writes a specification, PR description, or documentation update covering the same flow
- **THEN** the agent references the existing diagram instead of generating a duplicate, or updates the existing diagram if the change alters that flow

#### Scenario: Platform does not support Mermaid
- **GIVEN** an output target that does not render Mermaid
- **WHEN** an agent visualizes a flow, mapping, or topology
- **THEN** the agent renders either a Markdown table or an ASCII diagram, choosing whichever is clearer for the structure being shown

### Requirement: Pull request and merge request creation and description workflow
`static/.well-known/rules/communication.md` SHALL require PR/MR creation to preserve an empty repository template by default (or leave the body empty if none exists) and offer in chat to populate it. When approved, descriptions SHALL follow the repository template or the structured PR format (`Goal`, `What Was Done`, optional `Interfaces`/`Next Steps`, `Solution Diagram`) rather than `Short-Form Work Communication`.

#### Scenario: Creating a PR in a repository with a PR template
- **GIVEN** a repository containing a PR/MR template such as `.github/PULL_REQUEST_TEMPLATE.md` or `.gitlab/merge_request_templates/Default.md`
- **WHEN** the user asks to create a PR/MR without requesting a filled description
- **THEN** the agent creates the PR/MR preserving the unfilled template body rather than overwriting it with an empty string or auto-generated summary
- **AND** the agent offers in chat to populate the description

#### Scenario: Populating a PR/MR description after approval
- **GIVEN** the user asks or agrees to populate a PR/MR description
- **WHEN** the agent writes the description
- **THEN** each item uses a bold summary title, high-level explanation, and human-readable file links at the end of the item
- **AND** a Mermaid solution diagram is included when architecture or data flows are involved

### Requirement: OpenSpec planned change-volume estimates and documentation diagram preservation
`static/.well-known/rules/specs.md` SHALL extend `OpenSpec Artifact Structure` to include estimated line-count changes by category (Code, Tests, Documentation) before implementation, mandatory input/output interface examples in contract/interface sections, and architecture/flow diagrams. `OpenSpec Documentation Sync` SHALL preserve, reference, or update Mermaid diagrams in `docs/` when supported.

#### Scenario: Drafting an OpenSpec change with code and interface updates
- **GIVEN** an agent drafts an OpenSpec `spec-driven` change
- **WHEN** the agent creates `proposal.md` and `design.md`
- **THEN** the planning artifacts include an estimated change-volume table (Code, Tests, Documentation) clearly marked as estimates, concrete input/output examples for changed interfaces, and a Mermaid diagram where system structure or flows are affected

### Requirement: Coding discipline for simplicity, reuse, and self-review
`static/.well-known/rules/coding.md` SHALL enforce three engineering practices: discovery-first reuse search across the repository and existing dependencies before writing new code, minimal implementation without speculative abstractions or defensive bloat, and a fresh-eyes self-review of the diff before replying. It SHALL also direct agents to load `karpathy-guidelines` and matching stack skills (Helm, Python, Go) only when writing or modifying code/charts in that scope.

#### Scenario: Implementing a new helper or Helm template
- **GIVEN** a coding or chart authoring task
- **WHEN** the agent plans and writes the implementation
- **THEN** the agent searches existing code, utilities, and sibling charts/templates for reusable patterns before writing new code
- **AND** the agent reviews its own diff before answering to remove redundant logic, dead branches, and unrequested boilerplate

### Requirement: Author-aligned commit message style
`Commit Messages` in `static/.well-known/rules/coding.md` SHALL instruct the agent to check the author's previous commits in the current branch or repository and match their style. When that style diverges from Conventional Commits, the agent SHALL warn the user in chat and require explicit confirmation before deviating from Conventional Commits.

#### Scenario: Author's previous commits follow a non-Conventional style
- **GIVEN** a repository or branch where the user's prior commits do not use Conventional Commits
- **WHEN** the agent prepares to write a commit message
- **THEN** the agent warns the user in chat about the discrepancy with Conventional Commits and requests explicit confirmation before using the alternative style
