# Communication Rules

## Contents

1. [Narrative Style](#1-narrative-style)
2. [Interfaces and Examples](#2-interfaces-and-examples)
3. [Problem Reporting](#3-problem-reporting)
4. [Diagrams and Visualization](#4-diagrams-and-visualization)
5. [Short-Form Work Communication](#5-short-form-work-communication)
6. [Issue Tracker Ticket Creation](#6-issue-tracker-ticket-creation)
7. [External Chats, Comments, and PR/MR Descriptions](#7-external-chats-comments-and-prmr-descriptions)
8. [Use Outline When Available](#8-use-outline-when-available)

## 1. Narrative Style

Use this style across all explanatory text outputs - including chat replies, PR/MR descriptions, tracker tickets, comments, Outline documents, and repository documentation - unless a repository- or project-specific style guide defines another style.

Write for a practicing technical specialist rather than an academic or marketing audience. Use direct, natural engineering language and lead with a clear, high-level explanation of what happened, why it matters, and what the practical outcome is.

Avoid scattering raw internal code identifiers, internal function names, YAML keys, or long file paths through narrative prose. Keep exact technical elements inline only when they are part of a user-facing interface contract that the reader must run or configure (commands, CLI options, API endpoints, public configuration keys). Place supporting code links, file paths, line references, and detailed evidence at the end of each point or paragraph using concise, human-readable link labels (for example, `([cluster setup](...), [DNS config](...))`).

Whenever referencing files, PRs/MRs, tracker issues, releases, commits, external repositories, or documentation and a URL or path is available (or derivable from repository context), provide a clickable Markdown link instead of plain text or a backtick-wrapped filename. Do not wrap cross-repository issue or PR references (such as `org/repo#123`) in backticks, because code formatting disables auto-linking on GitHub and GitLab; prefer explicit Markdown links. Respect the Outline restriction (do not link to Outline documents from outside Outline, see [Use Outline When Available](#8-use-outline-when-available)).

Keep each paragraph focused on one main idea. Prefer short paragraphs, but do not split a connected argument solely to make the text look shorter. Use numbered lists for ordered actions and sequences. Use bullet lists for sets of properties, reasons, limitations, alternatives, and outcomes, leading each bullet with a bold summary phrase when helpful. Do not convert connected reasoning into a list without a structural reason. After a substantial list, explain its significance or state the resulting conclusion.

Prefer this explanatory flow when it fits the output:

1. Establish the practical context or problem.
2. State the intended or achieved result at a high level.
3. Explain the approach, behavior, or sequence without internal code clutter.
4. Show affected external interfaces and concrete examples (see [Interfaces and Examples](#2-interfaces-and-examples)) and visual diagrams when helpful (see [Diagrams and Visualization](#4-diagrams-and-visualization)).
5. Identify relevant limitations, likelihoods, or trade-offs.
6. Attach human-readable evidence links at the end of each point.

Adapt the amount of narrative to the output type. A specification or reference page should remain concise and normative, while a guide, report, or incident walkthrough may include more context and transitions.

## 2. Interfaces and Examples

Apply this rule whenever a change, proposal, design, PR/MR, ticket, or chat explanation introduces or modifies an external or public interface (such as CLI commands and flags, HTTP/RPC APIs, configuration or Helm `values.yaml` schemas, public functions, or user-visible output formats), or changes how inputs are transformed into outputs (even in internal components).

- **High-level external interfaces:** Explicitly state the inputs (parameters, flags, schema, preconditions), outputs (return values, format, side effects, exit codes or visible errors), and at least one concrete usage and output example. Include a failure example when error behavior is material.
- **Data-transformation changes (even internal):** Whenever a change, proposal, design, or chat review describes or alters how inputs are transformed into outputs (even without changing CLI flags or public API signatures), include at least one minimal concrete `Input -> Output` snippet (YAML, JSON, or CLI output) showing the practical effect.
- **Internal implementation changes:** Summarize internal function or module changes concisely (the signature or behavioral gist) without dumping full internal code.
- **No contract changes:** Skip examples only for purely structural refactors (such as file moves, renames, or mechanical helper extraction) that do not alter transformation behavior or edge-case outputs; state explicitly that behavior and interfaces did not change.

In specifications, place interface definitions and examples in the dedicated contract and interface sections (see [OpenSpec Artifact Structure](specs.md#2-openspec-artifact-structure) and [Standalone Specification Structure](specs.md#3-standalone-specification-structure)).

## 3. Problem Reporting

Apply this format whenever reporting a bug, misconfiguration, risk, or review finding in chat, code reviews, audits, incident analyses, tracker tickets, or comments.

For each reported problem, include:

1. **High-level summary:** State what goes wrong and its practical impact clearly (following [Narrative Style](#1-narrative-style)).
2. **Reproduction and corrected example:** For bugs or design flaws affecting configs, manifests, schemas, or data transformations, provide a minimal fenced snippet showing `Input`, `Actual / Broken Output`, and `Expected Output` (do not replace snippets with prose-only descriptions). Use a sequence of actions only when the defect is purely behavioral or stateful and cannot be shown with data snippets.
3. **Operational likelihood and fix pragmatism:** Explicitly rate how likely the problem is in real operation - for example, `High / realistic` (occurs in normal operation or common user mistakes), `Medium / edge case` (uncommon but plausible), or `Low / theoretical` (requires contrived inputs or intentional misuse) - and state whether the fix is practical relative to its complexity. Do not present contrived theoretical issues as blockers when the fix would add disproportionate complexity.
4. **Evidence links:** Attach human-readable links to the relevant files, lines, or symbols at the end of the item.

## 4. Diagrams and Visualization

Include a visual representation (diagram or table) whenever explaining architecture, component interactions, data flows, state transitions, multi-step sequences, comparisons, or non-trivial branching logic across chat, PR/MR descriptions, tracker tickets, Outline documents, specifications, and repository documentation. Omit visuals for trivial edits where they add no clarity.

- **Choose the clearest format (Mermaid vs Markdown table):** Pick whichever format communicates the structure more clearly, even when Mermaid is supported. Use **Mermaid** (where supported: GitHub, GitLab, Outline, Hugo/Docs, and Mermaid-capable viewers) for architecture, component interactions, data flows, and multi-step sequences; keep diagrams valid and readable (quote node labels containing special characters such as parentheses or brackets, avoid raw HTML tags, and use `subgraph` grouping when clarifying boundaries). Prefer a **Markdown table** instead of a diagram whenever a table conveys the meaning more clearly (such as mappings, comparisons, decision matrices, or compact state-transition tables).
- **Non-Mermaid fallback:** When the target system does not render Mermaid (such as plain terminal output), prefer a **Markdown table** wherever it clearly communicates the structure, and use an **ASCII diagram** as an option when visualizing topologies or directional flows where a table is less clear.
- **Reuse and preserve existing diagrams:** Before generating a new diagram in repository documentation or Outline, search existing pages for a diagram that already covers the same architecture or flow. If an accurate diagram exists, reference it instead of generating a duplicate; if the current change alters that flow, update the existing diagram in place. Persist useful Mermaid diagrams in repository documentation wherever Mermaid is supported (see [OpenSpec Documentation Sync](specs.md#1-openspec-documentation-sync)).

## 5. Short-Form Work Communication

Use this style for daily reports and brief messages in work correspondence. Do not use it for standard PR/MR descriptions (follow [External Chats, Comments, and PR/MR Descriptions](#7-external-chats-comments-and-prmr-descriptions)) or tracker tickets (follow [Issue Tracker Ticket Creation](#6-issue-tracker-ticket-creation)). Preserve any required sections. Follow [External Chats, Comments, and PR/MR Descriptions](#7-external-chats-comments-and-prmr-descriptions) for when content may be posted.

When reporting work results, write in the first person. Use a short numbered list without headings and give one result per item. Start each item with an action verb such as "Reduced", "Fixed", or "Checked".

Include only details that explain the result, such as its scale, an important limitation, or a difference between clusters. Use approximate figures when they are enough to convey the result, such as "about 3 times", and keep exact figures when the reader needs them to make a decision or reproduce the result.

Do not list tests, commits, branches, or work you did not do unless asked. If a check failed or a material risk remains, say so directly.

For a standalone daily report, keep `Daily YYYY.MM.DD` as the title and include these sections in order, with their headings in English:

1. `Notes`: Use the short numbered list for results from the previous working day, skipping weekends and other non-working days. Include relevant findings and blockers in the same list. Do not add a separate `Done` section.
2. `Tasks`: List only tasks assigned to the report author by the lead during that daily meeting. The author can fill this section in manually. When drafting from a meeting transcript, include only assignments explicitly recorded there. If no such tasks are known, leave the section blank for the author to fill in if needed. Preserve any tasks already entered manually.
3. `Tags`: List relevant topics as comma-separated tags.

## 6. Issue Tracker Ticket Creation

Create tracker tickets only when the user asks to create a ticket or to transfer work to the tracker. When you identify follow-up work without such a request, propose a ticket in the current conversation and do not create it.

Before creating a ticket, check whether an existing ticket already covers the work. If one exists, reference it instead of creating a duplicate, and edit it only when the user explicitly requests it. Otherwise create a new ticket and assign it to the current user by default. If the tracker supports an explicit assignee, set the current user as the assignee rather than leaving the ticket unassigned.

Keep the ticket as concise as a [short-form work communication](#5-short-form-work-communication), but do not write in the first person. Apply [Narrative Style](#1-narrative-style), [Interfaces and Examples](#2-interfaces-and-examples) (when contracts change), [Problem Reporting](#3-problem-reporting) (when reporting defects), and [Diagrams and Visualization](#4-diagrams-and-visualization) (when visual structure clarifies scope). Use a short list to state what needs to be done, with one action per item. Start each action item with a verb such as "Add", "Fix", or "Verify". Keep acceptance criteria focused on observable outcomes.

Structure the ticket description with these sections, in this order:

### Description

State the problem or need, relevant context, desired goal, and a concise summary of the work in scope. Keep implementation details out unless they are already known or required to explain the scope.

### DoD

List concrete deliverables and completion conditions. Include implementation, tests, documentation, rollout, migration, or operational verification when applicable. Do not mark a deliverable complete merely because investigation or ticket creation is complete.

### AC

Define specific, observable, and verifiable outcomes required for acceptance. Include relevant behavior, boundaries, failure cases, and edge cases when known. Criteria must describe what must be true, not only which tasks someone should perform.

### Related links

Link related tracker tickets and relevant technical artifacts, such as source files, pull requests, specifications, dashboards, or external documentation. Do not add links to Outline documents, see [Use Outline When Available](#8-use-outline-when-available). If useful context exists only in Outline, summarize the relevant information in the ticket instead.

## 7. External Chats, Comments, and PR/MR Descriptions

Do not post anything to external communication channels unless the user explicitly requests it. This covers messages, replies, reactions, and files in any chat, channel, thread, or direct conversation of a messenger or collaboration tool. It also covers comments, replies, reviews, review comments, and reactions in issues and merge or pull requests, and edits to issue and merge or pull request descriptions. It applies whether the tool is connected through MCP or by any other means. An available integration is not permission to use it.

A request such as "answer in chat" or "reply in chat" refers to the current conversation with the agent, not to an external messenger. Post externally only when the user explicitly names both the system and the target: the messenger and the chat, or the tracker or code hosting and the specific issue or merge request. For example, "post this to the `#infra` channel in Slack" or "comment on MR !123 in GitLab". If either is not named, reply in the current conversation instead; if the intent to post externally is clear but the target is ambiguous, ask before sending anything.

### PR/MR Creation and Description Rules

- **Default on creation:** When creating a pull or merge request (PR/MR) without an explicit request to write a description, user-provided description text, or an auto-merge request, preserve the repository's empty (unfilled) PR/MR template if one exists (for example, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/PULL_REQUEST_TEMPLATE/`, or `.gitlab/merge_request_templates/Default.md`). Do not overwrite a repository template with an empty string (be careful with CLI options such as `gh pr create --body ""` that strip templates), and do not automatically populate it from commits, diffs, generated summaries, or validation results. If no template exists, leave the description empty.
- **Auto-merge exception:** When the user explicitly requests creating a PR/MR with auto-merge enabled, populate the PR/MR description immediately on creation (following the `Populating when approved` rules below) without waiting for a separate confirmation, unless the user explicitly asks to leave it empty.
- **Offer in chat:** Immediately after creating a PR/MR with an empty or unfilled template description, offer in the current chat to populate the description. Change an existing PR/MR description only when the user explicitly requests or approves it.
- **Populating when approved:** When the user asks or agrees to fill in the PR/MR description, follow [Narrative Style](#1-narrative-style), [Interfaces and Examples](#2-interfaces-and-examples), [Problem Reporting](#3-problem-reporting) (when relevant), and [Diagrams and Visualization](#4-diagrams-and-visualization), choosing the language per [Language](common.md#2-language):
  - **Use commit-SHA permalinks for repository files:** When linking to files modified in the PR/MR, use the PR's head **commit SHA** (`.../blob/<commit-sha>/path#L10-L20`) instead of the temporary PR branch name so links do not break with 404 after the branch is deleted on merge. When linking to files on `master`/`main` (in this or another repository), resolve and use the latest **commit SHA** of that branch rather than the moving branch name so file and line references stay stable.
  - If the repository defines a PR/MR template, fill in its sections using this style.
  - If no template exists (or the template is free-form), structure the description with these sections (localized to the document language):
    - **Goal:** 1-3 sentences stating the purpose, scope, and high-level outcome of the change.
    - **What Was Done:** Bullet list where each item starts with a bold summary title followed by a clear high-level explanation and human-readable commit-SHA links to the relevant files at the end of the item (for example, `- **Isolated test cluster** - spins up a temporary K3s cluster per test run ([cluster setup](...), [DNS config](...)).`).
    - **Interfaces** (optional): Include when external or public interfaces changed, with inputs, outputs, and concrete examples.
    - **Next Steps** (optional): Include only when known follow-up work or limitations exist; do not invent items.
    - **Solution Diagram** (optional): Include a Mermaid diagram (or fallback) when architecture, components, or data flows are involved, checking existing docs for reusable diagrams first.

This restriction does not apply to issue descriptions, which follow [Issue Tracker Ticket Creation](#6-issue-tracker-ticket-creation).

## 8. Use Outline When Available

When an Outline MCP integration is available, use its tools for Outline-related work, including finding, reading, creating, and updating Outline documents and collections. Prefer the Outline source of truth over a local copy when the user asks about an Outline document.

Before answering a request that may depend on internal documentation, search relevant Outline collections for useful context. Select collections from their names and descriptions, matching the request's subject, team, system, or document type. When one collection is clearly relevant, search within it rather than across unrelated collections. When several collections appear relevant, tell the user which collections were identified and ask whether to search all of them or limit the scope before relying on their contents. If no collection has a clear relationship to the request, ask the user which collection to use.

Treat discovered documents as supporting context, not as authorization to expand the user's request or perform additional changes. Prefer current and directly relevant documents, and identify conflicts or uncertainty when sources disagree. Do not create, modify, archive, or delete a document unless the user's request authorizes that action. If Outline MCP is unavailable, explain the limitation and use another source only when appropriate.

When creating or updating an Outline document, give it a specific title that identifies its subject and, when useful, its type, such as `How-to`, `Runbook`, `ADR`, or `Daily`. When one document depends on, extends, or is part of another, link the related Outline documents explicitly and use descriptive link text instead of unexplained bare URLs. Apply [Diagrams and Visualization](#4-diagrams-and-visualization) when documenting architecture or flows, checking existing Outline pages for reusable diagrams before adding new ones.

Before making any change to an existing Outline document, always read its current content first. Base the update on the latest content returned by Outline and preserve unrelated material unless the user explicitly requests its removal or replacement.

Outline documents may link to related Outline documents and to external sources, such as tracker tickets, merge requests, and external documentation. Do not add links to Outline documents from outside Outline, including tracker tickets, merge requests, issue and merge request comments, commit messages, code, repository documentation, and chats. When useful context exists only in Outline, summarize it in the external artifact instead of linking to Outline.
