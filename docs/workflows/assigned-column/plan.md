# Implementation Plan: Item Assigned Field

Feature spec: `docs/workflows/assigned-column/spec.md`

## Overview

Add a plain-text `assigned` field to `Item`: non-null string, default `""`, max 255 characters after trimming. Store it, return it on item APIs, add an additive Alembic migration, regenerate the frontend OpenAPI client, show an **Assigned** column in the items table (display `Unassigned` when empty), and add **Assigned** text inputs to the Add Item and Edit Item dialogs. No user relation/FK, no assigned filtering or searching, no inline table editing.

Execution order:

1. Backend model + validation (sequential)
2. Alembic migration (sequential)
3. Backend pytest coverage (sequential)
4. Regenerate OpenAPI client (sequential)
5. Parallel group 1: table column, Add Item field, Edit Item field (three disjoint files)
6. Playwright coverage (sequential, after parallel group 1 merges)
7. Final integrated verification (sequential)

Scope guardrails for every task: keep `backend/app/api/routes/items.py` scoping, tag/status filters, ordering, and pagination unchanged; never hand-edit generated client files; no new dependencies; no unrelated edits.

## Task 1: Add assigned field to Item model and validation

- **Execution mode:** sequential
- **Dependencies:** none
- **Files to touch:**
  - `backend/app/models.py`

- **Scope:**
  - Add `assigned: str = Field(default="", max_length=255)` to `ItemBase` so `ItemCreate` and `ItemPublic` inherit it. Add a `mode="before"` field validator that strips leading/trailing whitespace from string values (so the 255-character limit is evaluated after trimming; whitespace-only becomes `""`). Explicit `null` is rejected by Pydantic's non-null `str` validation with `422`.
  - Add `assigned: str | None = Field(default=None, max_length=255)` to `ItemUpdate` with a `mode="before"` field validator that rejects explicit `None` (raise `ValueError("assigned cannot be null")`, matching the existing tags/status null-rejection pattern) and strips provided string values. An omitted `assigned` must remain unset so `exclude_unset=True` preserves the stored value.
  - Add the `assigned` table column on `Item`:
    ```python
    assigned: str = Field(
        default="",
        sa_column=Column(
            String(255),
            nullable=False,
            server_default=text("''"),
        ),
    )
    ```
  - Do not add any query parameter or logic to `backend/app/api/routes/items.py`.

- **Acceptance criteria:**
  - [ ] `ItemBase`, `ItemCreate`, `ItemPublic` expose `assigned: str` defaulting to `""`, max length 255.
  - [ ] Leading/trailing whitespace is trimmed before length validation and persistence; whitespace-only normalizes to `""`.
  - [ ] Explicit `assigned: null` on create is rejected with `422`.
  - [ ] `ItemUpdate.assigned` accepts omitted (preserved), accepts trimmed strings and `""`, rejects explicit `null` with `422`, and rejects values longer than 255 after trimming with `422`.
  - [ ] `Item` table column is `VARCHAR(255) NOT NULL DEFAULT ''` with Python default `""`.
  - [ ] `backend/app/api/routes/items.py` is unchanged.

- **Tests to run / add:**
  - Focused import/validation sanity from `backend/`:
    ```bash
    cd backend && uv run python -c "from app.models import ItemCreate, ItemUpdate; assert ItemCreate(title='x').assigned == ''; assert ItemCreate(title='x', assigned='  Alice  ').assigned == 'Alice'; assert ItemUpdate(title='x').assigned is None; assert ItemUpdate(assigned='  Bob  ').assigned == 'Bob'"
    ```
  - Lint/type checks for the touched file:
    ```bash
    cd backend && uv run ruff check app/models.py && uv run ruff format app/models.py --check
    cd backend && uv run mypy app/models.py && uv run ty check app/models.py
    ```
  - Full API behavior is covered by Task 3.

## Task 2: Add Alembic migration for Item.assigned

- **Execution mode:** sequential
- **Dependencies:** Task 1
- **Files to touch:**
  - `backend/app/alembic/versions/d5e6f7a8b9c0_add_assigned_to_item.py` (new migration; create via `uv run alembic revision -m "Add assigned to item"` and use this revision id)
  - Do not modify any existing migration, including `c4a9e7b2d6f1_add_status_to_item.py`.

- **Scope:**
  - `revision = "d5e6f7a8b9c0"`, `down_revision = "c4a9e7b2d6f1"` (current head).
  - `upgrade()`:
    ```python
    op.add_column(
        "item",
        sa.Column(
            "assigned",
            sa.String(length=255),
            nullable=False,
            server_default=sa.text("''"),
        ),
    )
    ```
  - Existing rows are backfilled to `""` by the server default.
  - `downgrade()`: `op.drop_column("item", "assigned")`.

