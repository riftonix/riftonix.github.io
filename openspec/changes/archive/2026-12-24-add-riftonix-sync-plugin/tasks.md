# Tasks

## 1. Plugin Manifests, Hooks, and Catalog Index

*Estimated volume: Code ~+90 / -0, Documentation ~+55 / -0.*

- [x] 1.1 Create native `agy` plugin files (`static/.well-known/plugins/riftonix-sync/plugin.json` and `static/.well-known/plugins/riftonix-sync/hooks.json`) and Claude Code plugin files (`static/.well-known/plugins/riftonix-sync/.claude-plugin/plugin.json` and `static/.well-known/plugins/riftonix-sync/hooks/hooks.json`), and verify valid JSON matching both harness hook schemas.
- [x] 1.2 Create `static/.well-known/plugins/riftonix-sync/README.md` documenting one-command installation, CLI options, and supported harnesses, and create `static/.well-known/plugins/index.json` registering `riftonix-sync` and all of its files; verify valid JSON and zero prohibited characters.

## 2. Sync Script and Unit Tests

*Estimated volume: Code ~+330 / -0, Tests ~+240 / -0.*

- [x] 2.1 Implement `static/.well-known/plugins/riftonix-sync/scripts/sync.py` (mode `0755`, Python 3 stdlib only) supporting `--install`, `--target {auto,agy,claude,all}`, `--from-hook {agy,claude}`, `--base-url`, `--ttl`, `--timeout`, `--force`, `--dry-run`, `--rules-only`, `--skills-only`, `--home`, TTL + `ETag` conditional caching, bounded parallel downloads, atomic writes, path-traversal guards, `agy` YAML frontmatter injection (`trigger: always_on`, `description`), executable permissions on skill scripts, safe pruning of managed items, and fail-open hook output (`{}` for `agy`, empty for Claude).
- [x] 2.2 Add stdlib unit and local mock-HTTP tests in `tests/test_sync.py` covering `agy` frontmatter injection, Claude plain Markdown rules, TTL skip, HTTP `304` ETag cache hit, safe pruning of removed managed rules/skills without touching unmanaged user files, path-traversal rejection, `--install` for both targets (including `.claude-plugin/plugin.json` fallback), and offline fail-open hook stdout/exit contracts; verify `python3 -m unittest discover -s tests -v` passes.

## 3. End-to-End Plugin Validation

- [x] 3.1 Run `agy plugin validate` against `static/.well-known/plugins/riftonix-sync/` (and `agy plugin validate --strict` against a temporary `--install --target agy` directory), verify `sync.py --install` works cleanly against a local HTTP server serving `static/`, and confirm zero em/en dashes or Cyrillic `ё`/`Ё` across all new files.

## Workflow follow-up

- Review, commit, push, and open a PR on a dedicated branch after implementation is complete.
- Archive the change after implementation and review are complete.
