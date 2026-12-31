# RiftOniX Sync Plugin

Synchronizes published rules and skills from `https://riftonix.io/.well-known/` into global Antigravity (`agy`) and Claude Code directories on session start.

## One-Time Installation

Install for all detected harnesses (`agy` and/or Claude Code) and run the initial sync immediately:

```bash
curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install
```

Target a specific harness explicitly:

```bash
curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install --target agy
curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install --target claude
curl -fsSL https://riftonix.io/.well-known/plugins/riftonix-sync/scripts/sync.py | python3 - --install --target all
```

## Synced Locations

| Harness | Plugin directory | Global rules | Global skills |
| --- | --- | --- | --- |
| `agy` | `~/.gemini/config/plugins/riftonix-sync/` | `~/.gemini/config/rules/riftonix-<name>.md` (with `trigger: always_on` frontmatter) | `~/.gemini/config/skills/<name>/` |
| `claude` | `~/.claude/plugins/riftonix-sync/` | `~/.claude/rules/riftonix/<name>.md` | `~/.claude/skills/<name>/` |

## CLI Options

- `--install`: Install plugin files for the selected target(s) and execute an immediate sync.
- `--target {auto,agy,claude,all}`: Target harness (default: `auto`).
- `--from-hook {agy,claude}`: Hook mode (fail-open exit `0`, logs on `stderr`, `{}` on `stdout` for `agy`, empty `stdout` for `claude`).
- `--base-url URL`: Override remote origin (default: `https://riftonix.io`, env `RIFTONIX_SYNC_BASE_URL`).
- `--ttl SECONDS`: Skip network checks if last sync is newer than TTL (default: `3600`, env `RIFTONIX_SYNC_TTL`).
- `--timeout SECONDS`: Per-request HTTP timeout (default: `10`).
- `--force`: Bypass TTL and ETag cache and force re-sync.
- `--dry-run`: Print planned downloads and deletions without writing files.
- `--rules-only` / `--skills-only`: Restrict sync to one catalog.
