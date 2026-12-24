# Add Universal Agent Sync Plugin (`riftonix-sync`) Design

## Glossary and References

### Glossary
- **Target harness**: The AI coding CLI/app receiving synced rules, skills, and plugin manifests (`agy` for Google Antigravity, `claude` for Claude Code).
- **Managed items**: Rule files and skill directories recorded in the sync state file as owned by `riftonix-sync` so removals from remote `index.json` can be pruned without affecting user-created files.
- **Fail-open hook**: A `SessionStart` hook that exits `0` with valid empty stdout (`{}` for `agy`, empty for Claude Code) when offline or encountering transient HTTP errors, preserving existing local files.

### References
- Proposal: `openspec/changes/add-riftonix-sync-plugin/proposal.md`
- Capability spec: `openspec/changes/add-riftonix-sync-plugin/specs/agent-sync-plugin/spec.md`
- Published rules manifest: `static/.well-known/rules/index.json`
- Published skills manifest: `static/.well-known/skills/index.json`
- Antigravity docs: `https://antigravity.google/docs/plugins.md`, `https://antigravity.google/docs/rules.md`, `https://antigravity.google/docs/build-plugins.md`

## Context

### Problem Context
See `proposal.md` (Why) for motivation. Antigravity (`agy`) does not load remote HTTPS URLs from `plugins.json`, requires YAML frontmatter with `trigger` on modular rules in `~/.gemini/config/rules/*.md` (and caps single rule files at 24,000 bytes), and parses `SessionStart` hook stdout strictly as protojson. Claude Code uses `.claude-plugin/plugin.json`, `hooks/hooks.json` with `${CLAUDE_PLUGIN_ROOT}`, global rules under `~/.claude/rules/`, and global skills under `~/.claude/skills/`.

### Existing Technical Constraints
- All 5 published rules under `static/.well-known/rules/*.md` total ~55 KB (~3.1 KB to ~17.9 KB each), so they must stay separate files (never concatenated into one `AGENTS.md`).
- Published `.well-known/rules/*.md` files contain plain Markdown without YAML frontmatter; `agy` silently discards `~/.gemini/config/rules/*.md` files missing frontmatter.
- `sync.py` must depend only on Python 3 standard library modules (`urllib.request`, `json`, `hashlib`, `pathlib`, `argparse`, `os`, `stat`, `tempfile`, `time`, `sys`).
- Installed plugin directories should only contain files valid for their target harness so `agy plugin validate --strict` passes on the installed `agy` plugin without multi-tool warnings.
- `SessionStart` hooks execute synchronously (default 30s timeout), so normal startup checks must finish in milliseconds when cached or unchanged.

## Goals / Non-Goals

### Goals
- Provide one self-contained `scripts/sync.py` that works identically for one-time `--install`, manual sync, `agy` `SessionStart`, and Claude Code `SessionStart`.
- Keep startup fast (TTL + `ETag`/`If-None-Match` + SHA-256 index/file comparison) and resilient (atomic writes, fail-open offline, path-traversal guards on manifest paths).
- Maintain clean separation between `riftonix-sync`-managed files and user-owned files in global `rules/` and `skills/` directories.
- Ship unit tests using stdlib `unittest` against a local mock HTTP server (`http.server`) so all sync/cache/prune/install behaviors are verifiable offline.

### Non-Goals
- Publishing to external plugin marketplaces.
- Supporting Windows-specific shell wrappers beyond cross-platform `python3`.
- Injecting global bootstrap hooks into `~/.gemini/config/hooks.json` or `~/.claude/settings.json`.

## Architecture and Component Boundaries

### Architecture Overview