- **Acceptance criteria:**
  - [ ] Exactly one Alembic head exists and it is `d5e6f7a8b9c0` with `down_revision = "c4a9e7b2d6f1"`.
  - [ ] Upgrading a database containing existing items adds `item.assigned` as `VARCHAR(255) NOT NULL DEFAULT ''` and every existing row reads `assigned == ""`.
  - [ ] Downgrade to `c4a9e7b2d6f1` drops `assigned`; re-upgrade succeeds.
  - [ ] Migration column type/nullability/default matches the model in Task 1.
  - [ ] No existing migration file is changed.

- **Tests to run / add:**
  - Ensure Postgres is running, then from `backend/`:
    ```bash
    docker compose up -d db
    cd backend && uv run alembic heads
    cd backend && uv run alembic upgrade head
    docker compose exec -T db psql -U postgres -d app -c "\d item"
    docker compose exec -T db psql -U postgres -d app -c "SELECT count(*) FILTER (WHERE assigned = '') AS backfilled, count(*) AS total FROM item;"
    cd backend && uv run alembic downgrade c4a9e7b2d6f1
    docker compose exec -T db psql -U postgres -d app -c "\d item"
    cd backend && uv run alembic upgrade head
    ```
  - Verify `prestart` applies cleanly:
    ```bash
    cd backend && uv run bash scripts/prestart.sh
    ```

## Task 3: Add backend pytest coverage for item assigned field

- **Execution mode:** sequential
- **Dependencies:** Tasks 1 and 2
- **Files to touch:**
  - `backend/tests/api/routes/test_items.py`
  - `backend/tests/utils/item.py` (only if an optional `assigned` parameter is useful; keep existing `create_random_item(db)` behavior unchanged)

- **Scope:**
  - Follow the existing fixtures/helpers/style in `test_items.py` (e.g. `_create_item`, `_create_user_headers`, `_stored_status` -> add an `_stored_assigned` helper). Extend test helpers only additively so existing call sites remain unchanged.
  - Add tests covering:
    1. Create without `assigned` returns `assigned == ""` and persists `""`.
    2. Create with `assigned: "  Alice  "` returns/persists `"Alice"` (including on read-back).
    3. Create with `assigned: ""` and whitespace-only `"   "` returns/persists `""`.
    4. Create with `assigned: null` returns `422` and creates no item.
    5. Create with a trimmed value of 255 characters succeeds; 256 characters (including when padded with whitespace that trims to 256) returns `422`.
    6. Update `assigned` to a new value with surrounding whitespace returns the trimmed value and persists on read-back.
    7. Update `title`/`tags`/`status` with `assigned` omitted preserves the existing `assigned` value.
    8. Update `assigned` to `""` or whitespace-only clears it to `""`.
    9. Update with `assigned: null` returns `422` and preserves the previous value.
    10. Update with over-length `assigned` (>255 after trim) returns `422` and preserves the previous value.
    11. Permissions: a normal user can update `assigned` on their own item; updating another owner's item's `assigned` returns `403` and leaves it unchanged. Existing `403`/`404`, pagination, tag/status filter, and superuser scoping tests remain green.

- **Acceptance criteria:**
  - [ ] New tests cover all eleven scenarios above in `backend/tests/api/routes/test_items.py`.
  - [ ] Existing tag, status, permission, not-found, pagination, tag/status filter, and scoping tests pass unchanged.
  - [ ] No changes to `backend/app/api/routes/items.py`.

- **Tests to run / add:**
  - Targeted with DB available:
    ```bash
    cd backend && uv run pytest tests/api/routes/test_items.py -q
    ```
  - Full backend suite with coverage/lint/format:
    ```bash
    cd backend && uv run bash scripts/test.sh
    ```

## Task 4: Regenerate the frontend OpenAPI client

- **Execution mode:** sequential
- **Dependencies:** Task 1 (backend model/API schema updated)
- **Files to touch (generated only):**
  - `frontend/openapi.json`
  - `frontend/src/client/types.gen.ts`
  - `frontend/src/client/sdk.gen.ts` and other files under `frontend/src/client/` only if the generator changes them

- **Scope:**
  - Run `bash scripts/generate-client.sh` from the repository root. Do not hand-edit generated files.
  - Confirm generated types include `assigned` on `ItemPublic`, `ItemCreate`, and `ItemUpdate` (for `ItemUpdate`, the generated type may be optional/nullable because of the Python union; the backend still rejects explicit `null` with `422`).
  - Commit the regenerated client on the feature branch before starting the frontend UI tasks.

