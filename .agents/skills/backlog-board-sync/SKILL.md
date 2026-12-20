---
name: backlog-board-sync
description: Use whenever the feature workflow writes a plan, executes tasks, or runs the judge gate; mirrors every plan task to one Backlog.md card with a branch label and keeps statuses and comments current via the backlog CLI.
---

# Backlog.md Board Sync

The Backlog board is the visible work board for every feature workflow. Cards live in the main checkout's `backlog/` directory. Never edit `backlog/` files directly; always run the `backlog` CLI from the main checkout (the board checkout path is in the injected workflow state block).

## 1. After the plan is approved

Create **one card per plan task** in plan order:

```bash
cd <board checkout>
backlog task create "Task <id>: <title>" \
  -d "<what the task delivers; spec and plan paths>" \
  --ac "<criterion 1>" --ac "<criterion 2>" \
  --priority High --type feature \
  --label "branch:<feature-branch>" \
  --ref docs/workflows/<slug>/plan.md \
  --doc docs/workflows/<slug>/spec.md
```

- Add `--dep <prior-card-id>` for dependencies.
- Record card IDs with `workflow_update({ cardIds: [...] })`.
- Every card for the feature carries the same `branch:<feature-branch>` label so concurrent features are distinguishable on the board.

## 2. While implementing

- Task start: `backlog task edit <ID> -s "In Progress"`.
- Tests/build pass and commit exists: `backlog task edit <ID> -s "Review" --comment "Commit <sha>; <test result>" --comment-author @agent`.
- Blocked/rework: add a comment and keep the status truthful.
- Worktree workers never edit `backlog/`; report results to the main session, which owns the board.

## 3. PR and judge

- After PR opens: move cards to `Judge Running`.
- Judge REJECT: move cards to `Changes Requested` and add the blocking findings as comments.
- Judge ACCEPT: move cards to `Ready to Merge`; a human lead clicks GitHub Merge.
- After the human merge: check acceptance criteria (`backlog task edit <ID> --check-ac 1,2,...`), then move cards to `Done` (use `--force` only when intentionally waiving a criterion with a comment).

## Rules

- One plan task = one card; update the same card as it progresses; never duplicate cards.
- Keep plan checkboxes and Backlog statuses consistent.
- If the CLI fails, report the error and fix it; never hand-edit task files.
