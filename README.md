# sg-agents-skills

Shared agent skills for the Stevens Group, for Claude Code, Codex, Gemini CLI and other coding agents.

| Skill | What it does |
|---|---|
| `thermo-nuclear-code-quality-review` | Runs a very strict maintainability review of a branch or PR. Also powers the [automatic PR review](#automatic-pr-review) |
| `open-pr` | Checks and reviews your branch, then opens a PR with a description written for reviewers, and hands it to `babysit-pr` |
| `babysit-pr` | Reviews an open PR, fixes review feedback and CI failures until CI is green, then asks you once whether to merge |
| `grill-me` | Interviews you one question at a time to stress-test a plan or design |
| `socratic-tutor` | Teaches you a topic by asking questions until you've mastered it. Say "teach me X" or "quiz me on X" |
| `untangle-codebase` | Refactors a whole codebase so pieces that change together sit together. Long and thorough, so it only runs when you call it |

Rules for dragonair, the group's GPU machine, aren't a skill: they load into every agent on the machine. See [On dragonair](#on-dragonair).

## Install

On dragonair, you may not need to do anything. See [On dragonair](#on-dragonair).

**Claude Code**

Inside a Claude Code session:

```
/plugin marketplace add The-Stevens-Group/sg-agents-skills
/plugin install stevens@stevens-group
```

Or from the terminal:

```bash
claude plugin marketplace add The-Stevens-Group/sg-agents-skills
claude plugin install stevens@stevens-group
```

Update later with `claude plugin update stevens@stevens-group`. Skills appear as `/stevens:<skill>`.

**Codex**

```bash
codex plugin marketplace add The-Stevens-Group/sg-agents-skills
codex plugin add stevens@stevens-group
```

Update later with `codex plugin marketplace upgrade stevens-group && codex plugin add stevens@stevens-group`. Skills appear as `$stevens:<skill>`.

**Gemini CLI**

Install as a Gemini CLI extension (recommended):

```bash
gemini extensions install https://github.com/The-Stevens-Group/sg-agents-skills
```

Pass `--auto-update` to keep it current automatically, or update later with `gemini extensions update stevens`.

Or install only the standalone skills without the extension wrapper:

```bash
gemini skills install https://github.com/The-Stevens-Group/sg-agents-skills
```

Verify inside Gemini CLI with `/skills list`.

**Cursor, OpenCode, Antigravity and other agents (or cross-provider install)**

```bash
npx skills add The-Stevens-Group/sg-agents-skills -g
```

Target specific providers with `-a` (for example `-a claude-code`, `-a codex`, `-a gemini-cli`, or `-a antigravity`), or install one skill with `--skill <name>`.

## On dragonair

A skill only helps once an agent decides to load it, and an agent told to run `python train.py` may not see that as submitting a job. So `machine-setup/dragonair/install.sh` puts short always-on rules on the machine itself:

| Agent | Always-on rules | Skills |
|---|---|---|
| Claude Code | `/etc/claude-code/CLAUDE.md` | Plugin turned on for everyone in `/etc/claude-code/managed-settings.json` |
| Codex | `developer_instructions` in `/etc/codex/config.toml` | Copied to `/etc/codex/skills/` |
| Gemini CLI | `/etc/gemini-cli/rules/GEMINI.md` via `/etc/gemini-cli/system-defaults.json` | `gemini extensions install`, as above |
| Others | Add `machine-setup/dragonair/agent-rules.md` to your project's `AGENTS.md` | `npx skills`, as above |

The script also installs the full dragonair guide, `machine-setup/dragonair/dragonair.md`, at `/data/local_libs/SLURM.md`. Admin steps are in `machine-setup/dragonair/dragonair-admin.md`. An admin runs the script with `sudo`, and again after pulling changes, because Codex's copy of the skills only updates then.

A user's own Codex or Gemini CLI config can override system defaults (`developer_instructions` / `system-defaults.json`).

## Automatic PR review

This repo's own review is turned off on GitHub until there's an API key. Turn it back on with `gh workflow enable "Thermo-nuclear review"`.

To review a repo's PRs automatically, copy [`.github/workflows/thermo-nuclear.yml`](.github/workflows/thermo-nuclear.yml) into its `.github/workflows/` folder. The repo also needs an `ANTHROPIC_API_KEY` secret, set on the repo or the org.

- **When it runs:** when a PR is opened, reopened, marked ready for review or pushed to. It skips drafts, so people can iterate in draft at no cost.
- **What it does:** it posts its findings as a PR comment. It doesn't block merging.
- **What it skips:** PRs from forks, because GitHub withholds secrets from them, and PRs from bots.
- **Why a file in each repo:** an org ruleset could cover every repo without one, but rulesets ignore `types` and never run on `ready_for_review`, so a draft could be marked ready and merged unreviewed.

## Add a skill

1. Add `skills/<skill-name>/SKILL.md`, with `name` and `description` in the frontmatter.
2. Run `python3 scripts/validate.py`.
3. Bump all three manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `gemini-extension.json`) by a minor version (or major for breaking changes), and update `CHANGELOG.md`. Every change needs a release, including documentation changes.
4. Run `python3 scripts/validate.py --base origin/main`, then open a PR. After merge, CI publishes the matching tag and GitHub release. See [`AGENTS.md`](AGENTS.md) for the rules.

## Origin

`thermo-nuclear-code-quality-review`, `open-pr` and `grill-me` are the Stevens Group's own. Version 1.0.0 rewrote them from scratch, replacing earlier versions copied from softnano-plugins.

`babysit-pr` is the Stevens Group's own, written after comparing the PR-babysitting and review skills from OpenAI Codex, Anthropic's official plugins, obra/superpowers, EveryInc's compound-engineering, Elastic's Kibana, Builder.io and Clipboard Health. It copies no text from them.

`untangle-codebase` is by Maze, from [caldoai/skills](https://github.com/caldoai/skills/blob/main/skills/untangle-codebase/SKILL.md) at commit `f3cf477`, under the MIT licence in its folder. It's unchanged apart from `agents/openai.yaml`, which stops Codex loading it automatically.

`socratic-tutor` is by Jane Street, from [janestreet/agent_skills](https://github.com/janestreet/agent_skills/tree/main/socratic-tutor) at commit `469868f`, under the MIT licence in its folder. It's unchanged.

## Licence

The Stevens Group's own work here is under the [MIT licence](LICENSE), so anyone can use, copy and change it. `untangle-codebase` and `socratic-tutor` keep their authors' MIT licences, which sit in each skill's folder.

Releases before 1.0.0 included skills copied from softnano-plugins, a repository with no licence. Version 1.0.0 removed or rewrote all of them.
