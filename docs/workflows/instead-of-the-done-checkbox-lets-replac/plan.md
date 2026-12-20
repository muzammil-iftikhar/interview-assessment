# Implementation Plan: Item Status Field

Feature spec: `docs/workflows/instead-of-the-done-checkbox-lets-replac/spec.md`

## Overview

Introduce a required `status` field on `Item` with stored/API values `pending`, `done`, `in_progress` and UI labels **Pending**, **Done**, **In Progress**. The change is additive: existing and new items default to `pending`, existing owner/superuser scoping and tag filtering stay unchanged, and no status filter or Add Item status control is added.

Execution order: backend model -> Alembic migration -> backend pytest coverage -> regenerate OpenAPI client -> parallel UI work (table status cell + Edit Item dialog) -> Playwright coverage -> final integrated verification.

## Task 1: Add ItemStatus model, status field, and update validation

- **Execution mode:** sequential
- **Dependencies:** none
- **Files to touch:**
  - `backend/app/models.py`

- **Scope:**
  - Add `ItemStatus(str, Enum)` with `PENDING = "pending"`, `DONE = "done"`, `IN_PROGRESS = "in_progress"`.
  - Add `status: ItemStatus = Field(default=ItemStatus.PENDING)` to `ItemBase` so `ItemCreate` and `ItemPublic` inherit it.
  - Add the `Item` table column as a non-null VARCHAR with server default `text("'pending'")` using `sa_column=Column(String, nullable=False, server_default=text("'pending'"))`.
  - Add `status: ItemStatus | None = None` to `ItemUpdate` and a field validator that rejects explicit `null` with `422`, matching the existing `tags` validator pattern. Omitted `status` must remain unset so `exclude_unset=True` preserves the current value.
  - Invalid values are rejected by Pydantic enum validation before any DB write.

- **Acceptance criteria:**
  - [x] `ItemStatus` exists with exactly the three required snake_case values.
  - [x] `ItemBase.status` defaults to `ItemStatus.PENDING`.
  - [x] `Item` has a non-null `status` column whose database default is `'pending'`.
  - [x] `POST /api/v1/items/` without `status` returns `"pending"`; valid explicit statuses are accepted.
  - [x] `ItemPublic` responses include `status`.
  - [x] `ItemUpdate` allows omitted `status`, accepts the three valid values, rejects invalid/case-mismatched values, and rejects explicit `null`.
  - [x] No handler changes are needed in `backend/app/api/routes/items.py`; existing scoping and tag filtering remain intact.

- **Tests to run / add:**
  - Run `cd backend && uv run python -c "from app.models import Item, ItemStatus, ItemCreate, ItemUpdate; assert ItemStatus.PENDING == 'pending'; assert ItemCreate(title='x').status == ItemStatus.PENDING"`.
  - Run `cd backend && uv run ruff check app/models.py` and `cd backend && uv run mypy app/models.py` (or the project lint/type command used in CI).
  - Full API behavior is covered by Task 3 tests.

## Task 2: Add Alembic migration for Item.status

- **Execution mode:** sequential
- **Dependencies:** Task 1
- **Files to touch:**
  - `backend/app/alembic/versions/<rev>_add_status_to_item.py` (new migration file)
  - Do not edit `backend/app/alembic/versions/8f3c2a1b9d4e_add_tags_to_item.py`.

- **Scope:**
  - Create a new revision whose `down_revision = '8f3c2a1b9d4e'`.
  - In `upgrade()`, call `op.add_column('item', sa.Column('status', sa.String(), nullable=False, server_default=sa.text("'pending'")))`. PostgreSQL backfills existing rows to `pending` through the server default.
  - In `downgrade()`, call `op.drop_column('item', 'status')`.

- **Acceptance criteria:**
  - [ ] Only one Alembic head exists and its revision chain follows `8f3c2a1b9d4e`.
  - [ ] Upgrading a database that already contains items adds `status` and existing rows read `pending`.
  - [ ] Downgrade drops `status`; re-upgrade restores the column and default.
  - [ ] Existing tags migration is unchanged.

- **Tests to run / add:**
  - Check heads: `cd backend && uv run alembic heads`.
  - Against the Postgres DB (with an existing item present): `cd backend && uv run alembic upgrade head`, verify `SELECT DISTINCT status FROM item;` returns `pending`, then `uv run alembic downgrade -1`, verify the column is gone, then `uv run alembic upgrade head`.
  - Run `cd backend && uv run bash scripts/prestart.sh` to verify prestart migrations apply cleanly.

