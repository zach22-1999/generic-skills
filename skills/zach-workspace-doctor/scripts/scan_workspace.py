#!/usr/bin/env python3
"""Read-only workspace & multi-Agent harness scanner (Python 3.10+ stdlib only).

Counts startup rule size, stale files, configured MCP entries, symlink-deduped
Skills, nested Git sub-repositories, and potential plaintext secret locations
(reporting file + line + key name ONLY, never echoing secret values).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import time
from pathlib import Path
from typing import Any

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover
    tomllib = None  # type: ignore[assignment]


CLIENT_DIRS = {
    "claude": ".claude",
    "codex_cli": ".codex",
    "gemini": ".gemini",
    "cursor": ".cursor",
    "windsurf": ".windsurf",
    "kiro": ".kiro",
    "shared_agents": ".agents",
}

RULE_FILENAMES = (
    "CLAUDE.md",
    "AGENTS.md",
    "GEMINI.md",
    "NOW.md",
    "TODO.md",
    "PROJECT_STATUS.md",
    ".cursorrules",
    ".windsurfrules",
)

SECRET_LINE_RE = re.compile(
    r"""(?ix)
    (?:
        ["']?(?P<field>[A-Za-z0-9_]*(?:api[_-]?key|secret|token|password|passwd|access[_-]?key)[A-Za-z0-9_]*)["']?
        \s*[:=]\s*
        ["']?(?P<val>[^"'\s,#}{]{8,})["']?
    )
    |
    (?P<prefix>\bsk-[A-Za-z0-9_-]{16,}\b)
    """
)

PLACEHOLDER_HINTS = (
    "your_",
    "your-",
    "example",
    "replace",
    "placeholder",
    "xxx",
    "<",
    "${",
    "$env",
    "env.",
    "process.env",
    "os.environ",
    "none",
    "null",
    "true",
    "false",
)


def display_path(path: Path, home: Path) -> str:
    try:
        rel = path.relative_to(home)
        return f"~/{rel.as_posix()}"
    except ValueError:
        return path.as_posix()


def safe_read_text(path: Path, max_bytes: int = 2_000_000) -> str:
    try:
        if path.stat().st_size > max_bytes:
            return ""
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def scan_secret_locations(path: Path, home: Path) -> list[dict[str, Any]]:
    """Return file + line + field name only. Never include secret values."""
    text = safe_read_text(path)
    if not text:
        return []
    hits: list[dict[str, Any]] = []
    shown = display_path(path, home)
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "//")):
            continue
        match = SECRET_LINE_RE.search(line)
        if not match:
            continue
        val = (match.group("val") or match.group("prefix") or "").strip()
        lowered = val.lower()
        if any(hint in lowered for hint in PLACEHOLDER_HINTS):
            continue
        field = match.group("field") or "token_prefix"
        hits.append({"path": shown, "line": idx, "field": field})
    return hits


def inspect_rule_file(path: Path, home: Path, now_ts: float) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    text = safe_read_text(path)
    try:
        stat = path.stat()
    except OSError:
        return None
    days_old = round((now_ts - stat.st_mtime) / 86400.0, 1)
    lines = text.splitlines()
    non_empty = [ln.strip() for ln in lines if ln.strip()]
    unique_non_empty = len(set(non_empty))
    duplicate_lines = max(0, len(non_empty) - unique_non_empty)
    return {
        "path": display_path(path, home),
        "lines": len(lines),
        "chars": len(text),
        "days_since_modified": days_old,
        "stale_over_60d": days_old > 60.0,
        "duplicate_non_empty_lines": duplicate_lines,
    }


def parse_json_mcp_file(path: Path, home: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    text = safe_read_text(path)
    if not text:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {
            "path": display_path(path, home),
            "parse_error": True,
            "server_count": 0,
            "servers": [],
        }
    servers: list[str] = []
    if isinstance(data, dict):
        mcp_obj = data.get("mcpServers") or data.get("servers")
        if isinstance(mcp_obj, dict):
            servers.extend(sorted(str(k) for k in mcp_obj.keys()))
    return {
        "path": display_path(path, home),
        "parse_error": False,
        "server_count": len(servers),
        "servers": servers,
    }


def parse_toml_mcp_file(path: Path, home: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    text = safe_read_text(path)
    if not text:
        return None
    servers: list[str] = []
    if tomllib is not None:
        try:
            data = tomllib.loads(text)
            mcp_obj = data.get("mcp_servers")
            if isinstance(mcp_obj, dict):
                servers.extend(sorted(str(k) for k in mcp_obj.keys()))
        except Exception:
            for match in re.finditer(r"^\[mcp_servers\.([^\].\s]+)\]", text, re.M):
                servers.append(match.group(1))
    else:
        for match in re.finditer(r"^\[mcp_servers\.([^\].\s]+)\]", text, re.M):
            servers.append(match.group(1))
    servers = sorted(set(servers))
    return {
        "path": display_path(path, home),
        "parse_error": False,
        "server_count": len(servers),
        "servers": servers,
    }


def collect_skills(skill_roots: list[tuple[str, Path]], home: Path) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    unique_by_realpath: dict[str, dict[str, Any]] = {}

    for scope, root in skill_roots:
        if not root.is_dir():
            continue
        try:
            children = sorted(root.iterdir())
        except OSError:
            continue
        for child in children:
            skill_md = child / "SKILL.md"
            if not (child.is_dir() or child.is_symlink()) or not skill_md.is_file():
                continue
            is_link = child.is_symlink() or skill_md.is_symlink()
            try:
                resolved = str(skill_md.resolve())
            except OSError:
                resolved = str(skill_md)
            text = safe_read_text(skill_md)
            lines = len(text.splitlines())
            chars = len(text)
            digest = hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()[:12]
            has_scripts = (child / "scripts").is_dir()
            entry = {
                "scope": scope,
                "name": child.name,
                "path": display_path(skill_md, home),
                "is_symlink": is_link,
                "lines": lines,
                "chars": chars,
                "over_180_lines": lines > 180,
                "has_scripts_dir": has_scripts,
                "sha256_12": digest,
            }
            entries.append(entry)
            if resolved not in unique_by_realpath:
                unique_by_realpath[resolved] = entry

    unique_list = list(unique_by_realpath.values())
    bloated = [
        {"name": item["name"], "path": item["path"], "lines": item["lines"], "has_scripts_dir": item["has_scripts_dir"]}
        for item in sorted(unique_list, key=lambda x: x["lines"], reverse=True)
        if item["over_180_lines"]
    ]
    with_scripts = sum(1 for item in unique_list if item["has_scripts_dir"])
    return {
        "total_discovered_entries": len(entries),
        "unique_skill_files": len(unique_list),
        "symlinked_entries": sum(1 for item in entries if item["is_symlink"]),
        "unique_with_scripts_dir": with_scripts,
        "unique_over_180_lines_count": len(bloated),
        "over_180_lines_top": bloated[:20],
    }


def scan_environment(workspace: Path, home: Path) -> dict[str, Any]:
    now_ts = time.time()
    detected_clients: list[str] = []
    global_rule_files: list[dict[str, Any]] = []
    mcp_configs: list[dict[str, Any]] = []
    secret_Alerts: list[dict[str, Any]] = []
    skill_roots: list[tuple[str, Path]] = []
    hook_configs: list[str] = []

    for client_name, rel_dir in CLIENT_DIRS.items():
        cdir = home / rel_dir
        if cdir.is_dir():
            detected_clients.append(client_name)
            for fname in ("CLAUDE.md", "AGENTS.md", "GEMINI.md"):
                info = inspect_rule_file(cdir / fname, home, now_ts)
                if info:
                    global_rule_files.append(info)
            if (cdir / "skills").is_dir():
                skill_roots.append((f"global:{client_name}", cdir / "skills"))
            for settings_name in ("settings.json", "settings.local.json", "hooks.json"):
                spath = cdir / settings_name
                if spath.is_file():
                    text = safe_read_text(spath)
                    if '"hooks"' in text:
                        hook_configs.append(display_path(spath, home))
                    secret_Alerts.extend(scan_secret_locations(spath, home))

    # Global MCP config candidates
    for json_candidate in (
        home / ".claude.json",
        home / ".cursor" / "mcp.json",
        home / ".gemini" / "settings.json",
        home / ".gemini" / "antigravity" / "mcp_config.json",
        home / ".codeium" / "windsurf" / "mcp_config.json",
    ):
        parsed = parse_json_mcp_file(json_candidate, home)
        if parsed and (parsed["server_count"] > 0 or parsed["parse_error"]):
            mcp_configs.append(parsed)
        if json_candidate.is_file():
            secret_Alerts.extend(scan_secret_locations(json_candidate, home))

    toml_candidate = home / ".codex" / "config.toml"
    parsed_toml = parse_toml_mcp_file(toml_candidate, home)
    if parsed_toml and parsed_toml["server_count"] > 0:
        mcp_configs.append(parsed_toml)
    if toml_candidate.is_file():
        secret_Alerts.extend(scan_secret_locations(toml_candidate, home))

    # Workspace & immediate child directories
    workspace_rule_files: list[dict[str, Any]] = []
    nested_git_repos: list[str] = []

    if workspace.is_dir():
        for fname in RULE_FILENAMES:
            info = inspect_rule_file(workspace / fname, home, now_ts)
            if info:
                workspace_rule_files.append(info)
        for extra_rule in sorted((workspace / ".cursor" / "rules").glob("*.mdc")) if (workspace / ".cursor" / "rules").is_dir() else []:
            info = inspect_rule_file(extra_rule, home, now_ts)
            if info:
                workspace_rule_files.append(info)
        for extra_steer in sorted((workspace / ".kiro" / "steering").glob("*.md")) if (workspace / ".kiro" / "steering").is_dir() else []:
            info = inspect_rule_file(extra_steer, home, now_ts)
            if info:
                workspace_rule_files.append(info)

        ws_mcp = parse_json_mcp_file(workspace / ".mcp.json", home)
        if ws_mcp:
            mcp_configs.append(ws_mcp)
            secret_Alerts.extend(scan_secret_locations(workspace / ".mcp.json", home))

        for ws_settings in (
            workspace / ".claude" / "settings.json",
            workspace / ".claude" / "settings.local.json",
        ):
            if ws_settings.is_file():
                if '"hooks"' in safe_read_text(ws_settings):
                    hook_configs.append(display_path(ws_settings, home))
                secret_Alerts.extend(scan_secret_locations(ws_settings, home))

        for ws_skill_dir in (workspace / "skills", workspace / ".claude" / "skills", workspace / ".agents" / "skills"):
            if ws_skill_dir.is_dir():
                skill_roots.append(("workspace:root", ws_skill_dir))

        try:
            children = sorted(workspace.iterdir())
        except OSError:
            children = []

        for child in children:
            if not child.is_dir() or child.name.startswith(".") or child.name in {"node_modules", "venv", "__pycache__"}:
                continue
            if (child / ".git").exists():
                nested_git_repos.append(display_path(child, home))
            for fname in ("CLAUDE.md", "AGENTS.md", "GEMINI.md", "NOW.md", "PROJECT_STATUS.md"):
                info = inspect_rule_file(child / fname, home, now_ts)
                if info:
                    workspace_rule_files.append(info)
            child_mcp = parse_json_mcp_file(child / ".mcp.json", home)
            if child_mcp:
                mcp_configs.append(child_mcp)
                secret_Alerts.extend(scan_secret_locations(child / ".mcp.json", home))
            if (child / "skills").is_dir():
                skill_roots.append((f"workspace:{child.name}", child / "skills"))

    skills_summary = collect_skills(skill_roots, home)
    startup_Global_chars = sum(item["chars"] for item in global_rule_files)
    root_rule_chars = sum(
        item["chars"]
        for item in workspace_rule_files
        if item["path"].count("/") <= display_path(workspace, home).count("/") + 1
    )

    # Deduplicate secret alerts
    seen_secrets: set[tuple[str, int, str]] = set()
    dedup_secrets: list[dict[str, Any]] = []
    for item in secret_Alerts:
        key = (item["path"], item["line"], item["field"])
        if key not in seen_secrets:
            seen_secrets.add(key)
            dedup_secrets.append(item)

    return {
        "workspace": display_path(workspace, home),
        "detected_clients": detected_clients,
        "detected_client_count": len(detected_clients),
        "Recommended_convergence_mode": (
            "single_file_under_50_lines"
            if len(detected_clients) <= 1 and len(nested_git_repos) == 0
            else (
                "shared_baseline_across_clients"
                if len(nested_git_repos) == 0
                else "global_baseline_plus_existing_subrepos"
            )
        ),
        "startup_burden_estimate": {
            "global_rule_files_total_chars": startup_Global_chars,
            "workspace_root_rule_files_chars": root_rule_chars,
            "configured_mcp_server_entries_total": sum(cfg["server_count"] for cfg in mcp_configs),
        },
        "global_rule_files": global_rule_files,
        "workspace_rule_files": workspace_rule_files,
        "stale_rule_files_over_60d": [
            item for item in (global_rule_files + workspace_rule_files) if item["stale_over_60d"]
        ],
        "mcp_configs": mcp_configs,
        "skills_summary": skills_summary,
        "nested_git_subrepos": nested_git_repos,
        "hook_config_files": hook_configs,
        "potential_plaintext_secret_locations": dedup_secrets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only multi-Agent workspace harness scanner.")
    parser.add_argument(
        "--workspace",
        default=".",
        help="Target workspace directory to inspect (default: current directory).",
    )
    parser.add_argument(
        "--home",
        default=None,
        help="Optional home directory override (used for isolated unit testing).",
    )
    args = parser.parse_args()

    home = Path(args.home).expanduser().resolve() if args.home else Path.home().resolve()
    workspace = Path(args.workspace).expanduser().resolve()
    report = scan_environment(workspace=workspace, home=home)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
