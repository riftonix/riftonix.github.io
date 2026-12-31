#!/usr/bin/env python3
"""Synchronize RiftOniX rules and skills into global agy and Claude Code dirs."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

PLUGIN_NAME = "riftonix-sync"
DEFAULT_BASE_URL = "https://riftonix.io"
DEFAULT_TTL = 3600
DEFAULT_TIMEOUT = 10.0
MAX_WORKERS = 8
USER_AGENT = "riftonix-sync/1.0"

AGY_PLUGIN_FILES = (
    "plugin.json",
    "hooks.json",
    "scripts/sync.py",
    "README.md",
)

CLAUDE_PLUGIN_FILES = (
    ".claude-plugin/plugin.json",
    "hooks/hooks.json",
    "scripts/sync.py",
    "README.md",
)


@dataclass(frozen=True)
class TargetPaths:
    harness: str
    root: Path
    plugin_dir: Path
    rules_dir: Path
    skills_dir: Path
    state_file: Path


@dataclass(frozen=True)
class FetchResult:
    status: int
    body: bytes | None
    etag: str | None


def log(message: str) -> None:
    print(f"[{PLUGIN_NAME}] {message}", file=sys.stderr)


def validate_base_url(base_url: str) -> str:
    cleaned = base_url.rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError(f"Invalid base URL: {base_url}")
    return cleaned


def safe_name(name: str) -> str:
    if not name or "/" in name or "\\" in name or name in (".", "..") or ".." in name:
        raise ValueError(f"Unsafe item name: {name!r}")
    return name


def safe_rel_path(rel_path: str) -> PurePosixPath:
    if not rel_path or rel_path.startswith("/") or "\\" in rel_path:
        raise ValueError(f"Unsafe relative path: {rel_path!r}")
    pure = PurePosixPath(rel_path)
    if pure.is_absolute() or ".." in pure.parts or not pure.parts:
        raise ValueError(f"Unsafe relative path: {rel_path!r}")
    return pure


def resolve_under(base: Path, rel_path: str) -> Path:
    pure = safe_rel_path(rel_path)
    base_resolved = base.resolve()
    dest = (base_resolved / Path(*pure.parts)).resolve()
    if not dest.is_relative_to(base_resolved):
        raise ValueError(f"Path escapes target directory: {rel_path!r}")
    return dest


def get_target_paths(harness: str, home: Path) -> TargetPaths:
    if harness == "agy":
        root = home / ".gemini" / "config"
        return TargetPaths(
            harness="agy",
            root=root,
            plugin_dir=root / "plugins" / PLUGIN_NAME,
            rules_dir=root / "rules",
            skills_dir=root / "skills",
            state_file=root / ".riftonix-sync-state.json",
        )
    if harness == "claude":
        root = home / ".claude"
        return TargetPaths(
            harness="claude",
            root=root,
            plugin_dir=root / "plugins" / PLUGIN_NAME,
            rules_dir=root / "rules" / "riftonix",
            skills_dir=root / "skills",
            state_file=root / ".riftonix-sync-state.json",
        )
    raise ValueError(f"Unsupported harness: {harness}")


def resolve_targets(target: str, from_hook: str | None, home: Path) -> list[str]:
    if from_hook:
        return [from_hook]
    if target == "all":
        return ["agy", "claude"]
    if target in ("agy", "claude"):
        return [target]
    if os.environ.get("PLUGIN_ROOT"):
        return ["agy"]
    if os.environ.get("CLAUDE_PLUGIN_ROOT"):
        return ["claude"]
    detected: list[str] = []
    if (home / ".gemini").exists():
        detected.append("agy")
    if (home / ".claude").exists():
        detected.append("claude")
    return detected or ["agy"]


def fetch_url(url: str, timeout: float, etag: str | None = None) -> FetchResult:
    headers = {"User-Agent": USER_AGENT}
    if etag:
        headers["If-None-Match"] = etag
    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=timeout) as resp:
            return FetchResult(
                status=resp.status,
                body=resp.read(),
                etag=resp.headers.get("ETag"),
            )
    except HTTPError as exc:
        if exc.code == 304:
            return FetchResult(status=304, body=None, etag=exc.headers.get("ETag") or etag)
        raise


def atomic_write_bytes(dest: Path, data: bytes, executable: bool = False) -> bool:
    if dest.exists() and dest.is_file():
        if dest.read_bytes() == data:
            if executable:
                dest.chmod(dest.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", dir=str(dest.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        mode = 0o755 if executable else 0o644
        tmp_path.chmod(mode)
        os.replace(tmp_path, dest)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise
    return True


def format_agy_rule(content: bytes, description: str) -> bytes:
    text = content.decode("utf-8")
    if text.startswith("---\n") or text.startswith("---\r\n"):
        return content
    desc_literal = json.dumps(description.strip() or "RiftOniX global rule")
    frontmatter = f"---\ntrigger: always_on\ndescription: {desc_literal}\n---\n\n"
    return (frontmatter + text).encode("utf-8")


def load_state(state_file: Path) -> dict[str, Any]:
    if not state_file.exists():
        return {}
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state_file: Path, state: dict[str, Any]) -> None:
    payload = (json.dumps(state, indent=2, sort_keys=True) + "\n").encode("utf-8")
    atomic_write_bytes(state_file, payload, executable=False)


def should_skip_by_ttl(
    state: dict[str, Any],
    paths: TargetPaths,
    base_url: str,
    ttl: int,
    sync_rules: bool,
    sync_skills: bool,
    now: float,
) -> bool:
    if ttl <= 0 or state.get("base_url") != base_url:
        return False
    last_sync = state.get("last_sync_ts")
    if not isinstance(last_sync, (int, float)) or (now - last_sync) >= ttl:
        return False
    if sync_rules and not state.get("managed_rules"):
        return False
    if sync_skills and not state.get("managed_skills"):
        return False
    if sync_rules and not paths.rules_dir.exists():
        return False
    if sync_skills and not paths.skills_dir.exists():
        return False
    return True


def is_executable_skill_file(rel_path: PurePosixPath) -> bool:
    return "scripts" in rel_path.parts and rel_path.suffix in (".sh", ".py")


def sync_rules_catalog(
    paths: TargetPaths,
    base_url: str,
    timeout: float,
    state: dict[str, Any],
    force: bool,
    dry_run: bool,
) -> tuple[int, int]:
    index_url = f"{base_url}/.well-known/rules/index.json"
    prev_etag = None if force else state.get("rules_etag")
    res = fetch_url(index_url, timeout=timeout, etag=prev_etag)
    if res.status == 304 and isinstance(state.get("rules_entries"), list):
        entries = state["rules_entries"]
    else:
        if res.status == 304:
            res = fetch_url(index_url, timeout=timeout)
        assert res.body is not None
        manifest = json.loads(res.body.decode("utf-8"))
        entries = manifest.get("rules", [])
        if not isinstance(entries, list):
            raise ValueError("Invalid rules/index.json: 'rules' must be a list")

    file_etags: dict[str, str] = dict(state.get("file_etags", {}))
    prev_managed = list(state.get("managed_rules", []))
    downloads: list[tuple[str, str, str, str, str | None]] = []
    new_managed: list[str] = []
    active_rule_remotes: set[str] = set()

    for entry in entries:
        name = safe_name(str(entry["name"]))
        rel_remote = str(safe_rel_path(str(entry["path"])))
        desc = str(entry.get("description", ""))
        filename = f"riftonix-{name}.md" if paths.harness == "agy" else f"{name}.md"
        safe_name(filename)
        dest = resolve_under(paths.rules_dir, filename)
        new_managed.append(filename)
        active_rule_remotes.add(rel_remote)
        req_etag = None if (force or not dest.exists()) else file_etags.get(rel_remote)
        downloads.append((filename, rel_remote, f"{base_url}/{rel_remote}", desc, req_etag))

    def _download(item: tuple[str, str, str, str, str | None]) -> tuple[str, str, FetchResult, str]:
        fname, rel_remote, url, desc, etag = item
        return fname, rel_remote, fetch_url(url, timeout=timeout, etag=etag), desc

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        results = list(pool.map(_download, downloads))

    written = 0
    for fname, rel_remote, fetched, desc in results:
        if fetched.etag:
            file_etags[rel_remote] = fetched.etag
        if fetched.status == 304:
            continue
        assert fetched.body is not None
        content = format_agy_rule(fetched.body, desc) if paths.harness == "agy" else fetched.body
        dest = resolve_under(paths.rules_dir, fname)
        if dry_run:
            log(f"[dry-run] write rule {dest}")
            written += 1
        elif atomic_write_bytes(dest, content, executable=False):
            written += 1

    pruned = 0
    keep = set(new_managed)
    for old_fname in prev_managed:
        if old_fname not in keep:
            try:
                old_path = resolve_under(paths.rules_dir, old_fname)
            except ValueError:
                continue
            if old_path.exists():
                if dry_run:
                    log(f"[dry-run] prune rule {old_path}")
                else:
                    old_path.unlink()
                pruned += 1

    if not dry_run:
        for k in [k for k in file_etags if k.startswith(".well-known/rules/") and k not in active_rule_remotes]:
            del file_etags[k]
        state["rules_etag"] = res.etag
        state["rules_entries"] = entries
        state["managed_rules"] = sorted(keep)
        state["file_etags"] = file_etags
    return written, pruned


def sync_skills_catalog(
    paths: TargetPaths,
    base_url: str,
    timeout: float,
    state: dict[str, Any],
    force: bool,
    dry_run: bool,
) -> tuple[int, int]:
    index_url = f"{base_url}/.well-known/skills/index.json"
    prev_managed = list(state.get("managed_skills", []))
    all_present = bool(prev_managed) and all((paths.skills_dir / s / "SKILL.md").exists() for s in prev_managed)
    prev_etag = None if (force or not all_present) else state.get("skills_etag")
    res = fetch_url(index_url, timeout=timeout, etag=prev_etag)
    if res.status == 304:
        return 0, 0
    assert res.body is not None

    manifest = json.loads(res.body.decode("utf-8"))
    entries = manifest.get("skills", [])
    if not isinstance(entries, list):
        raise ValueError("Invalid skills/index.json: 'skills' must be a list")

    file_etags: dict[str, str] = dict(state.get("file_etags", {}))
    download_jobs: list[tuple[str, PurePosixPath, str, str, str | None]] = []
    skill_files_map: dict[str, set[str]] = {}
    new_managed: list[str] = []
    active_skill_remotes: set[str] = set()

    for entry in entries:
        skill_name = safe_name(str(entry["name"]))
        entry_path = safe_rel_path(str(entry["path"]))
        remote_skill_dir = entry_path.parent
        files = entry.get("files") or ["SKILL.md"]
        new_managed.append(skill_name)
        skill_dir = resolve_under(paths.skills_dir, skill_name)
        rel_set: set[str] = set()
        for rel_str in files:
            rel_pure = safe_rel_path(str(rel_str))
            remote_posix = (remote_skill_dir / rel_pure).as_posix()
            dest = resolve_under(skill_dir, rel_pure.as_posix())
            rel_set.add(rel_pure.as_posix())
            active_skill_remotes.add(remote_posix)
            req_etag = None if (force or not dest.exists()) else file_etags.get(remote_posix)
            download_jobs.append((skill_name, rel_pure, remote_posix, f"{base_url}/{remote_posix}", req_etag))
        skill_files_map[skill_name] = rel_set

    def _download(
        job: tuple[str, PurePosixPath, str, str, str | None],
    ) -> tuple[str, PurePosixPath, str, FetchResult]:
        sname, rel_pure, remote_posix, url, etag = job
        return sname, rel_pure, remote_posix, fetch_url(url, timeout=timeout, etag=etag)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        fetched_items = list(pool.map(_download, download_jobs))

    written = 0
    for sname, rel_pure, remote_posix, fetched in fetched_items:
        if fetched.etag:
            file_etags[remote_posix] = fetched.etag
        if fetched.status == 304:
            continue
        assert fetched.body is not None
        skill_dir = resolve_under(paths.skills_dir, sname)
        dest = resolve_under(skill_dir, rel_pure.as_posix())
        executable = is_executable_skill_file(rel_pure)
        if dry_run:
            log(f"[dry-run] write skill file {dest}")
            written += 1
        elif atomic_write_bytes(dest, fetched.body, executable=executable):
            written += 1

    # Remove stale files inside managed skills when a skill's file list shrinks.
    if not dry_run:
        for sname, expected_rels in skill_files_map.items():
            skill_dir = resolve_under(paths.skills_dir, sname)
            if not skill_dir.exists():
                continue
            for existing in list(skill_dir.rglob("*")):
                if existing.is_file():
                    rel_posix = existing.relative_to(skill_dir).as_posix()
                    if rel_posix not in expected_rels:
                        existing.unlink()

    pruned = 0
    keep = set(new_managed)
    for old_skill in prev_managed:
        if old_skill not in keep:
            try:
                old_dir = resolve_under(paths.skills_dir, old_skill)
            except ValueError:
                continue
            if old_dir.exists():
                if dry_run:
                    log(f"[dry-run] prune skill {old_dir}")
                else:
                    shutil.rmtree(old_dir)
                pruned += 1

    if not dry_run:
        for k in [k for k in file_etags if k.startswith(".well-known/skills/") and k not in active_skill_remotes]:
            del file_etags[k]
        state["skills_etag"] = res.etag
        state["managed_skills"] = sorted(keep)
        state["file_etags"] = file_etags
    return written, pruned


def install_plugin(paths: TargetPaths, base_url: str, timeout: float, dry_run: bool) -> None:
    files = AGY_PLUGIN_FILES if paths.harness == "agy" else CLAUDE_PLUGIN_FILES
    plugin_base = f"{base_url}/.well-known/plugins/{PLUGIN_NAME}"
    for rel in files:
        dest = resolve_under(paths.plugin_dir, rel)
        url = f"{plugin_base}/{rel}"
        try:
            res = fetch_url(url, timeout=timeout)
            assert res.body is not None
            data = res.body
        except HTTPError as exc:
            if exc.code == 404 and rel == ".claude-plugin/plugin.json":
                # Fallback if static hosting omits nested dot-directories.
                root_manifest = fetch_url(f"{plugin_base}/plugin.json", timeout=timeout)
                assert root_manifest.body is not None
                parsed = json.loads(root_manifest.body.decode("utf-8"))
                synthesized = {
                    "name": parsed.get("name", PLUGIN_NAME),
                    "version": parsed.get("version", "1.0.0"),
                    "description": parsed.get("description", ""),
                    "repository": parsed.get("repository", ""),
                }
                data = (json.dumps(synthesized, indent=2) + "\n").encode("utf-8")
            else:
                raise
        executable = rel == "scripts/sync.py"
        if dry_run:
            log(f"[dry-run] install {dest}")
        else:
            atomic_write_bytes(dest, data, executable=executable)
    log(f"Installed plugin for {paths.harness} -> {paths.plugin_dir}")


def sync_target(
    paths: TargetPaths,
    base_url: str,
    ttl: int,
    timeout: float,
    force: bool,
    dry_run: bool,
    sync_rules: bool,
    sync_skills: bool,
) -> None:
    now = time.time()
    state = load_state(paths.state_file)
    if not force and not dry_run and should_skip_by_ttl(
        state, paths, base_url, ttl, sync_rules, sync_skills, now
    ):
        return

    rules_written = rules_pruned = 0
    skills_written = skills_pruned = 0

    if sync_rules:
        rules_written, rules_pruned = sync_rules_catalog(
            paths, base_url, timeout, state, force, dry_run
        )
    if sync_skills:
        skills_written, skills_pruned = sync_skills_catalog(
            paths, base_url, timeout, state, force, dry_run
        )

    if not dry_run:
        state["version"] = 1
        state["base_url"] = base_url
        state["last_sync_ts"] = int(now)
        save_state(paths.state_file, state)

    if rules_written or rules_pruned or skills_written or skills_pruned or force:
        log(
            f"Synced {paths.harness}: rules (+{rules_written}/-{rules_pruned}), "
            f"skills (+{skills_written}/-{skills_pruned})"
        )


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sync RiftOniX rules and skills into global agy and Claude Code directories."
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Install plugin files into global plugin directory and run initial sync.",
    )
    parser.add_argument(
        "--target",
        choices=("auto", "agy", "claude", "all"),
        default="auto",
        help="Target agent harness (default: auto).",
    )
    parser.add_argument(
        "--from-hook",
        choices=("agy", "claude"),
        default=None,
        help="Run in SessionStart hook mode (fail-open, harness-specific stdout).",
    )
    parser.add_argument(
        "--base-url",
        default=os.environ.get("RIFTONIX_SYNC_BASE_URL", DEFAULT_BASE_URL),
        help=f"Base URL serving /.well-known/ (default: {DEFAULT_BASE_URL}).",
    )
    parser.add_argument(
        "--ttl",
        type=int,
        default=int(os.environ.get("RIFTONIX_SYNC_TTL", str(DEFAULT_TTL))),
        help=f"Cache TTL in seconds (default: {DEFAULT_TTL}).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"HTTP timeout in seconds (default: {DEFAULT_TIMEOUT}).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Ignore TTL and ETag cache and force re-sync.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report planned actions without writing files.",
    )
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--rules-only", action="store_true", help="Sync only rules.")
    scope.add_argument("--skills-only", action="store_true", help="Sync only skills.")
    parser.add_argument(
        "--home",
        type=Path,
        default=None,
        help="Override home directory (primarily for testing).",
    )
    return parser.parse_args(argv)


def emit_hook_stdout(from_hook: str | None) -> None:
    if from_hook == "agy":
        print("{}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        base_url = validate_base_url(args.base_url)
        home = args.home.expanduser().resolve() if args.home else Path.home()
        targets = resolve_targets(args.target, args.from_hook, home)
        sync_rules = not args.skills_only
        sync_skills = not args.rules_only
        force = args.force or args.install

        for harness in targets:
            paths = get_target_paths(harness, home)
            if args.install:
                install_plugin(paths, base_url, args.timeout, args.dry_run)
            sync_target(
                paths=paths,
                base_url=base_url,
                ttl=args.ttl,
                timeout=args.timeout,
                force=force,
                dry_run=args.dry_run,
                sync_rules=sync_rules,
                sync_skills=sync_skills,
            )
    except (URLError, HTTPError, TimeoutError, OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        log(f"Sync failed: {exc}")
        if args.from_hook:
            emit_hook_stdout(args.from_hook)
            return 0
        return 1

    emit_hook_stdout(args.from_hook)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
