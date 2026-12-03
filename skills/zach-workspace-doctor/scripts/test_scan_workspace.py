#!/usr/bin/env python3
"""Unit tests for scan_workspace.py (stdlib unittest, zero side effects)."""

from __future__ import annotations

import json
import os
import tempfile
import time
import unittest
from pathlib import Path

from scan_workspace import scan_environment


class ScanWorkspaceTest(unittest.TestCase):
    def test_single_client_clean_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            ws = home / "workspace"
            (home / ".claude").mkdir(parents=True)
            ws.mkdir(parents=True)
            (home / ".claude" / "CLAUDE.md").write_text("# Global rule\nKeep answers concise.\n", encoding="utf-8")
            (ws / "CLAUDE.md").write_text("# Project rule\nRun tests before commit.\n", encoding="utf-8")

            report = scan_environment(workspace=ws, home=home)
            self.assertEqual(report["detected_clients"], ["claude"])
            self.assertEqual(report["Recommended_convergence_mode"], "single_file_under_50_lines")
            self.assertEqual(report["potential_plaintext_secret_locations"], [])

    def test_secret_redaction_and_symlink_dedup_and_stale_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            ws = home / "multi_ws"
            (home / ".claude" / "skills").mkdir(parents=True)
            (home / ".codex" / "skills").mkdir(parents=True)
            (home / ".agents" / "skills" / "demo-heavy-skill" / "scripts").mkdir(parents=True)
            (ws / "sub_repo" / ".git").mkdir(parents=True)

            # Canonical skill > 180 lines, linked into .claude and .codex
            skill_body = "\n".join(["# Line"] * 210) + "\n"
            canon_skill = home / ".agents" / "skills" / "demo-heavy-skill"
            (canon_skill / "SKILL.md").write_text(skill_body, encoding="utf-8")
            os.symlink(canon_skill, home / ".claude" / "skills" / "demo-heavy-skill")
            os.symlink(canon_skill, home / ".codex" / "skills" / "demo-heavy-skill")

            # Stale NOW.md (90 days ago)
            now_md = ws / "NOW.md"
            now_md.write_text("# Old sprint notes\n", encoding="utf-8")
            old_ts = time.time() - 90 * 86400
            os.utime(now_md, (old_ts, old_ts))

            # MCP JSON with fake secret string — value MUST NEVER appear in output
            fake_secret = "SUPER_SENSITIVE_VALUE_987654321"
            (ws / ".mcp.json").write_text(
                json.dumps(
                    {
                        "mcpServers": {
                            "alpha": {"command": "npx", "env": {"ALPHA_API_KEY": fake_secret}},
                            "beta": {"command": "npx", "env": {"BETA_KEY": "${BETA_KEY}"}},
                        }
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )

            report = scan_environment(workspace=ws, home=home)
            serialized = json.dumps(report, ensure_ascii=False)

            # Secret value must never leak into serialized report
            self.assertNotIn(fake_secret, serialized)
            self.assertEqual(len(report["potential_plaintext_secret_locations"]), 1)
            self.assertEqual(report["potential_plaintext_secret_locations"][0]["field"], "ALPHA_API_KEY")

            # Symlinks deduplicated to 1 unique skill
            self.assertEqual(report["skills_summary"]["total_discovered_entries"], 3)
            self.assertEqual(report["skills_summary"]["unique_skill_files"], 1)
            self.assertEqual(report["skills_summary"]["unique_over_180_lines_count"], 1)
            self.assertEqual(report["skills_summary"]["unique_with_scripts_dir"], 1)

            # Stale file & nested git subrepo detected
            self.assertEqual(len(report["stale_rule_files_over_60d"]), 1)
            self.assertEqual(report["nested_git_subrepos"], ["~/multi_ws/sub_repo"])
            self.assertEqual(report["Recommended_convergence_mode"], "global_baseline_plus_existing_subrepos")


if __name__ == "__main__":
    unittest.main()
