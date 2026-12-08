# Changelog

## 2.0.0

Breaking: the automatic PR review workflow is gone.

- Remove the thermo-nuclear review GitHub workflows, both the reusable one and the caller other repos could copy. No group repo used them, and they needed an API key nobody had set. Agents run the review themselves through `babysit-pr`.
- Fold `open-pr` into `babysit-pr`, which now opens the PR when the branch has none. Calling `open-pr` by name no longer works; ask to open or babysit a PR instead.
- Trim `thermo-nuclear-code-quality-review` to about 310 words, from 530.
- Make `socratic-tutor` run only when called, so it no longer costs context in every session.
- The validator now fails a group-written skill over 400 words. Copied skills with their own licence file are exempt.
- Release notes now hold only that version's changelog entry, not the whole file.

## 1.1.0

- Add `babysit-pr`: it reviews an open PR once, then fixes feedback and branch-caused CI failures in rounds until CI is green, and asks the user once before merging the exact approved commit. It leaves human threads for the user.
- `open-pr` now hands the new PR to `babysit-pr` unless the user asked for the PR alone.

## 1.0.0

Breaking: the catalog drops from 16 skills to 5, so every remaining skill earns its place in each session's context.

- Remove `claude`, `cleanup`, `cluster-instructions`, `doi2bib`, `edison`, `handoff`, `monitor-jobs`, `notion-upload`, `polish-pr`, `reader-expectation-writing` and `submit-wandb-job`. Calling them by name no longer works after updating.
- Remove the guides for Imperial CX3/HX1, UCL MMM Young and Isambard AI along with `cluster-instructions`.
- Move the dragonair guide and admin notes to `machine-setup/dragonair/`. Agents on dragonair still get the always-on rules and the full guide at `/data/local_libs/SLURM.md`, so nothing changes for them.
- Rewrite `thermo-nuclear-code-quality-review`, `open-pr` and `grill-me` in the Stevens Group's own words. The review states each rule once, is about 70% shorter and now reports findings without editing code unless asked, `open-pr` no longer depends on the cluster guide, and `grill-me` no longer names tools only one agent has. No text copied from softnano-plugins remains.
- Add a repo rule to keep the catalog small and machine facts out of skills.

## 0.6.0

- Add `reader-expectation-writing` skill for editing, reviewing, and drafting technical and scientific prose, tables, charts, and slides using Gopen and Swan's reader-expectation principles.

## 0.5.0

- Add native Gemini CLI extension packaging (`gemini-extension.json`) and move the single shared skill tree to `skills/` at the repository root so Claude Code, Codex, Gemini CLI and `npx skills` all install from the same directory without copies or symlinks.
- Update `machine-setup/dragonair/install.sh` to install always-on dragonair rules for Gemini CLI under `/etc/gemini-cli/`.
- Extend `scripts/validate.py` and CI to keep all three manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `gemini-extension.json`) version-synced and smoke-test the dragonair installer.

## 0.4.0

- License the Stevens Group's own work under MIT. Copied skills keep their authors' terms, as the README's Licence section explains.
- Note that this repo's automatic PR review is turned off until there's an API key.

## 0.3.0

- Add `socratic-tutor` from Jane Street's [agent_skills](https://github.com/janestreet/agent_skills) (MIT), unchanged with its licence. It teaches a topic by asking questions, tracks a 0-5 skill map and ends with a final assessment.
- The validator now accepts quoted frontmatter values, such as `name: "socratic-tutor"`.

## 0.2.0

- Include all thirteen Softnano workflows under the Stevens Group namespace, preserving the existing SG cluster instructions and untangle-codebase skill.
- Adapt migrated workflows to portable agent interfaces, installed skill paths and safer handoff environment inspection.
- Deprecate the Softnano plugin in favour of stevens@stevens-group.
- Version both plugin manifests together. Require a major or minor release for every merged change and publish it automatically after validation.

## 0.1.0

- Initial Stevens Group skill collection.
