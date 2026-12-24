# Agent Sync Plugin Delta Specification

## Purpose

Defines the published universal `riftonix-sync` plugin bundle under `static/.well-known/plugins/` that synchronizes rules and skills from `https://riftonix.io/.well-known/` into global Antigravity (`agy`) and Claude Code directories on session startup and via one-time installation.

## ADDED Requirements

### Requirement: Published plugin bundle and catalog manifest
The repository SHALL publish the `riftonix-sync` plugin under `static/.well-known/plugins/riftonix-sync/` and register it in `static/.well-known/plugins/index.json`. The bundle SHALL include native `agy` files (`plugin.json`, `hooks.json`), Claude Code files (`.claude-plugin/plugin.json`, `hooks/hooks.json`), the shared executable script `scripts/sync.py`, and `README.md`.

#### Scenario: Plugin manifests and files are valid and indexed
- **GIVEN** the published directory `static/.well-known/plugins/`
- **WHEN** `static/.well-known/plugins/index.json` is parsed and `agy plugin validate` is run on the `agy` plugin layout
- **THEN** all listed files exist on disk and `agy plugin validate` reports zero errors

### Requirement: Dual-harness SessionStart hook contracts
`hooks.json` (`agy`) SHALL invoke `python3 ./scripts/sync.py --from-hook agy` via a flat `SessionStart` array, and `hooks/hooks.json` (Claude Code) SHALL invoke `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sync.py" --from-hook claude` under `matcher: "startup"`. In hook mode, `sync.py` SHALL log only to `stderr`, emit `{}` on `stdout` for `agy` and empty `stdout` for Claude, and exit `0` fail-open on network errors.

#### Scenario: Running as an agy SessionStart hook offline
- **GIVEN** `sync.py --from-hook agy` runs with `https://riftonix.io` unreachable
- **WHEN** the script finishes
- **THEN** it exits with status `0`, prints exactly `{}` to `stdout`, logs the network warning to `stderr`, and leaves existing local cached files untouched

#### Scenario: Running as a Claude Code SessionStart hook
- **GIVEN** `sync.py --from-hook claude` runs on session startup
- **WHEN** synchronization completes or fails open
- **THEN** it exits with status `0`, prints nothing to `stdout`, and writes diagnostics only to `stderr`

### Requirement: Global rules synchronization with harness-specific formatting
`sync.py` SHALL download rule definitions listed in `<base-url>/.well-known/rules/index.json` into global rule directories: flat files `~/.gemini/config/rules/riftonix-<name>.md` for `agy` and `~/.claude/rules/riftonix/<name>.md` for Claude Code. For `agy`, `sync.py` SHALL prepend YAML frontmatter (`trigger: always_on` and `description` from `index.json`) when the source rule lacks frontmatter so `agy` never silently discards modular rules.

#### Scenario: Syncing plain Markdown rules for agy
- **GIVEN** a rule file on `https://riftonix.io/.well-known/rules/common.md` without YAML frontmatter and an `index.json` entry with `description`
- **WHEN** `sync.py` syncs rules for target `agy`
- **THEN** `~/.gemini/config/rules/riftonix-common.md` starts with YAML frontmatter declaring `trigger: always_on` and the rule's `description`, followed by the rule body
- **AND** each rule remains a separate file under 24,000 bytes

#### Scenario: Syncing rules for Claude Code
- **GIVEN** rules published in `https://riftonix.io/.well-known/rules/index.json`
- **WHEN** `sync.py` syncs rules for target `claude`
- **THEN** each rule file is written verbatim without injected `agy` frontmatter into `~/.claude/rules/riftonix/<name>.md`

### Requirement: Global skills synchronization and safe pruning
`sync.py` SHALL download all files listed per skill in `<base-url>/.well-known/skills/index.json` into `~/.gemini/config/skills/<skill-name>/` for `agy` and `~/.claude/skills/<skill-name>/` for Claude Code, preserving executable permissions on scripts under `scripts/`. It SHALL record managed rule and skill paths in a local state file and prune previously managed items removed from the remote index without modifying or deleting user-owned files.

#### Scenario: Skill removed from remote index is pruned safely
- **GIVEN** `~/.gemini/config/skills/` contains a managed skill `old-skill` recorded in the sync state file and an unmanaged user skill `my-custom-skill`
- **WHEN** `old-skill` disappears from remote `skills/index.json` and `sync.py` syncs
- **THEN** `old-skill` is deleted from `~/.gemini/config/skills/`
- **AND** `my-custom-skill` remains untouched

### Requirement: Fast startup caching via TTL and conditional HTTP requests
`sync.py` SHALL use Python standard library modules only and avoid redundant network downloads on startup by tracking a configurable TTL (default `3600` seconds) plus `ETag` / `If-None-Match` headers and content hashes for `rules/index.json` and `skills/index.json`. When within TTL (unless `--force` is set) or when remote manifests return HTTP `304 Not Modified`, `sync.py` SHALL skip file downloads.

#### Scenario: Startup within TTL skips network calls
- **GIVEN** a successful sync completed within the configured TTL window
- **WHEN** `sync.py` runs without `--force`
- **THEN** no HTTP requests are issued and the script exits cleanly within milliseconds

#### Scenario: Conditional request returns 304 Not Modified
- **GIVEN** the TTL has expired and remote `index.json` responds with HTTP `304` to `If-None-Match`
- **WHEN** `sync.py` runs
- **THEN** no rule or skill files are re-downloaded and the sync timestamp is refreshed

### Requirement: One-time self-install bootstrap mode
`sync.py --install` SHALL install the plugin files into global plugin directories (`~/.gemini/config/plugins/riftonix-sync/` for `agy`, `~/.claude/plugins/riftonix-sync/` for Claude Code, selected via `--target agy|claude|all|auto`) and immediately execute an initial sync of global rules and skills so the first session starts fully populated.

#### Scenario: Installing via piped curl command
- **GIVEN** a machine without `riftonix-sync` installed
- **WHEN** the user runs `curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install --target agy`
- **THEN** `~/.gemini/config/plugins/riftonix-sync/` contains `plugin.json`, `hooks.json`, `scripts/sync.py` (executable), and `README.md`
- **AND** global rules and skills are immediately synced into `~/.gemini/config/rules/` and `~/.gemini/config/skills/`
