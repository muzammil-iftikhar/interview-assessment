# Feature Spec: Item Status Field

Slug: `instead-of-the-done-checkbox-lets-replac`

## Summary

Add a brand-new `status` field to `Item`, replacing the "Done" checkbox concept with a three-state status control. Repo inspection confirmed there is no existing Done checkbox, `status`, or `done` field anywhere in the codebase; this feature introduces the field end-to-end (model, migration, API, generated client, UI).

Stored values are snake_case: `pending`, `done`, `in_progress`.
UI labels are: **Pending**, **Done**, **In Progress**.
Default for existing rows and new items: `pending`.

## Scope

- Backend:
  - Add `ItemStatus` string enum and `status` field to `Item` model.
  - Add Alembic migration with server-side default/backfill to `pending`.
  - Expose `status` on item create/read/update API responses.
  - Allow partial update of `status` via `PUT /api/v1/items/{id}`.
  - Return `422` for invalid or explicit-null `status`.
- Frontend:
  - Regenerate the OpenAPI client.
  - Add an inline **Status** column dropdown to the items table.
  - Add a **Status** select field to the Edit Item dialog.
- Tests:
  - Backend pytest coverage for defaults, update, partial update, validation.
  - Playwright coverage for inline status change and Edit Item status change.

## Non-Goals

- No status filter in the API or UI.
- No status field in the Add Item dialog (backend defaults new items to `pending`).
- No "Done" checkbox.
- No status changes to auth, ownership, superuser scoping, pagination, or tag filtering.
- No new dependencies; use the existing `frontend/src/components/ui/select.tsx` component.

## Data Model & API Contract

### Backend model (`backend/app/models.py`)

- Add:
  ```python
  class ItemStatus(str, Enum):
      PENDING = "pending"
      DONE = "done"
      IN_PROGRESS = "in_progress"
  ```
- `ItemBase` gets `status: ItemStatus = Field(default=ItemStatus.PENDING)`.
- `Item` table column:
  ```python
  status: ItemStatus = Field(
      default=ItemStatus.PENDING,
      sa_column=Column(
          String,
          nullable=False,
          server_default=text("'pending'"),
      ),
  )
  ```
  Stored in PostgreSQL as a `VARCHAR` with values `pending`/`done`/`in_progress`.
- `ItemCreate` inherits the default; requests without `status` create `pending`.
- `ItemPublic` inherits `status` and returns the snake_case string value.
- `ItemUpdate`:
  ```python
  status: ItemStatus | None = None
  ```
  - Omitted field preserves the current status (existing `exclude_unset=True` behavior in `update_item`).
  - Explicit `null` is rejected with `422` via a field validator (same pattern as `ItemUpdate.tags`).
  - Invalid values (e.g. `"inprogress"`, `"DONE"`) are rejected with `422` by Pydantic enum validation before any DB write.

### Endpoints (`backend/app/api/routes/items.py`)

- `POST /api/v1/items/`: returns `status: "pending"` unless a valid optional status is supplied; no handler change required.
- `GET /api/v1/items/` and `GET /api/v1/items/{id}`: responses include `status`; scoping/pagination/tag filter unchanged.
- `PUT /api/v1/items/{id}`: existing `item_in.model_dump(exclude_unset=True)` + `sqlmodel_update` handles partial status updates; ownership/superuser checks unchanged; no status filter query param.

### Alembic migration

- New revision at `backend/app/alembic/versions/<rev>_add_status_to_item.py`
  with `down_revision = '8f3c2a1b9d4e'` (current head, tags migration).
- `upgrade()`:
  - `op.add_column('item', sa.Column('status', sa.String(), nullable=False, server_default=sa.text("'pending'")))`
  - Existing rows are backfilled to `pending` by the server default.
- `downgrade()`:
  - `op.drop_column('item', 'status')`
- Do not edit the existing tags migration.

### Frontend generated client

