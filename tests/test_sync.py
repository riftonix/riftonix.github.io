"""Unit and local mock-HTTP tests for static/.well-known/plugins/riftonix-sync/scripts/sync.py."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SYNC_SCRIPT = REPO_ROOT / "static" / ".well-known" / "plugins" / "riftonix-sync" / "scripts" / "sync.py"

SPEC = importlib.util.spec_from_file_location("riftonix_sync", SYNC_SCRIPT)
assert SPEC and SPEC.loader
sync_mod = importlib.util.module_from_spec(SPEC)
sys.modules["riftonix_sync"] = sync_mod
SPEC.loader.exec_module(sync_mod)


class MockServer:
    """In-process HTTP server supporting mutable routes, ETags, and request counting."""

    def __init__(self) -> None:
        self.routes: dict[str, tuple[bytes, str]] = {}
        self.requests: list[str] = []
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), self._make_handler())
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def _make_handler(self) -> type[BaseHTTPRequestHandler]:
        parent = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                parent.requests.append(self.path)
                item = parent.routes.get(self.path)
                if item is None:
                    self.send_response(404)
                    self.end_headers()
                    return
                body, etag = item
                if self.headers.get("If-None-Match") == etag:
                    self.send_response(304)
                    self.send_header("ETag", etag)
                    self.end_headers()
                    return
                self.send_response(200)
                self.send_header("ETag", etag)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:
                return

        return Handler

    @property
    def base_url(self) -> str:
        host, port = self._server.server_address
        return f"http://{host}:{port}"

    def set_route(self, path: str, content: str | bytes, etag: str) -> None:
        raw = content.encode("utf-8") if isinstance(content, str) else content
        self.routes[path] = (raw, etag)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()


class TestSyncPlugin(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name)
        self.server = MockServer()
        self._populate_default_routes()
        self.server.start()

    def tearDown(self) -> None:
        self.server.stop()
        self.tmp.cleanup()

    def _populate_default_routes(self) -> None:
        rules_index = {
            "rules": [
                {
                    "name": "common",
                    "description": "Core baseline rules",
                    "path": ".well-known/rules/common.md",
                    "files": ["common.md"],
                },
                {
                    "name": "coding",
                    "description": "Coding discipline",
                    "path": ".well-known/rules/coding.md",
                    "files": ["coding.md"],
                },
            ]
        }
        skills_index = {
            "skills": [
                {
                    "name": "demo-skill",
                    "description": "Demo skill",
                    "path": ".well-known/skills/demo-skill/SKILL.md",
                    "files": ["SKILL.md", "scripts/check.sh"],
                }
            ]
        }
        self.server.set_route("/.well-known/rules/index.json", json.dumps(rules_index), '"rules-v1"')
        self.server.set_route("/.well-known/rules/common.md", "# Common Rules\n\nBody.\n", '"c-v1"')
        self.server.set_route("/.well-known/rules/coding.md", "# Coding Rules\n\nBody.\n", '"co-v1"')
        self.server.set_route("/.well-known/skills/index.json", json.dumps(skills_index), '"skills-v1"')
        self.server.set_route(
            "/.well-known/skills/demo-skill/SKILL.md",
            "---\nname: demo-skill\ndescription: Demo\n---\n# Demo\n",
            '"ds-v1"',
        )
        self.server.set_route(
            "/.well-known/skills/demo-skill/scripts/check.sh",
            "#!/bin/sh\necho ok\n",
            '"sc-v1"',
        )
        plugin_dir = REPO_ROOT / "static" / ".well-known" / "plugins" / "riftonix-sync"
        for rel in (
            "plugin.json",
            "hooks.json",
            ".claude-plugin/plugin.json",
            "hooks/hooks.json",
            "scripts/sync.py",
            "README.md",
        ):
            self.server.set_route(
                f"/.well-known/plugins/riftonix-sync/{rel}",
                (plugin_dir / rel).read_bytes(),
                f'"{rel}-v1"',
            )

    def _run_main(self, argv: list[str]) -> tuple[int, str, str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        old_out, old_err = sys.stdout, sys.stderr
        try:
            sys.stdout, sys.stderr = out_buf, err_buf
            code = sync_mod.main(argv)
        finally:
            sys.stdout, sys.stderr = old_out, old_err
        return code, out_buf.getvalue(), err_buf.getvalue()

    def test_agy_rule_frontmatter_and_skill_exec_bit(self) -> None:
        code, out, _ = self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
        ])
        self.assertEqual(code, 0)
        self.assertEqual(out, "")

        rule_path = self.home / ".gemini" / "config" / "rules" / "riftonix-common.md"
        self.assertTrue(rule_path.exists())
        text = rule_path.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\ntrigger: always_on\ndescription: \"Core baseline rules\"\n---\n\n"))
        self.assertIn("# Common Rules", text)

        script_path = self.home / ".gemini" / "config" / "skills" / "demo-skill" / "scripts" / "check.sh"
        self.assertTrue(script_path.exists())
        self.assertTrue(bool(script_path.stat().st_mode & stat.S_IXUSR))

    def test_claude_plain_markdown_rules(self) -> None:
        code, _, _ = self._run_main([
            "--target", "claude",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
        ])
        self.assertEqual(code, 0)
        rule_path = self.home / ".claude" / "rules" / "riftonix" / "common.md"
        self.assertEqual(rule_path.read_text(encoding="utf-8"), "# Common Rules\n\nBody.\n")
        skill_path = self.home / ".claude" / "skills" / "demo-skill" / "SKILL.md"
        self.assertTrue(skill_path.exists())

    def test_ttl_skip_and_etag_304(self) -> None:
        self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
            "--ttl", "3600",
        ])
        self.server.requests.clear()

        # Within TTL -> zero HTTP requests
        code, _, _ = self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
            "--ttl", "3600",
        ])
        self.assertEqual(code, 0)
        self.assertEqual(self.server.requests, [])

        # TTL expired (ttl=0) -> rules checked via conditional GET (304), skills index 304 skips skill files
        code, _, _ = self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
            "--ttl", "0",
        ])
        self.assertEqual(code, 0)
        self.assertEqual(
            set(self.server.requests),
            {
                "/.well-known/rules/index.json",
                "/.well-known/rules/common.md",
                "/.well-known/rules/coding.md",
                "/.well-known/skills/index.json",
            },
        )

    def test_content_updates_detected_without_index_changes(self) -> None:
        self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
        ])

        # Edit common.md body without touching rules/index.json (still returns 304).
        self.server.set_route("/.well-known/rules/common.md", "# Common Rules\n\nUpdated body.\n", '"c-v2"')
        # Simulate site redeploy refreshing skills/index.json ETag with identical JSON body, plus updated SKILL.md.
        skills_body, _ = self.server.routes["/.well-known/skills/index.json"]
        self.server.set_route("/.well-known/skills/index.json", skills_body, '"skills-v1-redeploy"')
        self.server.set_route(
            "/.well-known/skills/demo-skill/SKILL.md",
            "---\nname: demo-skill\ndescription: Demo\n---\n# Updated Demo\n",
            '"ds-v2"',
        )

        code, _, _ = self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
            "--ttl", "0",
        ])
        self.assertEqual(code, 0)
        self.assertIn(
            "Updated body.",
            (self.home / ".gemini" / "config" / "rules" / "riftonix-common.md").read_text(encoding="utf-8"),
        )
        self.assertIn(
            "# Updated Demo",
            (self.home / ".gemini" / "config" / "skills" / "demo-skill" / "SKILL.md").read_text(encoding="utf-8"),
        )

    def test_pruning_removes_only_managed_items(self) -> None:
        # Create unmanaged user rule and skill
        user_rule = self.home / ".gemini" / "config" / "rules" / "my-local-rule.md"
        user_rule.parent.mkdir(parents=True, exist_ok=True)
        user_rule.write_text("---\ntrigger: always_on\n---\n# Mine\n", encoding="utf-8")

        user_skill = self.home / ".gemini" / "config" / "skills" / "my-local-skill" / "SKILL.md"
        user_skill.parent.mkdir(parents=True, exist_ok=True)
        user_skill.write_text("---\nname: my-local-skill\ndescription: Mine\n---\n", encoding="utf-8")

        self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
        ])

        # Remove coding rule and demo-skill from remote manifests
        self.server.set_route(
            "/.well-known/rules/index.json",
            json.dumps({
                "rules": [
                    {
                        "name": "common",
                        "description": "Core baseline rules",
                        "path": ".well-known/rules/common.md",
                        "files": ["common.md"],
                    }
                ]
            }),
            '"rules-v2"',
        )
        self.server.set_route(
            "/.well-known/skills/index.json",
            json.dumps({"skills": []}),
            '"skills-v2"',
        )

        code, _, _ = self._run_main([
            "--target", "agy",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
            "--ttl", "0",
        ])
        self.assertEqual(code, 0)
        self.assertFalse((self.home / ".gemini" / "config" / "rules" / "riftonix-coding.md").exists())
        self.assertFalse((self.home / ".gemini" / "config" / "skills" / "demo-skill").exists())
        self.assertTrue(user_rule.exists())
        self.assertTrue(user_skill.exists())

    def test_install_both_targets_and_claude_dotdir_fallback(self) -> None:
        # Simulate static hosting omitting .claude-plugin/plugin.json
        del self.server.routes["/.well-known/plugins/riftonix-sync/.claude-plugin/plugin.json"]

        code, _, _ = self._run_main([
            "--install",
            "--target", "all",
            "--base-url", self.server.base_url,
            "--home", str(self.home),
        ])
        self.assertEqual(code, 0)

        agy_plugin = self.home / ".gemini" / "config" / "plugins" / "riftonix-sync"
        self.assertTrue((agy_plugin / "plugin.json").exists())
        self.assertTrue((agy_plugin / "hooks.json").exists())
        self.assertTrue((agy_plugin / "scripts" / "sync.py").exists())
        self.assertFalse((agy_plugin / ".claude-plugin").exists())

        claude_plugin = self.home / ".claude" / "plugins" / "riftonix-sync"
        self.assertTrue((claude_plugin / ".claude-plugin" / "plugin.json").exists())
        self.assertTrue((claude_plugin / "hooks" / "hooks.json").exists())
        self.assertTrue((claude_plugin / "scripts" / "sync.py").exists())
        self.assertFalse((claude_plugin / "hooks.json").exists())

        # Initial sync already populated rules & skills
        self.assertTrue((self.home / ".gemini" / "config" / "rules" / "riftonix-common.md").exists())
        self.assertTrue((self.home / ".claude" / "rules" / "riftonix" / "common.md").exists())

    def test_hook_mode_fail_open_offline(self) -> None:
        dead_url = "http://127.0.0.1:1"

        code_agy, out_agy, err_agy = self._run_main([
            "--from-hook", "agy",
            "--base-url", dead_url,
            "--timeout", "1",
            "--home", str(self.home),
        ])
        self.assertEqual(code_agy, 0)
        self.assertEqual(out_agy.strip(), "{}")
        self.assertIn("Sync failed", err_agy)

        code_claude, out_claude, err_claude = self._run_main([
            "--from-hook", "claude",
            "--base-url", dead_url,
            "--timeout", "1",
            "--home", str(self.home),
        ])
        self.assertEqual(code_claude, 0)
        self.assertEqual(out_claude, "")
        self.assertIn("Sync failed", err_claude)

    def test_path_traversal_rejected(self) -> None:
        with self.assertRaises(ValueError):
            sync_mod.safe_rel_path("../escape.md")
        with self.assertRaises(ValueError):
            sync_mod.safe_rel_path("/etc/passwd")
        with self.assertRaises(ValueError):
            sync_mod.safe_name("../evil")

    def test_cli_subprocess_hook_contract(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(SYNC_SCRIPT),
                "--from-hook", "agy",
                "--base-url", self.server.base_url,
                "--home", str(self.home),
            ],
            input="{}",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.strip(), "{}")


if __name__ == "__main__":
    unittest.main()
