---
name: backlog-board-sync
description: Use when Superpowers saves an implementation plan or executes its tasks in this repo; mirrors each plan task to one Backlog.md card and keeps card status and comments current through the backlog CLI.
---

# Backlog.md Board Sync

Superpowers writes design specs to `docs/superpowers/specs/` and plans to `docs/superpowers/plans/`. The Backlog.md board is the visible work board for the demo. Keep them in sync. Never edit `backlog/` files directly. Always run the `backlog` CLI with the **main checkout** as working directory, even when Superpowers created a worktree for the feature: `cd /home/muzammil/personal/interview/interview-assessment && backlog ...`. The live browser at http://127.0.0.1:6420 reads that checkout's `backlog/` directory.

## 1. After the plan is approved

Read the plan file and create **one Backlog card per `### Task N: ...` heading**, in plan order:

```bash
backlog task create "Task N: <task heading>" \
  -d "<what the task delivers; link the spec and plan paths>" \
  --ac "<criterion 1>" --ac "<criterion 2>" \
  --priority High --type feature --status Backlog \
  --ref docs/superpowers/plans/<plan-file>.md \
  --doc docs/superpowers/specs/<spec-file>.md
```

- Use repeatable `--ac` for the task's verifiable acceptance criteria.
- Add `--dep <prior-card-id>` when a task depends on an earlier card.
- Note the card IDs in the plan's task list or report them; verify with `backlog task list --plain`.
- The first card stays `Backlog` until execution starts.

## 2. While executing the plan

- Task start: `backlog task edit <ID> -s "In Progress"` (add `-a @<agent>` if assigned).
- Tests/build pass and task commit made: move the card to `Review` and record evidence:
  `backlog task edit <ID> -s "Review" --comment "Commit <sha>; <test/build result>" --comment-author @agent`
- Blocked or rework needed: add a comment and keep the status truthful; if the judge rejects a PR, move affected cards to `Changes Requested`.
- While the judge runs: `Judge Running`.
- After final review/merge: check acceptance criteria with `backlog task edit <ID> --check-ac 1,2,...`, then move to `Done` (use `--force` only when intentionally waiving a criterion with a comment).

## Rules

- One plan task = one card; update the same card as it progresses; never duplicate cards.
- Keep the plan checkboxes and Backlog statuses consistent.
- Worktree workers never edit `backlog/`; report status to the main session, which owns the board.
- If the CLI fails, report the error and fix it; never hand-edit task files.
- Board files live in the main checkout (on `master`), separate from the feature worktree. Do not stage `backlog/` changes in feature task commits.
