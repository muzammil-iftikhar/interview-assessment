# Implementation Plan: Item Status Filter

Feature spec: `docs/workflows/i-want-to-filter-the-done-tasks/spec.md`

## Overview

Add a status filter to `GET /api/v1/items/` (optional `status` query param accepting `pending | in_progress | done`) and to the Items page (Status dropdown with **All**, **Pending**, **In Progress**, **Done**). The tag filter stays intact; in the UI tag input and status select are mutually exclusive, while at the API level both params remain independent and combine with AND. Additive, backward-compatible change.

`ItemStatus` already exists in `backend/app/models.py` and in the generated client (`frontend/src/client/types.gen.ts`). Do not modify `columns.tsx`, `AddItem.tsx`, `EditItem.tsx`, or the existing tag filter code (including the deliberately seeded commit `103fb11`).

Execution order: backend route -> backend pytest coverage -> regenerate OpenAPI client -> frontend Items page -> Playwright coverage -> final integrated verification. All tasks are sequential because each builds on the previous one's artifact.

## Task 1: Add optional `status` query parameter to `GET /api/v1/items/`

- **Execution mode:** sequential
- **Dependencies:** none
- **Files to touch:**
  - `backend/app/api/routes/items.py`

- **Scope:**
  - Import `ItemStatus` from `app.models`.
  - Add `status: ItemStatus | None = None` to the `read_items` signature after `tag`.
  - When `status` is provided, add `Item.status == status` to both `count_statement` and `statement` (parameterized SQLModel predicate; no raw string interpolation).
  - Leave the existing `tag` / `normalized_tag` block exactly as-is. If both `tag` and `status` are supplied, both predicates apply (AND).
  - Preserve owner/superuser scoping, `created_at DESC` ordering, `skip`/`limit` pagination, and `ItemsPublic { data, count }` response shape.
  - Invalid values (e.g. `invalid`, `InProgress`, `DONE`) are rejected with `422` by FastAPI enum validation.

- **Acceptance criteria:**
  - [x] `GET /api/v1/items/` accepts optional `status` in `pending`, `in_progress`, `done`.
  - [x] Omitting `status` behaves identically to before.
  - [x] `status` filters both the data query and the count query using a parameterized `Item.status == status` predicate.
  - [x] Invalid or case-mismatched status values return `422`.
  - [x] `tag` + `status` together apply both filters (AND); tag-only behavior is unchanged.
  - [x] Owner scoping and superuser visibility, ordering, and pagination are unchanged.
  - [x] No unrelated code (including the seeded tag SQLi demo line) is modified.

- **Tests to run / add:**
  - Full API coverage is added in Task 2.
  - Focused sanity: `cd backend && uv run ruff check app/api/routes/items.py`.

## Task 2: Add backend pytest coverage for item status filtering

- **Execution mode:** sequential
- **Dependencies:** Task 1
- **Files to touch:**
  - `backend/tests/api/routes/test_items.py`

- **Scope:**
  - Add tests covering:
    1. Filter by `done`: returns only the current user's items with `status == "done"`, accurate `count`, non-matching statuses excluded.
    2. Filter by `pending` and `in_progress` each return only matching items.
    3. Invalid status values (`invalid`, `InProgress`, `DONE`) return `422`.
    4. Omitting `status` returns all of the user's items (existing behavior preserved).
    5. `status` + `tag` combined returns only items matching both; neither filter alone leaks non-matching items.
    6. Existing tag-only tests remain unchanged and pass.
    7. Owner scoping: a normal user filtering by status only sees their own matching items even when another user has same-status items.
    8. Superuser scoping: a superuser status filter returns matching items across owners.
    9. Pagination: `skip`/`limit` apply within the status-filtered set and `count` is the total filtered count, not the page length.
  - Follow the existing fixtures/helpers and style in the file (e.g. the tag filter tests) rather than adding new test infrastructure.

- **Acceptance criteria:**
  - [x] New tests cover all nine scenarios above in `backend/tests/api/routes/test_items.py`.
  - [x] Existing tag, owner scoping, permission, pagination, and status-field tests still pass unchanged.
  - [x] Full backend suite passes with coverage.

- **Tests to run / add:**
  - Targeted: `cd backend && uv run pytest tests/api/routes/test_items.py -q` (with DB available).
  - Full: `cd backend && uv run bash scripts/test.sh`.

## Task 3: Regenerate the frontend OpenAPI client

- **Execution mode:** sequential
- **Dependencies:** Task 1
- **Files to touch (generated only):**
  - `frontend/openapi.json`
  - `frontend/src/client/types.gen.ts`
  - `frontend/src/client/sdk.gen.ts` (only if generated output changes)
  - Other files under `frontend/src/client/` as produced by the generator

- **Scope:**
  - Run `bash scripts/generate-client.sh` from the repository root. Do not hand-edit generated files.
  - Confirm the generated request type for `readItems` includes optional `status` accepting `"pending" | "in_progress" | "done"` / `ItemStatus`.

- **Acceptance criteria:**
  - [x] Client is regenerated from the updated backend schema, not edited manually.
  - [x] `readItems` request types in `frontend/src/client/` accept optional `status` with the three allowed values.
  - [x] `cd frontend && bun run build && bun run lint` pass on the regenerated client.

- **Tests to run / add:**
  - `bash scripts/generate-client.sh` (from repo root).
  - `cd frontend && bun run build && bun run lint`.

