---
name: babysit-pr
description: Review an open pull request, fix its feedback and CI failures until CI is green, then ask the user once whether to merge. Use when asked to babysit, watch or get a PR to green, or right after opening a PR.
argument-hint: "[pr-number-or-url (default: the current branch's PR)]"
---

# Babysit a PR

1. **Review once.** Run `thermo-nuclear-code-quality-review` and a correctness pass on the diff, unless this session already reviewed the head commit. Fix what's in scope and post the findings as a PR comment.
2. **Loop until green.** Each round: address new review feedback, including automated reviews posted as comments, then CI failures the branch caused, then merge conflicts. Push once per round, then wait for checks in steps of at most 10 minutes.
3. **Ask once.** When checks pass, the PR is mergeable and no feedback is open, send the user one message: what you fixed, what's left for them, and whether to merge. On yes, merge with `--match-head-commit` so only the approved commit lands.

Boundaries:

- Reply to and resolve bot threads yourself. For human threads, fix valid points but draft any reply for the user rather than posting it.
- Rerun a flaky check at most twice. Never weaken tests or CI to get a pass.
- Merge the base branch in; never rebase or force-push.
- Stop and report if a failure or finding returns after a fix, if something needs the user's judgment, or after about 4 hours.
