# Feature Spec: Item Status Filter

Slug: `i-want-to-filter-the-done-tasks`

Branch: `feat/i-want-to-filter-the-done-tasks`

## Summary

Add a status filter to the app's Items page and the backing `GET /api/v1/items/` endpoint. The item model already has an `ItemStatus` enum (`pending`, `in_progress`, `done`) and inline/dialog status editing from the previous feature; this feature lets a user narrow the items list to a chosen status.

- API: new optional `status` query parameter on `GET /api/v1/items/` accepting `pending | in_progress | done`.
- UI: a **Status** dropdown on the Items page with options **All**, **Pending**, **In Progress**, **Done**.
- The existing tag filter remains and is mutually exclusive with the status filter in the UI: selecting a status clears the tag input, and typing a tag clears the status selection. At the API level, `tag` and `status` remain independent, combinable query parameters.

This is a standalone status filter only; it does not replace or alter the tag filter contract.

## Scope

- Backend:
  - Add optional `status: ItemStatus | None = None` query param to `GET /api/v1/items/`.
  - Filter by exact status using a parameterized SQLModel predicate (`Item.status == status`), applied to both count and data queries.
  - Return `422` for invalid `status` values via FastAPI enum validation.
  - Keep `tag` and `status` as independent params: if both are supplied, apply both filters (AND).
  - Preserve owner/superuser scoping, ordering, and pagination.
- Frontend:
  - Regenerate the OpenAPI client so `readItems` accepts the `status` query param.
  - Add a **Status** dropdown (existing `Select` component) to the Items page with All / Pending / In Progress / Done.
  - Make tag input and status dropdown mutually exclusive in the UI.
  - Pass the selected status to `ItemsService.readItems` and include it in the React Query key.
  - Add an empty-state message for an active status filter with no matches.
- Tests:
  - Backend pytest coverage for filtering by each status, invalid status, combined with tag, owner/superuser scoping, and pagination.
  - Playwright coverage for status filtering, mutual exclusivity with tag filter, empty state, and clearing back to All.

## Non-Goals

- No change to the tag filter API contract or tag filtering behavior; `tag` remains supported exactly as-is.
- No status filter on the Backlog.md board; this targets the app's items only.
- No Done-only toggle; the control is a general status filter.
- No multi-status or multi-tag filtering (one status value at a time; API takes a single `status` value).
- No changes to item create/update, status editing UI, status column, auth, ownership, superuser scoping, pagination, or Add Item/Edit Item dialogs.
- Do not modify or "fix" unrelated code. In particular, commit `103fb11` ("demo: seed critical SQL injection for judge rejection") on this branch is a deliberate, pre-existing demo change outside this feature's scope: leave it untouched and do not reformat/refactor the existing tag query code.
- No new dependencies; use the existing `Select` and `Input` components.

## API Contract

### Query parameter (`backend/app/api/routes/items.py`)

```python
@router.get("/", response_model=ItemsPublic)
def read_items(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
    tag: str | None = None,
    status: ItemStatus | None = None,
) -> Any:
```

- `status` is optional; omitted or empty means no status filter.
- Accepted values: `pending`, `in_progress`, `done` (case-sensitive, snake_case, matching `ItemStatus`).
- Invalid values (e.g. `status=invalid`, `status=InProgress`, `status=DONE`) are rejected with HTTP `422` by FastAPI/Pydantic enum validation before any query runs.
- Filtering behavior:
  - When `status` is provided, add `Item.status == status` to both the count statement and the items statement. Use the SQLModel column comparison (parameterized bind), never raw string interpolation.
  - When `tag` is provided, existing tag filter logic is unchanged.
  - When both are provided, both predicates apply (logical AND).
  - When neither is provided, behavior is identical to today.
- Scoping, ordering (`created_at DESC`), `skip`/`limit` pagination, and response shape (`ItemsPublic { data, count }`) are unchanged. `count` reflects the total matching items for the active filters under the current user's scope.
- Existing endpoints (`GET /api/v1/items/{id}`, `POST`, `PUT`, `DELETE`) are unchanged.

### Backward compatibility

- Existing callers that omit `status` get the same behavior as before.
- Tag-only, tag+status, status-only, and status-only for a normal user vs superuser all behave consistently with owner scoping: non-superusers only ever see their own items; superusers see all matching items.

## Frontend

### Generated client