## Task 3: Add backend pytest coverage for item status

- **Execution mode:** sequential
- **Dependencies:** Tasks 1 and 2
- **Files to touch:**
  - `backend/tests/api/routes/test_items.py`

- **Scope:**
  - Add tests covering:
    1. Creating an item without `status` returns and persists `status == "pending"` (check both response and DB row).
    2. Creating with valid statuses `done` and `in_progress` persists the snake_case values.
    3. Updating only `status` to `done` and `in_progress` returns 200 and persists; GET returns the new value.
    4. Updating title/tags without `status` preserves the existing status.
    5. Updating with invalid statuses such as `"invalid"` and `"InProgress"` returns `422` and leaves the stored status unchanged.
    6. Updating with explicit `{"status": null}` returns `422` and leaves the stored status unchanged.
    7. Authorization check that a normal user cannot update another owner's item status (existing `403` behavior) and that owners can update their own status.

- **Acceptance criteria:**
  - [ ] All new status tests are added to `backend/tests/api/routes/test_items.py`.
  - [ ] Existing tag, owner scoping, permission, pagination, and tag-filter tests still pass unchanged.
  - [ ] Invalid and explicit-null status updates produce no database mutation.
  - [ ] All backend tests pass with coverage.

- **Tests to run / add:**
  - Target the file first: `cd backend && uv run pytest tests/api/routes/test_items.py -q`.
  - Run the full backend test script: `cd backend && uv run bash scripts/test.sh`.

## Task 4: Regenerate the frontend OpenAPI client

- **Execution mode:** sequential
- **Dependencies:** Task 1
- **Files to touch (generated only):**
  - `frontend/openapi.json`
  - `frontend/src/client/types.gen.ts`
  - `frontend/src/client/sdk.gen.ts` (only if generated output changes)
  - `frontend/src/client/index.ts` and other generated files under `frontend/src/client/` as produced by the generator

- **Scope:**
  - Run `bash scripts/generate-client.sh` from the repository root. Do not hand-edit generated files.
  - Verify generated output includes `ItemStatus` and `status` on `ItemPublic`, `ItemCreate`, and `ItemUpdate`.

- **Acceptance criteria:**
  - [ ] Client is regenerated from the updated backend OpenAPI schema, not edited manually.
  - [ ] `frontend/src/client/types.gen.ts` exposes the `ItemStatus` type/union with `pending | done | in_progress`.
  - [ ] `ItemPublic`, `ItemCreate`, and `ItemUpdate` generated types include `status` appropriately.
  - [ ] `cd frontend && bun run build` and `cd frontend && bun run lint` pass on the regenerated client.

- **Tests to run / add:**
  - `bash scripts/generate-client.sh` (from repo root).
  - `cd frontend && bun run build && bun run lint`.

## Task 5: Add inline Status column to the items table

- **Execution mode:** `parallel-group-1`
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/src/components/Items/columns.tsx` (add a local `StatusCell` component in this file, or a sibling `StatusCell.tsx` only if needed)

- **Scope:**
  - Add a **Status** column between **Tags** and the actions column.
  - Implement a `StatusCell` component (no hooks directly in the column definition) that:
    - Maps `pending -> Pending`, `done -> Done`, `in_progress -> In Progress`, with missing values falling back to `pending`.
    - Uses the existing `Select` component from `frontend/src/components/ui/select.tsx`.
    - Calls `ItemsService.updateItem({ path: { id }, body: { status: value } })` through a React Query mutation.
    - Disables that row's select while the mutation is pending.
    - Invalidates `["items"]` on success and uses the existing `handleError` toast pattern on error.
    - Gives the trigger an accessible name such as `aria-label="Status for <title>"` so Playwright can target a specific row.
  - Render no checkbox anywhere in the status column.
  - Do not modify Add Item, the items page filter, or backend files.

- **Acceptance criteria:**
  - [ ] Status column appears between Tags and actions.
  - [ ] Select trigger displays the current status label and options use the required UI labels, submitting snake_case values.
  - [ ] Missing/undefined status displays `Pending` and sends no accidental invalid value.
  - [ ] Row select is disabled while its update mutation is pending.
  - [ ] Success invalidates `["items"]`; error goes through `handleError`.
  - [ ] Trigger has a row-specific accessible name.
  - [ ] No checkbox is rendered for status.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior is covered by Task 7 Playwright tests.

## Task 6: Add Status field to the Edit Item dialog

- **Execution mode:** `parallel-group-1`
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/src/components/Items/EditItem.tsx`