## Task 4: Add Status filter dropdown to the Items page

- **Execution mode:** sequential
- **Dependencies:** Task 3
- **Files to touch:**
  - `frontend/src/routes/_layout/items.tsx`

- **Scope:**
  - `ItemsQuery` gains optional `status?: ItemStatus` alongside `skip`, `limit`, `tag`.
  - `getItemsQueryOptions` takes `tag` and `status`; builds the query object with whichever filter is active and uses query key `["items", { tag: tag ?? "", status: status ?? "" }]`.
  - `ItemsTableContent` and `ItemsTable` receive both `tag` and `status` (or the active filter) and pass them through to the query.
  - Add a status `Select` (existing component from `frontend/src/components/ui/select.tsx`) next to the existing tag `Input`:
    - Accessible name: `aria-label="Filter by status"` (or associated label).
    - Options/values: **All** (sentinel `"all"`, sends no `status` param — never send `status=all`), **Pending** (`pending`), **In Progress** (`in_progress`), **Done** (`done`).
  - UI mutual exclusivity:
    - Selecting any status other than All sets `tagFilter` to `""`.
    - Selecting All clears only the status filter; it does not set a tag.
    - Typing a non-empty value into the tag input resets the status selection to All.
    - At most one filter active at any time; the page never sends both `tag` and `status`.
  - Empty states:
    - No active filters: existing "You don't have any items yet" unchanged.
    - Active tag filter with no results: existing "No items match this tag" / "Try a different tag or clear the filter" unchanged.
    - Active status filter with no results: heading `No items match this status`, supporting text `Try a different status or clear the filter`.
  - Do not modify `columns.tsx`, `AddItem.tsx`, `EditItem.tsx`, or status editing behavior.

- **Acceptance criteria:**
  - [ ] Status dropdown is rendered next to the tag input with accessible name `Filter by status` and options All / Pending / In Progress / Done.
  - [ ] Default selection is All and no `status` query param is sent for All.
  - [ ] Selecting a status sends the snake_case `status` param to `ItemsService.readItems` and includes it in the React Query key.
  - [ ] Selecting a status clears the tag input; typing a non-empty tag resets status to All; the page never sends both params.
  - [ ] Selecting All restores the unfiltered list without altering the tag.
  - [ ] Empty state for an active status filter with no matches shows heading `No items match this status` and text `Try a different status or clear the filter`.
  - [ ] Existing tag filter empty state and unfiltered empty state are unchanged.
  - [ ] `cd frontend && bun run build && bun run lint` pass.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior covered by Task 5 Playwright tests.

## Task 5: Add Playwright coverage for the status filter UI

- **Execution mode:** sequential
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/tests/items.spec.ts`

- **Scope:**
  - Add tests under the `Items management` suite (e.g. a `Status filter` `test.describe` block following the existing `Tags` / `Status` setup):
    1. Status dropdown visible, defaults to **All**; selecting **Done** shows only Done items and hides Pending/In Progress items.
    2. Selecting **Pending** and **In Progress** filters accordingly.
    3. Selecting a status clears the tag input; typing a tag resets the status dropdown to **All**.
    4. Selecting **All** restores the full unfiltered list.
    5. When the selected status has no matching items, the `No items match this status` empty state is shown (with its supporting text).
  - Keep existing tag filter, status column, edit, delete, creation, and empty-state tests passing.
  - Reuse the existing per-suite auth setup and item creation helpers in the spec.

- **Acceptance criteria:**
  - [ ] New tests cover all five scenarios above under the existing authentication setup.
  - [ ] Tests use accessible selectors (e.g. `Filter by status` and `Filter by tag`).
  - [ ] Existing tests in `frontend/tests/items.spec.ts` still pass.

- **Tests to run / add:**
  - Start the stack (e.g. `docker compose run --rm backend bash scripts/prestart.sh` then `docker compose up -d --wait backend`, frontend on `http://localhost:5173`).
  - `cd frontend && bunx playwright test tests/items.spec.ts --workers=1`.
  - `cd frontend && bun run build && bun run lint`.

## Task 6: Final integrated verification

- **Execution mode:** sequential
- **Dependencies:** Tasks 1, 2, 3, 4, and 5
- **Files to touch:** none expected; fix failures only within the scope of the above tasks.

- **Scope:**
  - Re-run the complete verification suite on the feature branch.
  - Confirm backend API behavior (status filtering, invalid status 422, combined tag+status AND, owner/superuser scoping, pagination) and that tag-only behavior is unchanged.
  - Confirm the generated client matches the backend schema and no unrelated files (including `103fb11`) changed.
  - Confirm UI mutual exclusivity and empty states work end-to-end.

- **Acceptance criteria:**
  - [ ] Full backend test suite passes: `cd backend && uv run bash scripts/test.sh`.
  - [ ] Frontend build and lint pass: `cd frontend && bun run build && bun run lint`.
  - [ ] Playwright `frontend/tests/items.spec.ts` passes.
  - [ ] All prior plan task checkboxes are satisfied and no out-of-scope behavior was added.

- **Tests to run / add:**
  - `cd backend && uv run bash scripts/test.sh`
  - `cd frontend && bun run build && bun run lint`
  - `cd frontend && bunx playwright test tests/items.spec.ts --workers=1`
