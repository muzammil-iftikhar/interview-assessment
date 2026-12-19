---
description: Implement tasks incrementally — build, test, verify, commit. Add "auto" to run the whole plan in one approved pass.
disable-model-invocation: true
argument-hint: "[auto]"
---

Invoke the agent-skills:incremental-implementation skill alongside agent-skills:test-driven-development.

## Mode (resolved from arguments)

**Arguments received:** $ARGUMENTS

- If that value is `auto` or `all` (case-insensitive), mode is **AUTONOMOUS**.
- Otherwise (empty or anything else), mode is **SINGLE-TASK**.

### AUTONOMOUS mode — execute every task

1. Require a spec at a known path: `SPEC.md`, root-level `SPEC-<change>.md`, `docs/SPEC.md`, or `spec/*`. If none exists, stop and tell the user to run `/spec` first.
2. Run `git status --porcelain`. Expected planning artifacts (`SPEC.md`, `SPEC-*.md`, `docs/SPEC.md`, `spec/*`, `tasks/plan.md`, `tasks/todo.md`) are allowed. If unrelated changes exist, stop and ask the user to commit, stash, or resolve them.
3. Ensure `tasks/plan.md` exists and matches the spec. If no plan exists, generate it from the spec with `agent-skills:planning-and-task-breakdown`, present it, and wait for explicit approval (then stop). If a matching plan already exists, **treat this `/build auto` invocation as the single approval** and start immediately. If the plan belongs to a different spec, ask before replacing it.
4. Execute every pending task in dependency order, one commit per task. **Do not stop after the first task.** If the plan is partly done, start from the first pending task. Run the per-task loop below for each task.
5. Stop only for a blocker: a failing test or build with no obvious fix (follow `agent-skills:debugging-and-error-recovery`), an ambiguous spec needing a user decision, or a high-risk/irreversible action (auth/permissions, destructive migrations, payments, deletions, deploys, secrets). After the user resolves it, resume from the next pending task.
6. End with a summary: tasks completed, tests added, commits made, and anything skipped or flagged.

**AUTONOMOUS mode overrides single-task stopping.** Never end after one task with "Next: reply /build".

### SINGLE-TASK mode — one task

Pick the next pending task from `tasks/plan.md`, run the per-task loop below, then stop and report the next pending task. If no plan exists, ask the user to run `/plan` first.

### Per-task loop (both modes)

1. Read the task's acceptance criteria.
2. Load relevant context (existing code, patterns, types).
3. Write a failing test for the expected behavior (RED).
4. Implement the minimum code to pass the test (GREEN).
5. Run the full test suite to check for regressions.
6. Run the build to verify compilation.
7. Commit with a descriptive message. Stage only files touched by this task plus its task status; never `git add -A`.
8. Mark the task complete in `tasks/todo.md` and update the Backlog.md card via CLI when present.

If any step fails, follow `agent-skills:debugging-and-error-recovery`.