```mermaid
flowchart TB
    Remote["https://riftonix.io/.well-known/<br/>rules/index.json, skills/index.json, plugins/riftonix-sync/"]

    subgraph Repo["static/.well-known/plugins/riftonix-sync/"]
        AgyFiles["plugin.json + hooks.json (agy)"]
        ClaudeFiles[".claude-plugin/plugin.json + hooks/hooks.json (Claude)"]
        SyncScript["scripts/sync.py (stdlib Python)"]
        Readme["README.md"]
    end

    subgraph AgyHome["~/.gemini/config/ (agy global)"]
        AgyPlugin["plugins/riftonix-sync/"]
        AgyRules["rules/riftonix-*.md (+ YAML frontmatter)"]
        AgySkills["skills/<name>/..."]
        AgyState[".riftonix-sync-state.json"]
    end

    subgraph ClaudeHome["~/.claude/ (Claude Code global)"]
        ClaudePlugin["plugins/riftonix-sync/"]
        ClaudeRules["rules/riftonix/*.md (plain Markdown)"]
        ClaudeSkills["skills/<name>/..."]
        ClaudeState[".riftonix-sync-state.json"]
    end

    Remote -- "1. One-time --install" --> AgyPlugin
    Remote -- "1. One-time --install" --> ClaudePlugin
    AgyPlugin -- "2. SessionStart (stdout: {})" --> SyncScript
    ClaudePlugin -- "2. SessionStart (stdout: empty)" --> SyncScript
    Remote -- "3. HTTPS (TTL + ETag + delta)" --> SyncScript
    SyncScript --> AgyRules
    SyncScript --> AgySkills
    SyncScript --> AgyState
    SyncScript --> ClaudeRules
    SyncScript --> ClaudeSkills
    SyncScript --> ClaudeState
```

### Component Responsibilities
- `static/.well-known/plugins/index.json`: Catalog manifest registering `riftonix-sync` and its files (matching `rules/index.json` and `skills/index.json` conventions).
- `static/.well-known/plugins/riftonix-sync/plugin.json` & `hooks.json`: Native `agy` plugin manifest and `SessionStart` hook definition.
- `static/.well-known/plugins/riftonix-sync/.claude-plugin/plugin.json` & `hooks/hooks.json`: Claude Code plugin manifest and `SessionStart` hook definition.
- `static/.well-known/plugins/riftonix-sync/scripts/sync.py`: Sync engine, `--install` bootstrapper, frontmatter adapter, ETag/TTL cache, safe pruner, and hook stdout formatter.
- `tests/test_sync.py`: Offline unit and local-HTTP integration tests for `sync.py`.

## Component Changes

### Plugin Files (`static/.well-known/plugins/`)
- `static/.well-known/plugins/index.json`
- `static/.well-known/plugins/riftonix-sync/plugin.json`
- `static/.well-known/plugins/riftonix-sync/hooks.json`
- `static/.well-known/plugins/riftonix-sync/.claude-plugin/plugin.json`
- `static/.well-known/plugins/riftonix-sync/hooks/hooks.json`
- `static/.well-known/plugins/riftonix-sync/scripts/sync.py` (mode `0755`)
- `static/.well-known/plugins/riftonix-sync/README.md`

### Tests (`tests/`)
- `tests/test_sync.py` (stdlib `unittest` + local `ThreadingHTTPServer`)

## Technical Contracts

### Native `agy` Manifest (`plugin.json`) and Hook (`hooks.json`)

```json
{
  "$schema": "https://antigravity.google/schemas/v1/plugin.json",
  "name": "riftonix-sync",
  "displayName": "RiftOniX Sync",
  "version": "1.0.0",
  "description": "Synchronizes RiftOniX rules and skills from riftonix.io into global agent directories on session start.",
  "repository": "https://github.com/riftonix/riftonix.github.io"
}
```

```json
{
  "riftonix-sync": {
    "SessionStart": [
      {
        "type": "command",
        "command": "python3 ./scripts/sync.py --from-hook agy",
        "timeout": 25
      }
    ]
  }
}
```

### Claude Code Manifest (`.claude-plugin/plugin.json`) and Hook (`hooks/hooks.json`)

```json
{
  "name": "riftonix-sync",
  "version": "1.0.0",
  "description": "Synchronizes RiftOniX rules and skills from riftonix.io into global Claude Code directories on session start.",
  "repository": "https://github.com/riftonix/riftonix.github.io"
}
```

