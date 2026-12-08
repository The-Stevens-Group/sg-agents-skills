---
name: babysit-pr
description: Open or pick up a GitHub pull request, review it, fix its feedback and CI failures until CI is green, then ask the user once whether to merge. Use when asked to open, raise, babysit, watch or get a PR to green.
argument-hint: "[pr-number-or-url (default: the current branch's PR, or open one)] [--base <branch>] [--draft]"
---

# Babysit a PR

1. **Open it if needed.** With no PR for the branch, commit only work that belongs in it (ask about anything unclear), run the repository's checks, and open one against the named base or the default branch. Lead the description with the problem and the behaviour after the change, then checks run and risks; follow the repository's PR template if it has one.
2. **Review once.** Run `thermo-nuclear-code-quality-review` and a correctness pass on the diff. Fix what's in scope and post the findings as a PR comment.
3. **Loop until green.** Each round: address new review feedback, including automated reviews posted as comments, then CI failures the branch caused, then merge conflicts. Push once per round, then wait for checks in steps of at most 10 minutes.
4. **Ask once.** When checks pass, the PR is mergeable and no feedback is open, send the user one message: what you fixed, what's left for them, and whether to merge. On yes, merge with `--match-head-commit` so only the approved commit lands.

Boundaries:

- Reply to and resolve bot threads yourself. For human threads, fix valid points but draft any reply for the user rather than posting it.
- Rerun a flaky check at most twice. Never weaken tests or CI to get a pass.
- Merge the base branch in; never rebase or force-push.
- On a shared machine, send heavy checks through its scheduler.
- Stop and report if a failure or finding returns after a fix, if something needs the user's judgment, or after about 4 hours.