- After the backend change, run `bash scripts/generate-client.sh` from the repo root.
- Regenerated files under `frontend/src/client/` must include the optional `status` query parameter on the `readItems` request type (accepting `"pending" | "in_progress" | "done"` / `ItemStatus`).
- Commit generated client changes; do not hand-edit generated files.

### Items page (`frontend/src/routes/_layout/items.tsx`)

- Query options:
  - `ItemsQuery` gains optional `status?: ItemStatus` (alongside `skip`, `limit`, `tag`).
  - Build the query object with whichever filters are active.
  - Query key: `["items", { tag: tag ?? "", status: status ?? "" }]` (or equivalent including both values) so switching filters refetches and caches independently.
- Controls layout: keep the existing tag `Input` (`aria-label="Filter by tag"`) and add a status `Select` next to it.
  - Accessible name for the status control: `aria-label="Filter by status"` (or an associated labelled control).
  - Options and values:
    - **All** → no `status` query param (use a sentinel such as `"all"` internally; never send `status=all` to the API).
    - **Pending** → `pending`
    - **In Progress** → `in_progress`
    - **Done** → `done`
- Mutual exclusivity (UI only, not API):
  - Selecting any status other than All clears the tag input (sets `tagFilter` to `""`).
  - Selecting All only clears the status filter; it does not restore or set a tag.
  - Typing into the tag input (onChange producing a non-empty value) resets the status selection to All.
  - At most one filter is active at any time, so the page never sends both `tag` and `status`.
- Filter state and rendering:
  - `ItemsTableContent` receives both `tag` and `status` (or one active filter) and passes them to the query.
  - Without active filters, the existing "You don't have any items yet" empty state is unchanged.
  - With an active tag filter and no results, the existing "No items match this tag" empty state is unchanged.
  - With an active status filter and no results, render a matching empty state:
    - Heading: `No items match this status`
    - Supporting text: `Try a different status or clear the filter`
- No changes to `columns.tsx`, `AddItem.tsx`, `EditItem.tsx`, or status editing behavior.

## Testing

### Backend pytest (`backend/tests/api/routes/test_items.py`)

Add tests:
1. Filter by `done`: returns only the current user's items with `status == "done"`, with accurate `count`; items with other statuses are excluded.
2. Filter by `pending` and `in_progress` each return only matching items.
3. Invalid status (e.g. `status=invalid`, `status=InProgress`) returns `422`.
4. Omitting `status` returns all of the user's items (existing behavior preserved).
5. Status + tag combined: returns items matching both status and tag; neither filter alone leaks non-matching items.
6. Tag-only filter behavior remains unchanged (existing tag tests still pass).
7. Owner scoping: a normal user filtering by status only sees their own items, even when another user has items with the same status.
8. Superuser scoping: a superuser filter returns matching items across owners.
9. Pagination: `skip`/`limit` apply within the status-filtered set and `count` is the total filtered count, not the page length.

### Playwright (`frontend/tests/items.spec.ts`)

Add tests under items management:
1. Status dropdown is visible with default **All**; selecting **Done** shows only Done items and hides Pending/In Progress items.
2. Selecting **Pending** and **In Progress** filters accordingly.
3. Selecting a status clears the tag input; typing a tag resets the status dropdown to **All**.
4. Clearing/selecting **All** restores the full unfiltered list.
5. When the selected status has no matching items, the "No items match this status" empty state is shown.
6. Existing tag filter, edit, delete, and empty-state tests continue to pass.

Run targeted Playwright tests (`bunx playwright test` from `frontend/` with the stack running), plus `bun run build` and `bun run lint`. Backend tests: `cd backend && uv run bash scripts/test.sh` (or the compose test runner) with DB available.

## Constraints

- Backward-compatible, additive API change; existing callers and tag-only behavior are unchanged.
- Stored/API status values are exactly `pending`, `in_progress`, `done`; UI labels are **All**, **Pending**, **In Progress**, **Done**.
- Status filtering must be implemented with parameterized queries (`Item.status == status`), not string interpolation.
- Preserve existing owner/superuser scoping, ordering, and pagination.
- Respect the existing tag filter code and contract; do not modify unrelated code, and leave commit `103fb11` (seeded SQLi demo) untouched on this branch.
- No secrets committed; use existing project tooling (`uv`, `bun`, `scripts/generate-client.sh`, existing UI components).
- Regenerate and commit the OpenAPI client with backend changes.
- All backend tests and the targeted Playwright tests must pass before review.
