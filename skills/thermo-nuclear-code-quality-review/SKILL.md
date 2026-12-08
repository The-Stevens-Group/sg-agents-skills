---
name: thermo-nuclear-code-quality-review
description: Run an extremely strict maintainability review of a branch or PR, looking for structural simplifications, tangled conditionals, oversized files and weak abstractions. Use for a thermo-nuclear review, a deep code quality audit, or an especially harsh maintainability review.
---

# Thermo-nuclear code quality review

Review the current branch's changes for how maintainable they leave the codebase. Correct behaviour is the starting point, not the bar. Report findings; don't edit code unless the user asks.

## The question behind every finding

**Could this change be reframed so that whole branches, modes, helpers or layers disappear?** Look for that restructuring first. It usually reuses the existing architecture better and leaves less code. Push for it over local tidying. A refactor that moves complexity around without removing any is not a simplification.

## What to flag

1. **A file pushed past 1,000 lines.** If the diff takes a file from under 1,000 lines to over, ask for it to be split first. Waive this only when the file stays clearly organised for a stated reason.
2. **Tangled control flow.** New one-off `if`s, flags, nullable modes or special cases dropped into an existing flow, especially an unrelated or already busy one. Treat these as design problems, not style. Prefer a model, dispatcher or separate module that makes the special case unnecessary.
3. **Indirection that buys nothing.** Pass-through wrappers, single-use abstractions, and generic "magic" handling that hides a simple data shape. Prefer the direct, boring version.
4. **Blurry boundaries.** Unnecessary optional parameters, casts, `any` or `unknown`, loosely shaped objects, and silent fallbacks that hide an unclear invariant. Prefer an explicit type or contract.
5. **Logic in the wrong place.** Feature logic leaking into shared code, internals leaking through an API, or a new helper that duplicates one the codebase already has.
6. **Orchestration that's harder than it needs to be.** Independent work run one step after another for no reason, or related updates that can leave state half-applied. Don't chase micro-optimisations.
7. **Duplication.** Copy-pasted logic where one shared function would do.

## How to report

- Order findings by weight: structural regressions, then missed simplifications, then tangled control flow, then boundaries and abstractions, then file size, then readability.
- Make a few high-conviction findings rather than a long list of nits. Leave out cosmetic notes when bigger problems exist.
- For each finding, give the location, the problem, and the concrete restructuring you'd make instead.
- Be direct and serious without being rude. If the change makes the code messier, or misses an obvious simpler design, say so plainly. For example: "This adds a fourth special case to an already busy function. Can the state model change so none of them are needed?"

## Approval bar

Recommend approval only if none of these remain unjustified:

- an available restructuring that would delete much of the change's complexity
- a file pushed past 1,000 lines
- special-case branching scattered through shared or existing flows
- a wrapper, cast or optional parameter that hides the real design
- logic in the wrong layer, or a duplicate of an existing helper

If any remain, give actionable feedback that leads to the cleaner design.
