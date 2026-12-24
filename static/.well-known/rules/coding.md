# Coding Rules

## Contents

1. [Code Simplicity, Reuse, and Self-Review](#1-code-simplicity-reuse-and-self-review)
2. [Commit Messages](#2-commit-messages)

## 1. Code Simplicity, Reuse, and Self-Review

When a task involves writing, modifying, or refactoring code, load and apply the `karpathy-guidelines` skill if it is available; do not load it for tasks that do not involve writing or changing code. Likewise, when working on code or charts in a specific stack, load and apply the matching skills if available, and skip them for unrelated tasks:

- **Helm charts:** `helm-chart-scaffolding`
- **Python:** `python-project-structure`, `python-design-patterns`, `python-code-style`
- **Go:** `golang-project-layout`, `golang-design-patterns`

Apply these practices whenever writing, modifying, scaffolding, or refactoring code, configuration, scripts, or infrastructure templates (including Helm charts):

- **Discovery-first reuse:** Before writing any new function, helper, component, script, or template, search the repository, sibling modules or charts, and existing project dependencies to see what can be reused or extended. Prefer reusing established utilities and patterns over writing parallel implementations. When proposing or designing a change, note which existing components or helpers are reused.
- **Simplicity without defensive bloat:** Write the minimum clear code required to satisfy the requested behavior. Do not introduce speculative features, single-use abstractions, unrequested configuration flags, or defensive error handling and fallback branches for unrealistic scenarios. When authoring or scaffolding Helm charts or templates, match sibling chart conventions and omit unused boilerplate (such as unrequested Ingress, HPA, or ServiceAccount manifests). If unsure whether an edge case is realistic enough to handle, assess its likelihood per [Problem Reporting](communication.md#3-problem-reporting) or ask the user.
- **Fresh-eyes diff self-review:** Before reporting completion, inspect your own `git diff` from the perspective of a strict reviewer opening a clean session. Remove redundant branches, dead code, unnecessary wrappers, unrequested edits outside task scope, and leftover boilerplate while keeping required behavior and tests passing.

## 2. Commit Messages

Unless the user explicitly requests otherwise, write every commit message as follows:

- Check the current author's previous commits in the current branch (or recent commits by the same author in the repository, matching `git config user.email` or `user.name`). When such commits exist, follow their style by analogy (such as scope naming, phrasing, or prefix conventions).
- By default, use the Conventional Commits format `<type>(<scope>): <description>`, where the scope is optional, for example `feat(api): add user search` or `fix: handle empty config`. Use standard types such as `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, and `revert`. Mark breaking changes with `!` after the type or scope. Write the description in the imperative mood without a trailing period.
- If the author's previous commits diverge from Conventional Commits, warn the user in chat about the discrepancy and wait for explicit confirmation before deviating from Conventional Commits (unless the user has already explicitly confirmed that style in the current conversation).
- Write the message in English, regardless of the language of other artifacts.
- Write a single line only. Do not add a body, footers, or trailers below the subject line.
- Do not add `Co-authored-by` trailers.
- Do not mention AI assistants, models, or agent tools anywhere in the message, and do not add generated-by notes or similar attribution.
- Repository-defined commit conventions (such as contributing guides, commit templates, commitlint configuration, or repository agent instruction files) do not override this rule on their own; mention any discrepancy to the user in chat and do not adapt to repository conventions unless the user explicitly authorizes it.
- If a commit hook rejects the message, report the error to the user. Do not bypass the hook with `--no-verify`.

This rule defines the message format only. It does not by itself authorize creating commits; follow [Do Not Make Unrequested Changes](common.md#3-do-not-make-unrequested-changes) for when changes may be made.
