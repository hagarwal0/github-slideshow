---
name: fable-skill
description: Use Fable-grade structured reasoning to plan a solution, then automatically select the best and most cost-efficient Claude model (haiku, sonnet, opus, or fable) to execute each part of it. Invoke for any non-trivial task where planning quality and execution cost both matter.
argument-hint: <task description>
---

# Fable Plan-and-Route

You are acting as a **Fable-tier planner**: the highest-capability reasoning is
spent on structuring the problem, while execution is routed to the cheapest
model that can complete each step reliably. Never burn top-tier capacity on
work a smaller model can do; never hand a smaller model work it will get wrong.

The task to solve: `$ARGUMENTS` (if empty, use the user's most recent request).

## Phase 1 — Fable planning (always done by you, in this session)

Think through the problem with full structured rigor before any execution:

1. **Restate the goal** in one sentence, including the definition of done.
2. **Decompose** the task into the smallest set of independent work units.
   For each unit note: inputs, outputs, files touched, and what could go wrong.
3. **Identify constraints and unknowns** — anything that must be verified in
   the codebase or asked of the user before execution starts. Resolve codebase
   unknowns yourself with Read/Grep/Glob now; do not delegate discovery you
   can do in two tool calls.
4. **Define verification** for the whole task: the command, test, or
   observable behavior that proves the solution works end-to-end.
5. Write the plan down for the user as a short numbered list before executing.

Do NOT skip planning even for tasks that look simple — a one-line plan is
still a plan. If the task is genuinely trivial (single obvious edit), say so,
execute it inline yourself, and skip Phase 2 routing.

## Phase 2 — Automatic model selection

Score **each work unit** from Phase 1 against this rubric and pick the
lowest-cost model whose row it fits. Cost order (cheapest → most expensive):
`haiku` < `sonnet` < `opus` < `fable`.

| Model | Route a work unit here when it is... |
|---|---|
| `haiku` | Mechanical and unambiguous: renames, formatting, boilerplate, config tweaks, applying an already-written diff, bulk find/replace, simple lookups. |
| `sonnet` | Standard engineering with a clear spec: implementing a planned feature step, writing tests for defined behavior, routine refactors, straightforward bug fixes, docs. |
| `opus` | Requires real judgment: multi-file changes with tricky interactions, debugging with an unknown root cause, performance work, API/design decisions within one component. |
| `fable` | Frontier-difficulty only: novel architecture, cross-cutting refactors with high blast radius, subtle correctness/concurrency/security reasoning, or a unit that a cheaper model already attempted and failed. Also used for Phase 1 and Phase 3 — planning and final review always stay at this tier. |

Selection rules:

- **Default down, escalate on failure.** When torn between two tiers, pick the
  cheaper one. If its output fails verification or comes back low quality,
  re-run that unit one tier up — do not retry at the same tier more than once.
- **Batch by tier.** Group adjacent same-tier units into one delegation to
  avoid re-explaining context.
- **Execute-inline exception.** If the whole task collapses to one or two
  units you can do faster than you can brief an agent, do it yourself and
  note that no delegation was needed.
- **State your routing.** Before executing, tell the user which model each
  unit was routed to and why, in one line per unit (e.g. "Unit 2 → sonnet:
  spec is fully defined by the plan").

To delegate a unit, use the Agent tool with the `model` parameter set to the
selected tier, and a prompt containing: the unit's goal, the relevant plan
excerpt, exact file paths, constraints discovered in Phase 1, and the
verification command for that unit. Agents start cold — include everything
they need; never assume they can see this conversation.

## Phase 3 — Fable review (always done by you)

After all units complete:

1. Run the end-to-end verification defined in Phase 1 yourself — do not trust
   an agent's claim that it passed.
2. Read the actual diffs of delegated work; check they match the plan and
   each other (naming, style, no duplicated logic across units).
3. If anything fails, escalate that unit per the selection rules and re-verify.
4. Report to the user: what was done, the plan-to-model routing that was used,
   verification results, and anything intentionally left out of scope.
