# Specification Rules

## Contents

1. [OpenSpec Documentation Sync](#1-openspec-documentation-sync)
2. [OpenSpec Artifact Structure](#2-openspec-artifact-structure)
3. [Standalone Specification Structure](#3-standalone-specification-structure)

## 1. OpenSpec Documentation Sync

When an implemented OpenSpec proposal is archived under `openspec/changes/archive/`, update repository documentation in `docs/` to reflect the implemented change. This update is part of the archive operation and does not need a separate request. Do not update docs for open, abandoned, or rejected proposals. One archive triggers one documentation update pass; do not re-edit pages for unrelated proposals.

Apply this rule only when `docs/` already exists and follows the Diataxis structure described below. If `docs/` is missing or uses another structure, skip this rule as if `docs/` did not exist, and do not create `docs/` or its sections. If it is unclear whether the existing `docs/` follows this structure, ask the user.

Documentation uses Diataxis sections: `tutorials/`, `how-to/`, `reference/`, and `explanation/`, plus `docs/README.md`. Each section has a `README.md` index. Map the change to its user-facing outcome: tutorials are guided workflows, how-to pages are operational tasks, reference pages are stable facts and contracts, and explanation pages describe architecture only when the system shape changes. Read the existing affected pages and indexes before editing. Extend existing pages where possible; create a new page only for a distinct topic. Update or remove outdated content and index entries, and do not leave placeholders, dangling links, or empty section directories.

Document how the component works now, not how it was built or why a design was chosen. Do not copy proposal, design, task, requirement, or scenario text verbatim into docs. Keep each page focused. Where the documentation platform supports Mermaid, preserve and maintain architecture and flow diagrams in `docs/` per [Diagrams and Visualization](communication.md#4-diagrams-and-visualization): check existing diagrams before creating new ones so existing diagrams are referenced or updated in place rather than duplicated. Use the tone and link conventions of adjacent docs, and choose the language according to [Language](common.md#2-language). After editing, verify all indexes and relative links.

## 2. OpenSpec Artifact Structure

Use this rule for artifacts in an OpenSpec `spec-driven` change. `tasks.md` is outside the content plan because tasks derive from the approved design. The OpenSpec format and the active schema take precedence over the structures below.

### Responsibilities and General Rules

- `proposal.md` explains why the change is needed, what it includes, and what it affects.
- `specs/<capability>/spec.md` defines observable, normative, verifiable behavior.
- `design.md` explains how requirements will be implemented.
- Do not duplicate material across artifacts; keep authoritative details in the responsible artifact.
- Treat sections as optional unless the active schema requires them. Omit inapplicable sections and tell the user in chat which planned sections were omitted.
- Do not invent facts, requirements, targets, examples, decisions, stakeholders, or technical details. If required information is unavailable, ask the user to investigate or confirm it.
- Choose the language according to [Language](common.md#2-language). Keep a change's proposal, specs, and design in one language unless asked otherwise.
- Before implementation, include an estimated change-volume table in `proposal.md` (under `## Impact` / `### Operational Impact`) showing estimated added and removed lines across three categories: **Code**, **Tests**, and **Documentation**, clearly labeled as estimates (for example, `~+N / -M`), excluding `openspec/` planning files and lockfiles. When tasks are broken into groups in `tasks.md`, add per-group volume estimates when helpful. After implementation, actual line counts are reported in chat per [Post-Implementation Change Summary](common.md#8-post-implementation-change-summary).
- When reviewing an existing OpenSpec change, evaluate both technical soundness and artifact completeness against this rule: concrete `Input -> Output` examples for behavior or data-transformation changes, Mermaid diagrams or Markdown tables for non-trivial flows or decision matrices, and the estimated change-volume table in `proposal.md`.

### Content Mapping

| Content | Artifact and location |
| --- | --- |
| Business context, drivers, current solution, problems | `proposal.md`, `## Why` |
| Stakeholders | `proposal.md`, `## Stakeholders` |
| Goals, scope, non-goals | `proposal.md`, `## What Changes` |
| Capabilities | `proposal.md`, `## Capabilities` |
| Affected users, systems, data, operations, estimated change volume | `proposal.md`, `## Impact` |
| Functional behavior, domain model, constraints, external contracts, functional errors, quality requirements, scenarios | `specs/<capability>/spec.md` |
| Architecture, diagrams, component changes, technical data model, technical contracts, interfaces with examples, migration, technical errors, risks | `design.md` |
| Glossary and useful links | `design.md`, `## Glossary and References` |

### Proposal Structure

Use these headings for the sections you include and put each fact under the appropriate heading:

```markdown
# <Change Title>

## Why
### Initial Requirements and Drivers
### Current Solution
### Business Problems

## Stakeholders

## What Changes
### Goals
### Scope
### Non-Goals

## Capabilities
### New Capabilities
### Modified Capabilities

## Impact
### Users and Business Processes
### Systems and Components
### Data and Integrations
### Operational Impact
```

Keep current behavior that motivates the change in `Current Solution`; do not put architecture diagrams, storage details, or solution choices there. Use `None` for a required capability subsection without entries. Use `Impact` to identify affected areas and include the estimated change-volume table under `Operational Impact`, without repeating requirements or design details.

### Design Structure

Use these headings for the sections you include and keep detailed solution sections between `Goals / Non-Goals` and `Decisions`:

```markdown
# <Change Title> Design

## Glossary and References
### Glossary
### References

## Context
### Problem Context
### Existing Technical Constraints

## Goals / Non-Goals
### Goals
### Non-Goals

## Architecture and Component Boundaries
### Architecture Overview
### Component Responsibilities
### Component Boundaries
### Dependencies and Data Flows

## Component Changes
### <Component Name>

## Data Model
### Entities and Relationships
### Persistence Model
### Ownership and Lifecycle
### Indexes and Constraints

## Technical Contracts
### APIs
### Events and Messages
### External Integrations
### Internal Contracts

## Interfaces
### User Interface
### Command-Line Interface
### Internal Interfaces

## Error Handling
### Error Categories
### Error Propagation and Mapping
### Retry and Recovery
### Logging and Diagnostics

## Decisions
### Decision: <Title>

## Risks / Trade-offs

## Migration Plan
### Rollout
### Data Migration
### Backward Compatibility
### Rollback

## Open Questions
```

Use design context only for technical context and constraints needed to understand the solution. In `Architecture and Component Boundaries`, include Mermaid diagrams or Markdown tables (or ASCII fallback per [Diagrams and Visualization](communication.md#4-diagrams-and-visualization)) when system shape, component interactions, or data flows are affected, referencing or updating existing diagrams when present. In `Technical Contracts` and `Interfaces`, document explicit inputs, outputs, and at least one concrete example for every new or modified external, public, or data-transformation interface per [Interfaces and Examples](communication.md#2-interfaces-and-examples).

### Capability Specifications

For a main spec under `openspec/specs/<capability>/spec.md`, use a purpose and requirements structure. Write requirements as `The system SHALL ...` and put each relevant user, integration, failure, and boundary scenario directly under its requirement, using `#### Scenario:` with GIVEN/WHEN/THEN statements.

For a delta spec under `openspec/changes/<change-name>/specs/<capability>/spec.md`, include only applicable operation sections:

```markdown
# <Capability Name> Delta Specification

## ADDED Requirements
### Requirement: <New Requirement>
The system SHALL ...
#### Scenario: <Scenario Name>
- **GIVEN** ...
- **WHEN** ...
- **THEN** ...

## MODIFIED Requirements
### Requirement: <Existing Requirement Name>
<Complete updated requirement with retained scenarios.>

## REMOVED Requirements
### Requirement: <Removed Requirement Name>
**Reason:** <Reason for removal.>
**Migration:** <Consumer transition.>

## RENAMED Requirements
- `FROM: <Old Requirement Name>`
- `TO: <New Requirement Name>`
```

Use stable normative behavior in specs, including measurable non-functional requirements. Keep domain entities, relationships, states, and invariants in specs; persistence, indexes, ownership, and migration mechanisms in design. Specs state what consumers observe, while design gives technical paths, schemas, protocols, and implementation details. Specs describe visible error behavior; design explains detection, mapping, retry, recovery, logging, and diagnostics. Compatibility guarantees belong in specs; rollout and rollback mechanisms belong in design. Do not add category headings between an operation heading and its Requirement blocks unless the installed validator accepts them. Before finalizing, preserve schema-required headings and run the repository's OpenSpec validation command.

## 3. Standalone Specification Structure

Use this guidance for product, business, system, or solution specifications outside OpenSpec. Do not apply it to OpenSpec artifacts.

### General Principles

- Include every section of the outline below. When a section does not apply to the current task, retain its heading and explicitly state that it is not applicable, for example `Not applicable to this task`, using the document's selected language. Do not omit sections or leave them empty or ambiguous.
- Never invent facts, targets, examples, decisions, or assumptions. Distinguish known facts, confirmed decisions, assumptions, and open questions. Ask for missing context required to write an accurate specification.
- Keep each fact authoritative in one place. Write testable requirements and use consistent identifiers when useful, such as `P-001`, `FR-001`, `NFR-001`, and `BR-001`.
- Choose the language according to [Language](common.md#2-language) and keep one language throughout unless multilingual content is requested.

### Outline

```markdown
# <Specification Title>
## 1. Glossary and Useful Links
## 2. Business Context
### 2.1 Initial Requirements and Drivers
### 2.2 Current Solution
### 2.3 Business Problems
### 2.4 Stakeholders
### 2.5 Goals
### 2.6 Scope and Non-Goals
## 3. Functional Requirements
### 3.1 General Functional Requirements
### 3.2 Domain Model
### 3.3 Business Rules and Constraints
### 3.4 Contracts and Integrations
### 3.5 Error Handling
## 4. Non-Functional Requirements
### 4.1 Performance
### 4.2 Reliability and Availability
### 4.3 Security
### 4.4 Compatibility
### 4.5 Observability and Diagnostics
### 4.6 Operational Constraints
## 5. User Scenarios
## 6. Solution Specification
### 6.1 Architecture and Component Boundaries
### 6.2 Changes by Component
### 6.3 Data Model
### 6.4 APIs and Other Technical Contracts
### 6.5 Interfaces
### 6.6 Migration and Backward Compatibility
### 6.7 Error Handling
### 6.8 Risks and Trade-offs
```

### Business Context

Record confirmed drivers such as stakeholder requests, incidents, defects, obligations, research, or user feedback, with sources where available. Describe only verified current behavior, including relevant workflows, responsibilities, inputs, outputs, integrations, limitations, and workarounds. State problems and their consequences without embedding a preferred solution; include affected parties and evidence when available. Identify stakeholders by role and responsibility without assigning unconfirmed ownership or approval. Goals describe specific, objectively assessable outcomes that address the problems. Define scope and non-goals from confirmed boundaries only.

### Functional Requirements

Define observable, testable, unambiguous behavior independently of implementation unless a technical constraint is confirmed. Establish actor, trigger/precondition, required behavior, result, exceptions, and boundaries as relevant. Include domain meaning, attributes, relationships, lifecycle, and invariants. State validation, permissions, calculations, ordering, uniqueness, concurrency, and invalid transitions, including their outcomes. Describe contracts through accepted/returned/emitted information, semantics, triggers, consistency/idempotency, authoritative data, and dependency failure behavior. Define user- and integration-visible outcomes for invalid input, missing/conflicting data, permission problems, unavailable dependencies, partial completion, and retries.

### Non-Functional Requirements

Make quality requirements measurable, with workload/environment and verification conditions. Do not invent unagreed targets. Cover performance (latency, throughput, volume, resources, degradation), reliability (availability, recovery, consistency, durability, retries, backups), security (authentication, authorization, data protection, audit, privacy, retention, abuse prevention), compatibility (supported versions, formats, deprecation, legacy behavior), observability (logs, metrics, traces, diagnostics, alerts, retention/redaction), and operational constraints (deployment, infrastructure, configuration, release, residency, ownership) only when reliable context exists. Do not claim an SLA/SLO/RTO/RPO or security/compliance policy without confirmation.

### User Scenarios

Scenarios complement rather than replace requirements. Include actor, participating systems, scope, preconditions, trigger, main and failure flows, result, and related requirement identifiers when known. Do not invent user behavior or happy paths; ask for confirmation when the workflow is unknown.

### Solution Specification

Describe only the design that satisfies confirmed requirements. Include architecture, component responsibilities and boundaries, dependencies, and data flows when known, using Mermaid diagrams or Markdown tables (or ASCII fallback per [Diagrams and Visualization](communication.md#4-diagrams-and-visualization)) in section `6.1` after checking for existing diagrams to reference or update. For each affected component, describe current responsibility, changes, new interfaces/configuration, unchanged behavior, and operational impact. Specify technical fields, types, keys, constraints, persistence, lifecycle, versioning, and migration only when established. Document concrete APIs/contracts in section `6.4` and UI/CLI/internal interfaces in section `6.5` with explicit inputs, outputs, and concrete examples per [Interfaces and Examples](communication.md#2-interfaces-and-examples), covering schemas, auth, validation, versioning, idempotency, ordering, timeout, retry, and relevant states/accessibility/localization only when known. Explain migration rollout, data/config changes, compatibility, validation, rollback, and cleanup; do not claim migration is unnecessary without confirming persisted data, external consumers, and deployed behavior. Technical error handling may cover classification, propagation, mapping, retry/recovery, transactions, logging, redaction, and ownership. Record only material risks and trade-offs, with mitigation or accepted consequence when known.

### Completeness Review

Before finalizing, confirm that every section of the outline is either completed or explicitly marked as not applicable to the current task. Do not leave empty or ambiguous sections. Confirm no unsupported claims were invented, requirements are testable, goals address documented problems, scenarios trace to requirements, design meets requirements without silently adding scope, error handling is consistent, and compatibility aligns with migration and rollback. Identify missing information needed for implementation or acceptance.
