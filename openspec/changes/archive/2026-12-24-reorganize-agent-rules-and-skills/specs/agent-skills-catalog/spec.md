# Agent Skills Catalog Delta Specification

## Purpose

Defines the packaging and catalog registration of upstream ready-made third-party agent skills published under `static/.well-known/skills/` and indexed in `static/.well-known/skills/index.json`.

## ADDED Requirements

### Requirement: Publish upstream karpathy-guidelines skill
The repository SHALL include the upstream `karpathy-guidelines` skill (sourced from `multica-ai/andrej-karpathy-skills`) under `static/.well-known/skills/karpathy-guidelines/` without custom forks of its core content, and register it in `static/.well-known/skills/index.json` with its `name`, `description`, `path`, and `files` list.

#### Scenario: Skill files and catalog entry are consistent
- **GIVEN** the published skills directory `static/.well-known/skills/`
- **WHEN** a consumer parses `static/.well-known/skills/index.json`
- **THEN** an entry with `"name": "karpathy-guidelines"` exists
- **AND** its `path` (`.well-known/skills/karpathy-guidelines/SKILL.md`) and every file listed in `files` exist on disk under `static/.well-known/skills/karpathy-guidelines/`

### Requirement: Publish upstream helm-chart-scaffolding skill
The repository SHALL include the upstream `helm-chart-scaffolding` skill (sourced from an established open-source skills repository such as `wshobson/agents` or `davila7/claude-code-templates`) under `static/.well-known/skills/helm-chart-scaffolding/` without custom forks of its core content, and register it in `static/.well-known/skills/index.json` with its `name`, `description`, `path`, and `files` list.

#### Scenario: Helm chart scaffolding skill is packaged and indexed
- **GIVEN** the published skills directory `static/.well-known/skills/`
- **WHEN** a consumer parses `static/.well-known/skills/index.json`
- **THEN** an entry with `"name": "helm-chart-scaffolding"` exists
- **AND** its `path` (`.well-known/skills/helm-chart-scaffolding/SKILL.md`) and every file listed in `files` exist on disk under `static/.well-known/skills/helm-chart-scaffolding/`

### Requirement: Publish upstream Python architecture skills
The repository SHALL include upstream `python-project-structure` and `python-design-patterns` skills (sourced from `wshobson/agents`) under `static/.well-known/skills/` without custom forks, and register both in `static/.well-known/skills/index.json` with valid `path` and `files` lists.

#### Scenario: Python architecture skills are packaged and indexed
- **GIVEN** the published skills directory `static/.well-known/skills/`
- **WHEN** a consumer parses `static/.well-known/skills/index.json`
- **THEN** entries for `python-project-structure` and `python-design-patterns` exist
- **AND** every `path` and listed file resolves to an existing file on disk

### Requirement: Publish upstream Go architecture skills
The repository SHALL include upstream `golang-project-layout` and `golang-design-patterns` skills (sourced from `samber/cc-skills-golang`) under `static/.well-known/skills/` without custom forks, and register both in `static/.well-known/skills/index.json` with valid `path` and `files` lists.

#### Scenario: Go architecture skills are packaged and indexed
- **GIVEN** the published skills directory `static/.well-known/skills/`
- **WHEN** a consumer parses `static/.well-known/skills/index.json`
- **THEN** entries for `golang-project-layout` and `golang-design-patterns` exist
- **AND** every `path` and listed file resolves to an existing file on disk

### Requirement: Remove redundant code-that-fits-in-your-head skill
The repository SHALL remove `static/.well-known/skills/code-that-fits-in-your-head/` and its entry in `static/.well-known/skills/index.json` to prevent trigger conflicts with `karpathy-guidelines` and reduce bloat, while keeping all other existing skills intact.

#### Scenario: Removed skill is absent and remaining skills stay intact
- **GIVEN** the updated skills directory `static/.well-known/skills/` and `static/.well-known/skills/index.json`
- **WHEN** a consumer inspects the catalog
- **THEN** `code-that-fits-in-your-head` is absent from disk and from `index.json`
- **AND** all other existing skill directories (including `k8s-helm` and `python-code-style`) and their `index.json` entries remain intact and valid JSON