```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"${CLAUDE_PLUGIN_ROOT}/scripts/sync.py\" --from-hook claude",
            "timeout": 25
          }
        ]
      }
    ]
  }
}
```

### Sync State File (`.riftonix-sync-state.json`)

Stored at `<target-home>/.riftonix-sync-state.json` (for example `~/.gemini/config/.riftonix-sync-state.json`):

```json
{
  "version": 1,
  "base_url": "https://riftonix.io",
  "last_sync_ts": 1798123456,
  "rules_etag": "\"abc123\"",
  "skills_etag": "\"def456\"",
  "rules_index_sha256": "...",
  "skills_index_sha256": "...",
  "managed_rules": ["riftonix-common.md", "riftonix-communication.md"],
  "managed_skills": ["karpathy-guidelines", "helm-chart-scaffolding"],
  "file_hashes": {
    "rules/riftonix-common.md": "sha256..."
  }
}
```

## Interfaces

### Command-Line Interface (`scripts/sync.py`)

- **Inputs (CLI flags and environment variables):**
  - `--install`: Install plugin files into the target's global `plugins/riftonix-sync/` directory and immediately run a full sync (`--force`).
  - `--target {auto,agy,claude,all}` (default `auto`): Target harness. In `auto` mode: uses `--from-hook` if set; else checks `PLUGIN_ROOT` -> `agy`, `CLAUDE_PLUGIN_ROOT` -> `claude`; for manual/install runs, detects existing `~/.gemini` and `~/.claude` directories (defaulting to `agy` if neither exists).
  - `--from-hook {agy,claude}`: Enables hook mode (fail-open exit `0`, logs strictly to `stderr`, prints `{}` to `stdout` for `agy` and empty `stdout` for `claude`).
  - `--base-url URL` (default `https://riftonix.io`, env `RIFTONIX_SYNC_BASE_URL`): Base origin serving `/.well-known/...`.
  - `--ttl SECONDS` (default `3600`, env `RIFTONIX_SYNC_TTL`): Skip network checks if last successful sync is newer than TTL.
  - `--timeout SECONDS` (default `10`): Per-request HTTP timeout.
  - `--force`: Ignore TTL and ETag cache and re-sync all manifests/files.
  - `--dry-run`: Report planned downloads/deletions to `stderr` without writing files.
  - `--rules-only` / `--skills-only`: Sync only one catalog.
  - `--home DIR` (internal/testing override): Override home directory root instead of `Path.home()`.
- **Outputs:**
  - **Normal/CLI mode:** Exit `0` on success, non-zero on fatal error; human-readable summary printed to `stderr`/`stdout`.
  - **Hook mode (`--from-hook agy`):** Exit `0`; `stdout` is strictly `{}`; warnings/info on `stderr`.
  - **Hook mode (`--from-hook claude`):** Exit `0`; `stdout` is empty; warnings/info on `stderr`.

Example 1 - one-time installation on a new workstation:
```bash
curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install --target all
# Output (stderr):
# [riftonix-sync] Installed plugin for agy -> ~/.gemini/config/plugins/riftonix-sync
# [riftonix-sync] Installed plugin for claude -> ~/.claude/plugins/riftonix-sync
# [riftonix-sync] Synced agy: 5 rules, 73 skills (0 pruned)
# [riftonix-sync] Synced claude: 5 rules, 73 skills (0 pruned)
```

Example 2 - automatic `agy` `SessionStart` hook invocation (within TTL):
```bash
python3 ./scripts/sync.py --from-hook agy
# stdout:
# {}
# exit code: 0
```

## Error Handling