- **Scope:**
  - Add `status` to the Zod form schema as an enum of `pending`, `done`, `in_progress`.
  - Initialize `defaultValues.status` from `item.status ?? "pending"`.
  - Render a `FormField` with `FormLabel` "Status" using the existing `Select` control and options labelled **Pending**, **Done**, **In Progress**.
  - Include `status` in the `ItemUpdate` payload on submit alongside the existing title/description/tags handling.
  - Leave `AddItem.tsx` and `frontend/src/routes/_layout/items.tsx` unchanged; Add Item sends no status and the backend defaults it.

- **Acceptance criteria:**
  - [ ] Edit Item form validates status against the three allowed values.
  - [ ] Dialog opens with the item's current status selected, defaulting to `pending` if missing.
  - [ ] Saving sends `status` in the update payload and retains existing title/description/tags behavior.
  - [ ] Status label is accessible as "Status" for Playwright interaction.
  - [ ] Add Item dialog and items page remain unchanged.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior is covered by Task 7 Playwright tests.

## Task 7: Add Playwright coverage for item status UI

- **Execution mode:** sequential
- **Dependencies:** Tasks 5 and 6 (merge both parallel-group-1 worktrees back first)
- **Files to touch:**
  - `frontend/tests/items.spec.ts`

- **Scope:**
  - Add status tests under the `Items management` suite:
    1. A newly created item row shows **Pending** in the Status column by default.
    2. Inline row dropdown changes status to **Done**; assert success and that reloading shows **Done** in the row.
    3. Inline row dropdown changes status to **In Progress**; assert the row shows **In Progress**.
    4. Edit Item dialog shows the status control with the current value; change to **Done** / **In Progress**, save, assert the row updates and the dialog closes.
  - Keep all existing tag, edit, delete, empty-state, and creation tests passing.
  - Target the row control using the accessible name added in Task 5 and/or a labelled Edit Item Status field.

- **Acceptance criteria:**
  - [ ] New tests cover default Pending, inline Done persistence after reload, inline In Progress, and Edit Item status change.
  - [ ] Tests use the existing `Items management` auth setup and user flows.
  - [ ] Existing tests in `frontend/tests/items.spec.ts` still pass.

- **Tests to run / add:**
  - Start the app stack (for example `docker compose run --rm backend bash scripts/prestart.sh` then `docker compose up -d --wait backend`, with frontend available on `http://localhost:5173`).
  - Run `cd frontend && bunx playwright test tests/items.spec.ts --workers=1`.
  - Run `cd frontend && bun run build && bun run lint`.

## Task 8: Final integrated verification

- **Execution mode:** sequential
- **Dependencies:** Tasks 1, 2, 3, 4, 5, 6, and 7
- **Files to touch:** none expected; fix failures only within the scope of the above tasks.

- **Scope:**
  - Re-run the complete verification suite on the merged feature branch.
  - Verify migrations apply from a database containing existing items and that a downgrade/upgrade round-trip succeeds.
  - Confirm API scoping, tag filtering, pagination, and existing tests remain intact.
  - Confirm the generated client matches the backend schema and no unrelated files changed.

- **Acceptance criteria:**
  - [ ] Full backend test suite passes: `cd backend && uv run bash scripts/test.sh`.
  - [ ] Migration backfill and downgrade/upgrade round-trip are verified against Postgres.
  - [ ] Frontend build and lint pass: `cd frontend && bun run build && bun run lint`.
  - [ ] Playwright `frontend/tests/items.spec.ts` passes.
  - [ ] All prior plan task checkboxes are satisfied and no out-of-scope behavior (status filter, Add Item status UI, Done checkbox) was added.

- **Tests to run / add:**
  - `cd backend && uv run bash scripts/test.sh`
  - Migration round-trip commands from Task 2.
  - `cd frontend && bun run build && bun run lint`
  - `cd frontend && bunx playwright test tests/items.spec.ts --workers=1`
