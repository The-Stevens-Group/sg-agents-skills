#!/usr/bin/env python3
"""Check the packaging and the rules for what can go in this public repo."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGIN = REPO
PLUGIN_PATH = "./"
MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    "gemini-extension.json",
)
VERSION_MANIFEST = ".codex-plugin/plugin.json"
LEGACY_VERSION_MANIFEST = "plugins/stevens/.codex-plugin/plugin.json"

# Tools that exist in only one agent. Skills have to work in all of them.
AGENT_ONLY_TOOLS = re.compile(r"\b(AskUserQuestion|EnterWorktree|ExitWorktree)\b")
# This repo is public, so machine addresses stay out. Loopback addresses are fine.
IPV4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
ALLOWED_IPS = {"127.0.0.1", "0.0.0.0"}
# Skill-relative files named in backticks, such as `handoff-template.md`.
SKILL_FILE_REF = re.compile(r"`([\w-]+\.md)`")
TEXT_SUFFIXES = {".md", ".json", ".yml", ".yaml", ".sh", ".py", ".toml", ""}
# The group's own skills stay short. Copied skills, which carry their own licence file, are exempt.
MAX_SKILL_WORDS = 400

failures: list[str] = []


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return {}
    fields = {}
    for line in lines[1 : lines.index("---", 1)]:
        key, separator, value = line.partition(":")
        if separator:
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            fields[key.strip()] = value
    return fields


def parse_version(value: str) -> tuple[int, int, int]:
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.0", value):
        raise ValueError("version must be major.minor.0 (no patch-only releases)")
    major, minor, patch = value.split(".")
    return int(major), int(minor), int(patch)


def read_manifest_at_ref(base: str) -> dict:
    last_error: subprocess.CalledProcessError | None = None
    for candidate in (VERSION_MANIFEST, LEGACY_VERSION_MANIFEST):
        try:
            raw = subprocess.check_output(
                ["git", "show", f"{base}:{candidate}"],
                cwd=REPO,
                stderr=subprocess.DEVNULL,
                text=True,
            )
            return json.loads(raw)
        except subprocess.CalledProcessError as error:
            last_error = error
    assert last_error is not None
    raise last_error


def check_version_bump(base: str) -> None:
    previous = read_manifest_at_ref(base)
    # Releases before versioned manifests used the repository's v0.1.0 tag.
    old = parse_version(previous.get("version", "0.1.0"))
    new = parse_version(load_json(REPO / VERSION_MANIFEST)["version"])
    if not (new == (old[0], old[1] + 1, 0) or new == (old[0] + 1, 0, 0)):
        failures.append(f"bump the minor or major version from {'.'.join(map(str, old))}")


def check_packaging() -> None:
    claude_market = load_json(REPO / ".claude-plugin" / "marketplace.json")
    codex_market = load_json(REPO / ".agents" / "plugins" / "marketplace.json")
    if claude_market["name"] != codex_market["name"]:
        failures.append("the Claude and Codex marketplaces must have the same name")
    if claude_market["plugins"][0]["source"] != PLUGIN_PATH:
        failures.append(f"the Claude marketplace must point at {PLUGIN_PATH}")
    if codex_market["plugins"][0]["source"]["path"] != PLUGIN_PATH:
        failures.append(f"the Codex marketplace must point at {PLUGIN_PATH}")

    manifests: dict[str, dict] = {}
    for rel_path in MANIFESTS:
        manifest = PLUGIN / rel_path
        if not manifest.exists():
            failures.append(f"{rel_path}: missing manifest")
            continue
        data = load_json(manifest)
        manifests[rel_path] = data
        if data.get("name") != "stevens":
            failures.append(f"{rel_path}: the plugin/extension must be named stevens")
        try:
            parse_version(data.get("version", ""))
        except ValueError as error:
            failures.append(f"{rel_path}: {error}")

    versions = {data.get("version") for data in manifests.values()}
    if len(versions) > 1:
        failures.append("all plugin/extension manifests must have the same version")

    codex = manifests.get(".codex-plugin/plugin.json", {})
    if codex and codex.get("skills") != "./skills/":
        failures.append(".codex-plugin/plugin.json: skills must point at ./skills/")

    gemini = manifests.get("gemini-extension.json", {})
    if gemini:
        if not gemini.get("description"):
            failures.append("gemini-extension.json: needs a description")
        context_file = gemini.get("contextFileName")
        if context_file and not (PLUGIN / context_file).exists():
            failures.append(f"gemini-extension.json: contextFileName points to missing file, {context_file}")

    if (REPO / "plugins").exists():
        failures.append("plugins/: keep one canonical skill tree at skills/ instead of duplicating under plugins/")

    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    current_version = codex.get("version")
    if current_version and not changelog.startswith(f"# Changelog\n\n## {current_version}\n"):
        failures.append("CHANGELOG.md must begin with the current version")


def check_skills() -> None:
    skill_dirs = sorted(path for path in (PLUGIN / "skills").iterdir() if path.is_dir())
    if not skill_dirs:
        failures.append("no skills found")
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            failures.append(f"{skill_dir.name}: missing SKILL.md")
            continue
        text = skill_file.read_text(encoding="utf-8")
        fields = frontmatter(text)
        words = len(text.split())
        copied = any(skill_dir.glob("LICENSE*"))
        if words > MAX_SKILL_WORDS and not copied:
            failures.append(f"{skill_dir.name}: SKILL.md has {words} words; keep the group's own skills under {MAX_SKILL_WORDS}")
        if fields.get("name") != skill_dir.name:
            failures.append(f"{skill_dir.name}: frontmatter name must match its folder")
        if not fields.get("description"):
            failures.append(f"{skill_dir.name}: needs a description")
        codex_policy = skill_dir / "agents" / "openai.yaml"
        codex_manual = codex_policy.exists() and "allow_implicit_invocation: false" in codex_policy.read_text(encoding="utf-8")
        if (fields.get("disable-model-invocation") == "true") != codex_manual:
            failures.append(
                f"{skill_dir.name}: disable-model-invocation: true (Claude) and "
                "agents/openai.yaml with allow_implicit_invocation: false (Codex) must be set together"
            )
        for reference in sorted(set(SKILL_FILE_REF.findall(text))):
            if not (skill_dir / reference).exists():
                failures.append(f"{skill_dir.name}: SKILL.md names a missing file, {reference}")
        for path in skill_dir.rglob("*.md"):
            match = AGENT_ONLY_TOOLS.search(path.read_text(encoding="utf-8"))
            if match:
                failures.append(f"{path.relative_to(REPO)}: names {match.group()}, which only one agent has")


def check_public_content() -> None:
    for path in REPO.rglob("*"):
        if ".git" in path.parts or not path.is_file() or path.suffix not in TEXT_SUFFIXES:
            continue
        for address in IPV4.findall(path.read_text(encoding="utf-8", errors="ignore")):
            if address not in ALLOWED_IPS:
                failures.append(f"{path.relative_to(REPO)}: contains the IP address {address}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="Git ref before this change; require a major/minor bump")
    args = parser.parse_args()
    check_packaging()
    if args.base:
        try:
            check_version_bump(args.base)
        except (ValueError, KeyError, subprocess.CalledProcessError) as error:
            failures.append(f"cannot validate version bump: {error}")
    check_skills()
    check_public_content()
    if failures:
        print("Validation failed:", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1
    print("Validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