### Error Categories and Recovery
- **Offline / DNS / HTTP timeout / 5xx in hook mode**: Log a single concise warning to `stderr`, leave local files and previous `last_sync_ts` untouched, emit `{}` (for `agy`) or empty output (for `claude`), and exit `0`.
- **Offline / HTTP error in manual `--install` or CLI mode**: Print clear error to `stderr` and exit `1`.
- **Invalid path in remote manifest (path traversal such as `..` or leading `/`)**: Reject the unsafe entry, log warning to `stderr`, and never write outside the target root directory.
- **Partial download failure**: Write each file via temporary file + `os.replace` (atomic write) and only update `last_sync_ts` and `managed_*` lists after the manifest sync succeeds.

## Decisions

### Decision: Inject `agy` YAML Frontmatter Dynamically in `sync.py`
- **Choice**: Keep `static/.well-known/rules/*.md` as clean, client-agnostic Markdown and prepend `---\ntrigger: always_on\ndescription: ...\n---` only when writing `~/.gemini/config/rules/riftonix-<name>.md` for `agy`.
- **Rationale**: `agy` silently discards global rules in `~/.gemini/config/rules/*.md` without `trigger` frontmatter, while Claude Code and human readers prefer clean Markdown without `agy`-specific frontmatter.
- **Alternatives considered**: Adding `agy` frontmatter directly to `static/.well-known/rules/*.md` (rejected to keep published rules client-neutral); concatenating into one `AGENTS.md` (rejected because 55 KB exceeds `agy`'s 24 KB per-file cap).

### Decision: Install Target-Specific Plugin Subsets During `--install`
- **Choice**: Store both `agy` (`plugin.json`, `hooks.json`) and Claude Code (`.claude-plugin/plugin.json`, `hooks/hooks.json`) manifests in the repo, while `sync.py --install` copies only the `agy` subset into `~/.gemini/config/plugins/riftonix-sync/` and only the Claude subset into `~/.claude/plugins/riftonix-sync/`.
- **Rationale**: Installed plugin folders stay clean and pass strict client validators (`agy plugin validate --strict`, `claude plugin validate`) without cross-tool warnings, while the repository directory still works directly with `claude --plugin-dir` or `agy plugin install`.

### Decision: Prefix `agy` Global Rules as `riftonix-<name>.md` and Nest Claude Rules in `riftonix/`
- **Choice**: Write flat `~/.gemini/config/rules/riftonix-<name>.md` for `agy` (required because `agy` ignores subdirectories in `rules/`) and `~/.claude/rules/riftonix/<name>.md` for Claude Code.
- **Rationale**: Avoids filename collisions with user-authored global rules while obeying `agy`'s flat directory scanning constraint.

## Risks / Trade-offs

- **Hugo / GitHub Pages dot-directory publishing for `.claude-plugin/`** -> Verify whether Hugo copies `static/.well-known/plugins/riftonix-sync/.claude-plugin/plugin.json` into `public/`. As a built-in fallback, `sync.py --install` can also synthesize `.claude-plugin/plugin.json` from `plugin.json` if the remote `.claude-plugin/plugin.json` returns 404.
- **First cold-start download of 73 skills (~300 files)** -> On a fresh install, sequential HTTP calls could take several seconds. Mitigated by running the initial sync during `--install` (interactive, outside the 30s hook budget), using a small bounded `ThreadPoolExecutor` (e.g. 8 workers) for file downloads, and using TTL + ETag on subsequent `SessionStart` hooks.
- **Skill name collisions in global `skills/`** -> `sync.py` only deletes skills present in its own `managed_skills` state list, never deleting unmanaged user skills.

## Migration Plan

### Rollout
1. Implement `static/.well-known/plugins/riftonix-sync/` and `static/.well-known/plugins/index.json` plus `tests/test_sync.py`.
2. Run unit tests (`python3 -m unittest discover -s tests`) and validate the `agy` plugin with `agy plugin validate`.
3. Open a PR, merge to `master`, and wait for `riftonix.io` deployment.
4. Run the one-time `--install` command on workstations for `agy` and/or Claude Code.

### Rollback
Remove `~/.gemini/config/plugins/riftonix-sync/`, `~/.claude/plugins/riftonix-sync/`, and synced files listed in `.riftonix-sync-state.json`, and revert the PR commit.
