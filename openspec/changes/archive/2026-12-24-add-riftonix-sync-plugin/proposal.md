# Add Universal Agent Sync Plugin (`riftonix-sync`)

## Why

### Initial Requirements and Drivers
Rules and skills are published at `https://riftonix.io/.well-known/rules/` and `https://riftonix.io/.well-known/skills/`, but updating local agent setups across machines still requires manually downloading files or updating client configurations whenever rules or skills change.

### Current Solution
- Consumers manually download rule and skill files or configure client paths by hand.
- No plugin bundle or startup sync script exists under `static/.well-known/plugins/`.

### Business Problems
- Local rules and skills drift out of sync with `https://riftonix.io/.well-known/` across workstations and agent harnesses (`agy` and Claude Code).
- `agy` requires YAML frontmatter (`trigger: always_on`) on modular global rule files in `~/.gemini/config/rules/*.md` and silently discards files missing frontmatter, whereas published `.well-known/rules/*.md` files are plain Markdown without frontmatter.
- Re-downloading all 73 skills (~300+ files) on every `SessionStart` without caching would block session startup or fail offline.

## What Changes

### Goals
- Publish a portable plugin bundle under `static/.well-known/plugins/riftonix-sync/` (and catalog manifest `static/.well-known/plugins/index.json`) supporting both Antigravity (`agy`) and Claude Code via a single stdlib-only `scripts/sync.py`.
- Provide a one-time installation command (`curl ... | python3 - --install`) that installs the plugin into global plugin directories (`~/.gemini/config/plugins/riftonix-sync/` and/or `~/.claude/plugins/riftonix-sync/`) and runs an initial global sync of rules and skills.
- Automatically sync rules and skills from `https://riftonix.io/.well-known/` into global agent directories (`~/.gemini/config/rules/`, `~/.gemini/config/skills/` for `agy`; `~/.claude/rules/riftonix/`, `~/.claude/skills/` for Claude Code) on `SessionStart` with TTL/ETag caching, delta downloads, safe pruning of removed managed items, and fail-open offline handling.
- Automatically inject Antigravity YAML frontmatter (`trigger: always_on`, `description`) when writing global rules for `agy`, keeping each rule file separate so every file stays below `agy`'s 24 KB per-file cap.
- Include unit tests covering `sync.py` (frontmatter injection, caching/ETag, pruning of managed items without touching user files, `--install`, and hook stdout contracts).

### Scope
- New plugin directory `static/.well-known/plugins/riftonix-sync/` (`plugin.json`, `hooks.json`, `.claude-plugin/plugin.json`, `hooks/hooks.json`, `scripts/sync.py`, `README.md`) and `static/.well-known/plugins/index.json`.
- Unit test suite for `sync.py` (using Python `unittest` stdlib, no external test dependencies).

### Non-Goals
- Adding global bootstrap hooks to user `~/.gemini/config/hooks.json` or `~/.claude/settings.json` (one-time `--install` is sufficient).
- Modifying existing published rule files under `static/.well-known/rules/` to add client-specific frontmatter (frontmatter adaptation happens in `sync.py`).
- Publishing to the official Antigravity or Claude Marketplace.

## Capabilities

### New Capabilities
- `agent-sync-plugin`: Defines the published `riftonix-sync` plugin bundle under `static/.well-known/plugins/`, its dual-harness manifests and `SessionStart` hooks (`agy` and Claude Code), one-time `--install` bootstrap, global rules/skills synchronization with frontmatter adaptation, TTL/ETag caching, safe pruning, and fail-open hook contracts.

### Modified Capabilities
- None.

## Impact

### Users and Business Processes
- Enables one-command setup on any machine for `agy` and Claude Code, followed by automatic background-fast sync on session startup.
- Eliminates manual rule/skill copy-pasting and keeps removed skills (such as deprecated entries) cleaned up automatically without touching user-owned files.

### Systems and Components
- New plugin bundle and index under `static/.well-known/plugins/`.
- New stdlib Python unit tests for `sync.py`.

### Operational Impact
- Hugo static site build serves `static/.well-known/plugins/**` without CI pipeline changes.
- Estimated implementation volume (excluding `openspec/` planning artifacts):

| Category | Added (est.) | Removed (est.) |
| --- | ---: | ---: |
| Code | ~+420 | ~-0 |
| Tests | ~+240 | ~-0 |
| Documentation | ~+60 | ~-0 |
