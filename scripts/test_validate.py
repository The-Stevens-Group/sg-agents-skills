"""Behavior checks for the release policy, using isolated manifest fixtures."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import validate


class VersionPolicyTests(unittest.TestCase):
    def test_only_major_minor_versions_are_accepted(self):
        self.assertEqual(validate.parse_version("1.2.0"), (1, 2, 0))
        for value in ("1.2.1", "v1.2.0", "01.2.0", "1.2", "", "1.2.0-beta"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate.parse_version(value)

    def test_bump_is_required_and_cannot_skip_releases(self):
        for previous, current, accepted in (
            ({}, "0.2.0", True),
            ({"version": "0.2.0"}, "0.3.0", True),
            ({"version": "0.2.0"}, "1.0.0", True),
            ({"version": "0.2.0"}, "0.2.0", False),
            ({"version": "0.2.0"}, "0.1.0", False),
            ({"version": "0.2.0"}, "0.4.0", False),
        ):
            with self.subTest(previous=previous, current=current), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                manifest = root / ".codex-plugin/plugin.json"
                manifest.parent.mkdir(parents=True)
                manifest.write_text(json.dumps({"version": current}))
                with patch.object(validate, "REPO", root), patch.object(validate, "failures", []), patch.object(
                    validate.subprocess, "check_output", return_value=json.dumps(previous)
                ):
                    validate.check_version_bump("base")
                    self.assertEqual(not validate.failures, accepted)

    def test_version_bump_falls_back_to_legacy_manifest_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / ".codex-plugin/plugin.json"
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps({"version": "0.5.0"}))

            def fake_git_show(cmd, **_kwargs):
                if cmd[-1] == "base:.codex-plugin/plugin.json":
                    raise subprocess.CalledProcessError(128, cmd)
                if cmd[-1] == "base:plugins/stevens/.codex-plugin/plugin.json":
                    return json.dumps({"version": "0.4.0"})
                raise AssertionError(f"unexpected git show: {cmd}")

            with patch.object(validate, "REPO", root), patch.object(validate, "failures", []), patch.object(
                validate.subprocess, "check_output", side_effect=fake_git_show
            ):
                validate.check_version_bump("base")
                self.assertEqual(validate.failures, [])


class PackagingTests(unittest.TestCase):
    def _write_valid_repo(self, root: Path, gemini_version: str = "0.5.0") -> None:
        (root / ".claude-plugin").mkdir(parents=True)
        (root / ".claude-plugin/marketplace.json").write_text(
            json.dumps({"name": "stevens-group", "plugins": [{"name": "stevens", "source": "./"}]})
        )
        (root / ".claude-plugin/plugin.json").write_text(
            json.dumps({"name": "stevens", "version": "0.5.0"})
        )
        (root / ".agents/plugins").mkdir(parents=True)
        (root / ".agents/plugins/marketplace.json").write_text(
            json.dumps({"name": "stevens-group", "plugins": [{"name": "stevens", "source": {"path": "./"}}]})
        )
        (root / ".codex-plugin").mkdir(parents=True)
        (root / ".codex-plugin/plugin.json").write_text(
            json.dumps({"name": "stevens", "version": "0.5.0", "skills": "./skills/"})
        )
        (root / "gemini-extension.json").write_text(
            json.dumps({"name": "stevens", "version": gemini_version, "description": "Stevens skills"})
        )
        (root / "CHANGELOG.md").write_text("# Changelog\n\n## 0.5.0\n\n- Update.\n")

    def test_all_three_manifests_must_match_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write_valid_repo(root, gemini_version="0.5.0")
            with patch.object(validate, "REPO", root), patch.object(validate, "PLUGIN", root), patch.object(
                validate, "failures", []
            ):
                validate.check_packaging()
                self.assertEqual(validate.failures, [])

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._write_valid_repo(root, gemini_version="0.4.0")
            with patch.object(validate, "REPO", root), patch.object(validate, "PLUGIN", root), patch.object(
                validate, "failures", []
            ):
                validate.check_packaging()
                self.assertIn("all plugin/extension manifests must have the same version", validate.failures)


class SkillLengthTests(unittest.TestCase):
    def _check(self, words: int, licensed: bool) -> list[str]:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "demo"
            skill.mkdir(parents=True)
            body = " ".join(["word"] * words)
            (skill / "SKILL.md").write_text(f"---\nname: demo\ndescription: d\n---\n{body}\n")
            if licensed:
                (skill / "LICENSE").write_text("MIT")
            with patch.object(validate, "REPO", root), patch.object(validate, "PLUGIN", root), patch.object(
                validate, "failures", []
            ):
                validate.check_skills()
                return list(validate.failures)

    def test_own_skills_must_stay_under_the_word_limit(self):
        self.assertEqual(self._check(300, licensed=False), [])
        self.assertTrue(any("words" in f for f in self._check(500, licensed=False)))

    def test_copied_skills_with_a_licence_are_exempt(self):
        self.assertEqual(self._check(500, licensed=True), [])


class FrontmatterTests(unittest.TestCase):
    def test_quoted_and_plain_values_read_the_same(self):
        for line in ('name: socratic-tutor', 'name: "socratic-tutor"', "name: 'socratic-tutor'"):
            with self.subTest(line=line):
                self.assertEqual(validate.frontmatter(f"---\n{line}\n---\n")["name"], "socratic-tutor")


if __name__ == "__main__":
    unittest.main()