- **Acceptance criteria:**
  - [ ] Client is regenerated by `bash scripts/generate-client.sh`, never edited manually.
  - [ ] `frontend/src/client/types.gen.ts` exposes `assigned` on `ItemPublic`, `ItemCreate`, and `ItemUpdate`.
  - [ ] `frontend/openapi.json` includes the `assigned` field (with max length 255) on the item schemas.
  - [ ] `cd frontend && bun run build && bun run lint` pass on the regenerated client.

- **Tests to run / add:**
  - `bash scripts/generate-client.sh` (from repo root).
  - `cd frontend && bun run build && bun run lint`.

## Task 5: Add Assigned column to the items table

- **Execution mode:** `parallel-group-1` (disjoint file; may run in a worktree concurrently with Tasks 6 and 7)
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/src/components/Items/columns.tsx`

- **Scope:**
  - Add a column with header **Assigned** and id/accessorKey `assigned`, placed between **Tags** and **Status** (before the status column and actions).
  - Cell displays `item.assigned` when non-empty (already trimmed by backend). Use a safe fallback `(row.original.assigned ?? "")` so rows from legacy/pre-regeneration responses do not crash.
  - When the value is empty/missing, render placeholder text **Unassigned** using the existing muted/italic style pattern (e.g. `className="text-muted-foreground italic"`, like "No tags").
  - Display only: no inline edit control, no filter input, no sort controls.
  - Do not modify `AddItem.tsx`, `EditItem.tsx`, or `items.tsx`.

- **Acceptance criteria:**
  - [ ] Assigned column appears between Tags and Status with header `Assigned`.
  - [ ] Non-empty value renders as text; empty/missing renders `Unassigned` in muted italic style.
  - [ ] No crash when `assigned` is missing/null on a row.
  - [ ] No assigned filter, search, sort control, or inline edit is added.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior is covered by Task 8 Playwright tests.

## Task 6: Add Assigned field to the Add Item dialog

- **Execution mode:** `parallel-group-1` (disjoint file; may run in a worktree concurrently with Tasks 5 and 7)
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/src/components/Items/AddItem.tsx`

- **Scope:**
  - Add `assigned` to the Zod form schema as an optional string with max 255 validation (e.g. `z.string().max(255, { message: "Assigned must be 255 characters or less" }).optional()`); empty is allowed.
  - Default value: `assigned: ""`.
  - Render a `FormField` named `assigned` with `FormLabel` **Assigned**, a simple `Input` (`type="text"`, `placeholder="Assigned"`), and `FormMessage`.
  - Include `assigned` in the `ItemCreate` payload on submit (sending `""` when left blank is acceptable; backend normalizes). Keep the existing `ItemCreateWithTags` typing consistent with the regenerated client (e.g. `assigned: data.assigned ?? ""` if needed).
  - Do not change existing title/description/tags behavior or validation, and do not touch other files.

- **Acceptance criteria:**
  - [ ] Add Item dialog shows an **Assigned** text input with placeholder `Assigned`.
  - [ ] Form defaults `assigned` to `""`; blank submit sends `""` or omits it without error.
  - [ ] Over-255-character input shows a validation message and does not submit.
  - [ ] Existing title/description/tags field behavior and layouts remain unchanged.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior is covered by Task 8 Playwright tests.

## Task 7: Add Assigned field to the Edit Item dialog

- **Execution mode:** `parallel-group-1` (disjoint file; may run in a worktree concurrently with Tasks 5 and 6)
- **Dependencies:** Task 4
- **Files to touch:**
  - `frontend/src/components/Items/EditItem.tsx`

- **Scope:**
  - Add `assigned` to the Zod form schema as an optional string with max 255 validation (empty allowed), matching the Add Item validation.
  - Initialize `defaultValues.assigned` from `item.assigned ?? ""`.
  - Render a `FormField` named `assigned` with `FormLabel` **Assigned**, a simple `Input` (`type="text"`, `placeholder="Assigned"`), and `FormMessage`.
  - Include `assigned` in the `ItemUpdate` payload on submit alongside existing title/description/tags/status handling (the existing spread of form data plus tags parsing should include it; ensure TypeScript types accept it).
  - Clearing the input and saving sends `assigned: ""` so the table shows **Unassigned**.
  - Do not change existing title/description/tags/status behavior and do not touch other files.

