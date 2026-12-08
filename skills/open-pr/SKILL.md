---
name: open-pr
description: Check, review and open a GitHub pull request with a description written for reviewers, then babysit it. Use when the user asks to open, create or raise a PR for their branch.
argument-hint: "[base-branch (default: the repository's default)] [--draft]"
---

# Open a PR

1. **Scope.** Diff against the base the user named, or the default branch. Commit only work that belongs in this PR; ask about anything unclear. If the branch already has a PR, update it instead.
2. **Check.** Run the repository's own checks. On a shared machine, send heavy ones through its scheduler.
3. **Review.** Run `thermo-nuclear-code-quality-review` and a correctness pass. Fix what's in scope.
4. **Describe.** Lead with the problem and the behaviour after the change, then checks run, risks and open findings. Follow the repository's PR template if it has one.
5. **Open, then babysit.** Push and open the PR, as a draft if a required check fails. Then continue with `babysit-pr` unless the user asked for the PR alone.

Never loosen a check to make it pass, force-push, or merge without the user's say-so.