- After backend model changes, run `bash scripts/generate-client.sh` from the repo root.
- Regenerated files under `frontend/src/client/` (e.g. `types.gen.ts`) must include the `ItemStatus` type/union and `status` on `ItemPublic`, `ItemCreate`, and `ItemUpdate`.
- Commit generated client changes; do not hand-edit generated files.

## UI Behavior

### Items table inline status (`frontend/src/components/Items/columns.tsx`)

- Add a **Status** column between **Tags** and the actions column.
- Each row renders a dropdown (existing `Select` component) whose trigger displays the current status label:
  - `pending` → "Pending"
  - `done` → "Done"
  - `in_progress` → "In Progress"
- Options in the dropdown use the same labels and submit snake_case values. Default/fallback for a missing value is `pending`.
- Selecting an option calls `ItemsService.updateItem({ path: { id }, body: { status: value } })` via React Query mutation.
- While the mutation is pending, disable that row's select; on success invalidate `["items"]`; on error use existing `handleError` toast.
- Add an accessible name to the trigger (e.g. `aria-label="Status for <title>"` or a labelled control) so Playwright can target a specific row.
- If a cell needs hooks, implement a small `StatusCell` component (in `columns.tsx` or a sibling component) rather than calling hooks inside the column definition.
- No checkbox is rendered.

### Edit Item dialog (`frontend/src/components/Items/EditItem.tsx`)

- Add `status` to the Zod form schema with the three enum values.
- Initialize `defaultValues.status` from `item.status ?? "pending"`.
- Render a `FormField` with `FormLabel` "Status" and the existing `Select` control, options labelled Pending / Done / In Progress.
- On submit include `status` in the `ItemUpdate` payload (alongside existing title/description/tags handling).
- Add Item dialog (`AddItem.tsx`) is unchanged and sends no status; backend defaults to `pending`.
- Items page (`frontend/src/routes/_layout/items.tsx`) is unchanged: no status filter.

## Testing

### Backend pytest (`backend/tests/api/routes/test_items.py`)

Add tests:
1. Creating an item without `status` returns and persists `status == "pending"`.
2. Creating with valid statuses (`done`, `in_progress`) persists snake_case values if supported by `ItemCreate`.
3. Updating only `status` to `done` and `in_progress` returns 200 and persists; reading back returns the new value.
4. Updating title/tags without `status` preserves the existing status.
5. Updating with invalid status (e.g. `"invalid"`, `"InProgress"`) returns `422` and leaves status unchanged.
6. Updating with explicit `{"status": null}` returns `422` and leaves status unchanged.
7. Existing tag/owner/permission tests continue to pass.

Migration verification: run `prestart` / `alembic upgrade head` against a DB with existing items and confirm rows read `pending`; verify downgrade/upgrade round-trip works.

### Playwright (`frontend/tests/items.spec.ts`)

Add tests under items management:
1. New item row shows **Pending** in the Status column by default.
2. Inline row dropdown: change status to **Done**, assert success/persistence after reload (row shows "Done").
3. Inline row dropdown: change status to **In Progress**, assert row shows "In Progress".
4. Edit Item dialog: status control is present with current value; change to **Done** / **In Progress**, save, assert row updated and dialog closes.
5. Existing tag, edit, delete, and empty-state tests continue to pass.

Authorization tests: normal user can update status only on own items; existing 403/404 behavior remains.

## Constraints

- Additive migration only; existing rows and API clients remain compatible.
- Stored/API values are exactly `pending`, `done`, `in_progress`; UI labels are exactly `Pending`, `Done`, `In Progress`.
- Default status is `pending` at DB, model, API, and UI fallback levels.
- Preserve existing owner/superuser scoping and pagination on all item endpoints.
- Do not add status filtering or Add Item status UI.
- Use existing project tooling: `uv` for backend/migrations/tests, `bun` for frontend build/lint/Playwright, existing Select component.
- Frontend client must be regenerated and committed with backend changes.
- All backend tests and targeted Playwright tests must pass before review; run `bun run build` and `bun run lint`.
