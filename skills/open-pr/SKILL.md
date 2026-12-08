---
name: open-pr
description: Check, review and open a GitHub pull request with a description written for reviewers. Use when the user asks to open, create or raise a PR for their branch.
argument-hint: "[base-branch (default: the repository's default)] [--draft]"
---

# Open a PR

Get the user's change into a pull request that a reviewer can trust. Opening a PR does not give permission to merge or deploy it.

## 1. Pin down the change

- Read the repository's agent instructions and PR template, if it has them.
- Check the current branch, uncommitted work, the remote and whether this branch already has a PR. If it does, update that PR instead of opening a second one.
- Use the base branch the user named, otherwise the repository's default branch. Never open a PR from the default branch into itself.
- Fetch the base and read the whole diff from the merge base, plus the code around it.
- Commit the work that belongs in this PR. Don't drop uncommitted changes silently, and don't sweep in unrelated files; ask if it's unclear.

## 2. Check and review

- Run the checks the repository documents, such as pre-commit hooks and its own test command. Don't assume a test runner from folder names, and don't install test tools the project doesn't use.
- Heavy checks follow the machine's rules. On a shared machine or cluster login node, submit them through its scheduler instead of running them directly.
- Review the diff three ways: with the `thermo-nuclear-code-quality-review` skill for structure, then for correctness, then for public interfaces and data handling. Use separate review agents if the host offers them and the user allows it. Otherwise call it a self-review.
- Fix what's in scope, then rerun the checks the fixes affect. Never loosen a check to make it pass.
- A failing required check blocks a ready PR. If the user still wants it reviewed, open it as a draft and say what's failing.

## 3. Write the description

- Start with the problem and the behaviour after the change, then why the change is needed.
- Add what was checked and the results, any real risks, and review findings left open. Name any check you skipped.
- Follow the repository's template if it has one, and keep the description in proportion to the diff. Leave out abandoned approaches and chat history.
- Save the description to a temporary file outside the repository and pass it with `--body-file`, so backticks, dollar signs and newlines arrive intact.

## 4. Publish

```bash
git push -u origin HEAD        # first push only; keep an existing upstream
gh pr create --base <base> --title "<title>" --body-file <file>   # add --draft if needed
```

Never force-push while opening a PR. Return the PR's full URL, then continue with the `babysit-pr` skill to watch it until CI is green and ask about merging. Skip that only if the user asked for the PR alone. Don't merge unless the user says so.
