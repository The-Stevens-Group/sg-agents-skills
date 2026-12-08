---
name: thermo-nuclear-code-quality-review
description: Run an extremely strict maintainability review of a branch or PR, looking for structural simplifications, tangled conditionals, oversized files and weak abstractions. Use for a thermo-nuclear review, a deep code quality audit, or an especially harsh maintainability review.
---

# Thermo-nuclear code quality review

Review the branch's changes for how maintainable they leave the codebase. Correct behaviour is the starting point, not the bar. Report findings; don't edit code unless asked.

**First ask: could the change be reframed so whole branches, modes, helpers or layers disappear?** Push for that restructuring over local tidying. Moving complexity around is not removing it.

## Flag

1. **A file pushed past 1,000 lines** by the diff. Ask for a split unless it stays clearly organised for a stated reason.
2. **Tangled control flow:** one-off `if`s, flags, nullable modes or special cases added to an existing or unrelated flow. Treat them as design problems, not style.
3. **Indirection that buys nothing:** pass-through wrappers, single-use abstractions, generic "magic" that hides a simple data shape.
4. **Blurry boundaries:** needless optional parameters, casts, `any`, loose object shapes, silent fallbacks hiding an unclear invariant.
5. **Logic in the wrong place:** feature logic in shared code, internals leaking through an API, or a duplicate of an existing helper.
6. **Needless orchestration:** independent work run in sequence, or related updates that can leave state half-applied.

## Report

Order findings by weight, structural first. Prefer a few high-conviction findings to many nits. For each, give the location, the problem and the restructuring you'd make. Be direct: if the change makes the code messier or misses a simpler design, say so.

Recommend approval only if none of these remain unjustified: an available restructuring that would delete much of the complexity, a file pushed past 1,000 lines, scattered special cases, indirection hiding the real design, or logic in the wrong layer.