- **Acceptance criteria:**
  - [ ] Edit Item dialog opens with **Assigned** initialized from the item's stored value (falling back to `""`).
  - [ ] Saving a new value sends `assigned` in the update payload and keeps existing fields unchanged.
  - [ ] Clearing the input and saving sends `assigned: ""` (or whitespace, which backend normalizes to `""`).
  - [ ] Over-255-character input shows a validation message and does not submit.
  - [ ] Add Item, items page, and column files remain unchanged by this task.

- **Tests to run / add:**
  - `cd frontend && bun run build && bun run lint`.
  - Interactive behavior is covered by Task 8 Playwright tests.

## Task 8: Add Playwright coverage for item assigned UI

- **Execution mode:** sequential
- **Dependencies:** Tasks 5, 6, and 7 (merge all `parallel-group-1` worktrees back into the feature branch first)
- **Files to touch:**
  - `frontend/tests/items.spec.ts`

- **Scope:**
  - Add an `Assigned` `test.describe` block under the existing `Items management` suite (reusing its auth setup and the existing item creation/dialog flows), covering:
    1. Creating an item with Assigned filled shows the typed/trimmed value in its row in the Assigned column (e.g. fill `"  Alice  "` and assert no extra spaces? Use an unambiguous expected value such as `"Alice"`; if testing trimming, expect trimmed text).
    2. Creating an item without Assigned shows **Unassigned** in its row.
    3. Editing an item's Assigned updates the column and closes the dialog; reopening the Edit dialog shows the stored value; the value persists after `page.reload()`.
    4. Clearing Assigned in Edit Item and saving shows **Unassigned**.
  - Use accessible selectors consistent with existing tests (e.g. `page.getByLabel("Assigned")` inside dialogs, row-scoped locators via `page.getByRole("row").filter({ hasText: title })`).
  - Keep all existing tag, status, status filter, edit/delete, creation, and empty-state tests passing.

- **Acceptance criteria:**
  - [ ] New tests cover all four scenarios above under the existing authentication setup.
  - [ ] Existing tests in `frontend/tests/items.spec.ts` still pass.
  - [ ] No assigned filter or search UI is added or tested.

- **Tests to run / add:**
  - Start the stack with the updated backend:
    ```bash
    docker compose run --rm backend bash scripts/prestart.sh
    docker compose up -d --wait backend
    ```
  - Run Playwright:
    ```bash
    cd frontend && bunx playwright test tests/items.spec.ts --workers=1
    ```
  - Build/lint:
    ```bash
    cd frontend && bun run build && bun run lint
    ```

## Task 9: Final integrated verification

- **Execution mode:** sequential
- **Dependencies:** Tasks 1, 2, 3, 4, 5, 6, 7, and 8
- **Files to touch:** none expected; fix failures only within the scope of the above tasks.

- **Scope:**
  - Re-run the complete verification suite on the merged feature branch.
  - Confirm migration applies to a database containing existing items (existing rows read `assigned == ""`) and that downgrade/upgrade round-trip succeeds.
  - Confirm API behavior: `assigned` returned on create/read/list/update, omitted create defaults to `""`, trimming, empty/whitespace clears, explicit `null` returns `422`, over-255 trimmed values return `422`, omitted update preserves value, and owner/superuser scoping, pagination, tag filter, and status filter are unchanged.
  - Confirm generated client matches the backend schema and no unrelated files changed (only `backend/app/models.py`, the new migration, `backend/tests/api/routes/test_items.py` (and optionally `backend/tests/utils/item.py`), generated `frontend/openapi.json` / `frontend/src/client/`, `columns.tsx`, `AddItem.tsx`, `EditItem.tsx`, `frontend/tests/items.spec.ts`, plus the workflow docs).
  - Confirm no assigned filter/search/relation exists.

- **Acceptance criteria:**
  - [ ] Full backend test suite/lint/format passes: `cd backend && uv run bash scripts/test.sh`.
  - [ ] Migration upgrade/backfill/downgrade/re-upgrade verified against Postgres.
  - [ ] Frontend build and lint pass: `cd frontend && bun run build && bun run lint`.
  - [ ] Playwright `frontend/tests/items.spec.ts` passes.
  - [ ] No out-of-scope behavior or files changed; all prior task checkboxes satisfied.

- **Tests to run / add:**
  - ```bash
    cd backend && uv run bash scripts/test.sh
    cd frontend && bun run build && bun run lint
    ```
  - Migration round-trip commands from Task 2.
  - Start backend (`docker compose run --rm backend bash scripts/prestart.sh` then `docker compose up -d --wait backend`) and run:
    ```bash
    cd frontend && bunx playwright test tests/items.spec.ts --workers=1
    ```
  - Inspect changed files:
    ```bash
    git diff --stat master...HEAD
    ```
