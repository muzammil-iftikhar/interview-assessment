import { expect, type Page, test } from "@playwright/test"
import { createUser } from "./utils/privateApi"
import {
  randomEmail,
  randomItemDescription,
  randomItemTitle,
  randomPassword,
} from "./utils/random"
import { logInUser, logOutUser } from "./utils/user"

test("Items page is accessible and shows correct title", async ({ page }) => {
  await page.goto("/items")
  await expect(page.getByRole("heading", { name: "Items" })).toBeVisible()
  await expect(page.getByText("Create and manage your items")).toBeVisible()
})

test("Add Item button is visible", async ({ page }) => {
  await page.goto("/items")
  await expect(page.getByRole("button", { name: "Add Item" })).toBeVisible()
})

test.describe("Items management", () => {
  test.use({ storageState: { cookies: [], origins: [] } })
  let email: string
  const password = randomPassword()

  test.beforeAll(async () => {
    email = randomEmail()
    await createUser({ email, password })
  })

  test.beforeEach(async ({ page }) => {
    await logInUser(page, email, password)
    await page.goto("/items")
  })

  test("Create a new item successfully", async ({ page }) => {
    const title = randomItemTitle()
    const description = randomItemDescription()

    await page.getByRole("button", { name: "Add Item" }).click()
    await page.getByLabel("Title").fill(title)
    await page.getByLabel("Description").fill(description)
    await page.getByRole("button", { name: "Save" }).click()

    await expect(page.getByText("Item created successfully")).toBeVisible()
    await expect(page.getByText(title)).toBeVisible()
  })

  test("Create item with only required fields", async ({ page }) => {
    const title = randomItemTitle()

    await page.getByRole("button", { name: "Add Item" }).click()
    await page.getByLabel("Title").fill(title)
    await page.getByRole("button", { name: "Save" }).click()

    await expect(page.getByText("Item created successfully")).toBeVisible()
    await expect(page.getByText(title)).toBeVisible()
  })

  test("Cancel item creation", async ({ page }) => {
    await page.getByRole("button", { name: "Add Item" }).click()
    await page.getByLabel("Title").fill("Test Item")
    await page.getByRole("button", { name: "Cancel" }).click()

    await expect(page.getByRole("dialog")).not.toBeVisible()
  })

  test("Title is required", async ({ page }) => {
    await page.getByRole("button", { name: "Add Item" }).click()
    await page.getByLabel("Title").fill("")
    await page.getByLabel("Title").blur()

    await expect(page.getByText("Title is required")).toBeVisible()
  })

  test.describe("Tags", () => {
    const randomTag = () => `tag-${Math.random().toString(36).substring(2, 8)}`

    test("Create an item with tags and show them in the Tags column", async ({
      page,
    }) => {
      const title = randomItemTitle()
      const tagA = randomTag()
      const tagB = randomTag()

      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      await page.getByLabel("Tags").fill(`${tagA}, ${tagB}`)
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item created successfully")).toBeVisible()
      const row = page.getByRole("row").filter({ hasText: title })
      await expect(row).toBeVisible()
      await expect(row.getByText(tagA, { exact: true })).toBeVisible()
      await expect(row.getByText(tagB, { exact: true })).toBeVisible()
    })

    test("Edit item tags", async ({ page }) => {
      const title = randomItemTitle()
      const originalTag = randomTag()
      const updatedTag = randomTag()

      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      await page.getByLabel("Tags").fill(originalTag)
      await page.getByRole("button", { name: "Save" }).click()
      await expect(page.getByText("Item created successfully")).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()

      const row = page.getByRole("row").filter({ hasText: title })
      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()

      await expect(page.getByLabel("Tags")).toHaveValue(originalTag)
      await page.getByLabel("Tags").fill(updatedTag)
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item updated successfully")).toBeVisible()
      await expect(page.getByText(updatedTag, { exact: true })).toBeVisible()
      await expect(
        row.getByText(originalTag, { exact: true }),
      ).not.toBeVisible()
    })

    test("Filter items by tag and clear the filter", async ({ page }) => {
      const items = [
        { title: randomItemTitle(), tag: randomTag() },
        { title: randomItemTitle(), tag: randomTag() },
      ]

      for (const { title, tag } of items) {
        await page.getByRole("button", { name: "Add Item" }).click()
        await page.getByLabel("Title").fill(title)
        await page.getByLabel("Tags").fill(tag)
        await page.getByRole("button", { name: "Save" }).click()
        await expect(
          page.getByText("Item created successfully").first(),
        ).toBeVisible()
        await expect(page.getByRole("dialog")).not.toBeVisible()
      }

      const [itemA, itemB] = items
      const filter = page.getByLabel("Filter by tag")
      await filter.fill(itemA.tag)

      await expect(page.getByText(itemA.title)).toBeVisible()
      await expect(page.getByText(itemB.title)).not.toBeVisible()

      await filter.fill("")
      await expect(page.getByText(itemA.title)).toBeVisible()
      await expect(page.getByText(itemB.title)).toBeVisible()
    })
  })

  test.describe("Status", () => {
    const createItem = async (page: Page) => {
      const title = randomItemTitle()
      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      await page.getByRole("button", { name: "Save" }).click()
      await expect(page.getByText("Item created successfully")).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
      const row = page.getByRole("row").filter({ hasText: title })
      await expect(row).toBeVisible()
      return { title, row }
    }

    test("New item row shows Pending status by default", async ({ page }) => {
      const { title, row } = await createItem(page)

      await expect(
        row.getByRole("combobox", { name: `Status for ${title}` }),
      ).toHaveText("Pending")
    })

    test("Inline status dropdown changes to Done and persists after reload", async ({
      page,
    }) => {
      const { title, row } = await createItem(page)
      const statusSelect = row.getByRole("combobox", {
        name: `Status for ${title}`,
      })

      await statusSelect.click()
      await page.getByRole("option", { name: "Done" }).click()

      await expect(statusSelect).toHaveText("Done")

      await page.reload()
      const reloadedRow = page.getByRole("row").filter({ hasText: title })
      await expect(
        reloadedRow.getByRole("combobox", { name: `Status for ${title}` }),
      ).toHaveText("Done")
    })

    test("Inline status dropdown changes to In Progress", async ({ page }) => {
      const { title, row } = await createItem(page)
      const statusSelect = row.getByRole("combobox", {
        name: `Status for ${title}`,
      })

      await statusSelect.click()
      await page.getByRole("option", { name: "In Progress" }).click()

      await expect(statusSelect).toHaveText("In Progress")
    })

    test("Edit Item dialog updates status and closes", async ({ page }) => {
      const { title, row } = await createItem(page)

      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()

      const dialog = page.getByRole("dialog")
      const dialogStatus = dialog.getByRole("combobox", { name: "Status" })
      await expect(dialogStatus).toHaveText("Pending")

      await dialogStatus.click()
      await page.getByRole("option", { name: "Done" }).click()
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item updated successfully")).toBeVisible()
      await expect(dialog).not.toBeVisible()
      await expect(
        row.getByRole("combobox", { name: `Status for ${title}` }),
      ).toHaveText("Done")

      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()
      const dialogStatusAgain = page
        .getByRole("dialog")
        .getByRole("combobox", { name: "Status" })
      await expect(dialogStatusAgain).toHaveText("Done")

      await dialogStatusAgain.click()
      await page.getByRole("option", { name: "In Progress" }).click()
      await page.getByRole("button", { name: "Save" }).click()

      await expect(
        page.getByText("Item updated successfully").last(),
      ).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
      await expect(
        row.getByRole("combobox", { name: `Status for ${title}` }),
      ).toHaveText("In Progress")
    })
  })

  test.describe("Status filter", () => {
    const createItemWithStatus = async (
      page: Page,
      status?: "Pending" | "In Progress" | "Done",
    ) => {
      const title = randomItemTitle()
      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      await page.getByRole("button", { name: "Save" }).click()
      await expect(
        page.getByText("Item created successfully").first(),
      ).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
      const row = page.getByRole("row").filter({ hasText: title })
      await expect(row).toBeVisible()

      if (status && status !== "Pending") {
        const rowStatus = row.getByRole("combobox", {
          name: `Status for ${title}`,
        })
        await rowStatus.click()
        await page.getByRole("option", { name: status }).click()
        await expect(rowStatus).toHaveText(status)
      }

      return { title, row }
    }

    const selectStatus = async (
      page: Page,
      status: "All" | "Pending" | "In Progress" | "Done",
    ) => {
      await page.getByLabel("Filter by status").click()
      await page.getByRole("option", { name: status }).click()
    }

    test("Status dropdown defaults to All and filters Done items", async ({
      page,
    }) => {
      const pending = await createItemWithStatus(page, "Pending")
      const inProgress = await createItemWithStatus(page, "In Progress")
      const done = await createItemWithStatus(page, "Done")

      const statusFilter = page.getByLabel("Filter by status")
      await expect(statusFilter).toHaveText("All")

      await selectStatus(page, "Done")

      await expect(statusFilter).toHaveText("Done")
      await expect(page.getByText(done.title)).toBeVisible()
      await expect(page.getByText(pending.title)).not.toBeVisible()
      await expect(page.getByText(inProgress.title)).not.toBeVisible()
    })

    test("Status dropdown filters Pending and In Progress items", async ({
      page,
    }) => {
      const pending = await createItemWithStatus(page, "Pending")
      const inProgress = await createItemWithStatus(page, "In Progress")
      const done = await createItemWithStatus(page, "Done")

      await selectStatus(page, "Pending")
      await expect(page.getByText(pending.title)).toBeVisible()
      await expect(page.getByText(inProgress.title)).not.toBeVisible()
      await expect(page.getByText(done.title)).not.toBeVisible()

      await selectStatus(page, "In Progress")
      await expect(page.getByText(inProgress.title)).toBeVisible()
      await expect(page.getByText(pending.title)).not.toBeVisible()
      await expect(page.getByText(done.title)).not.toBeVisible()
    })

    test("Status and tag filters are mutually exclusive", async ({ page }) => {
      const tag = `tag-${Math.random().toString(36).substring(2, 8)}`
      const title = randomItemTitle()
      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      await page.getByLabel("Tags").fill(tag)
      await page.getByRole("button", { name: "Save" }).click()
      await expect(
        page.getByText("Item created successfully").first(),
      ).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()

      const tagFilter = page.getByLabel("Filter by tag")
      const statusFilter = page.getByLabel("Filter by status")

      await tagFilter.fill(tag)
      await expect(statusFilter).toHaveText("All")
      await expect(page.getByText(title)).toBeVisible()

      await selectStatus(page, "Done")
      await expect(tagFilter).toHaveValue("")
      await expect(statusFilter).toHaveText("Done")
      await expect(page.getByText(title)).not.toBeVisible()

      await tagFilter.fill(tag)
      await expect(statusFilter).toHaveText("All")
      await expect(page.getByText(title)).toBeVisible()
    })

    test("Selecting All restores the full unfiltered list", async ({
      page,
    }) => {
      const pending = await createItemWithStatus(page, "Pending")
      const done = await createItemWithStatus(page, "Done")

      await selectStatus(page, "Done")
      await expect(page.getByText(done.title)).toBeVisible()
      await expect(page.getByText(pending.title)).not.toBeVisible()

      await selectStatus(page, "All")
      await expect(page.getByLabel("Filter by status")).toHaveText("All")
      await expect(page.getByText(done.title)).toBeVisible()
      await expect(page.getByText(pending.title)).toBeVisible()
    })

    test("Shows empty state when no items match the selected status", async ({
      page,
    }) => {
      const email = randomEmail()
      const password = randomPassword()
      await createUser({ email, password })

      await logOutUser(page)
      await logInUser(page, email, password)
      await page.goto("/items")

      await createItemWithStatus(page, "Pending")
      await selectStatus(page, "Done")

      await expect(page.getByText("No items match this status")).toBeVisible()
      await expect(
        page.getByText("Try a different status or clear the filter"),
      ).toBeVisible()
      await expect(
        page.getByText("You don't have any items yet"),
      ).not.toBeVisible()
    })
  })

  test.describe("Assigned", () => {
    const createItem = async (page: Page, assigned?: string) => {
      const title = randomItemTitle()
      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(title)
      if (assigned !== undefined) {
        await page.getByLabel("Assigned").fill(assigned)
      }
      await page.getByRole("button", { name: "Save" }).click()
      await expect(page.getByText("Item created successfully")).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
      const row = page.getByRole("row").filter({ hasText: title })
      await expect(row).toBeVisible()
      return { title, row }
    }

    const openEditDialog = async (page: Page, title: string) => {
      const row = page.getByRole("row").filter({ hasText: title })
      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()
      return { row, dialog: page.getByRole("dialog") }
    }

    test("Create an item with Assigned shows the value in the Assigned column", async ({
      page,
    }) => {
      const { row } = await createItem(page, "  Alice  ")

      await expect(row.getByText("Alice", { exact: true })).toBeVisible()
    })

    test("Create an item without Assigned shows Unassigned", async ({
      page,
    }) => {
      const { row } = await createItem(page)

      await expect(row.getByText("Unassigned", { exact: true })).toBeVisible()
    })

    test("Edit item Assigned updates the column, reopens with stored value, and persists after reload", async ({
      page,
    }) => {
      const { title, row } = await createItem(page, "Alice")

      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()
      const dialog = page.getByRole("dialog")
      const assignedInput = dialog.getByLabel("Assigned")
      await expect(assignedInput).toHaveValue("Alice")

      await assignedInput.fill("Bob")
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item updated successfully")).toBeVisible()
      await expect(dialog).not.toBeVisible()
      await expect(row.getByText("Bob", { exact: true })).toBeVisible()
      await expect(row.getByText("Alice", { exact: true })).not.toBeVisible()

      await row.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()
      const reopenedDialog = page.getByRole("dialog")
      await expect(reopenedDialog.getByLabel("Assigned")).toHaveValue("Bob")
      await reopenedDialog.getByRole("button", { name: "Cancel" }).click()
      await expect(reopenedDialog).not.toBeVisible()

      await page.reload()
      const reloadedRow = page.getByRole("row").filter({ hasText: title })
      await expect(reloadedRow.getByText("Bob", { exact: true })).toBeVisible()
    })

    test("Clearing Assigned in Edit Item shows Unassigned", async ({
      page,
    }) => {
      const { title } = await createItem(page, "Alice")
      const { row, dialog } = await openEditDialog(page, title)

      await expect(dialog.getByLabel("Assigned")).toHaveValue("Alice")
      await dialog.getByLabel("Assigned").fill("")
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item updated successfully")).toBeVisible()
      await expect(dialog).not.toBeVisible()
      await expect(row.getByText("Unassigned", { exact: true })).toBeVisible()
      await expect(row.getByText("Alice", { exact: true })).not.toBeVisible()
    })
  })

  test.describe("Edit and Delete", () => {
    let itemTitle: string

    test.beforeEach(async ({ page }) => {
      itemTitle = randomItemTitle()

      await page.getByRole("button", { name: "Add Item" }).click()
      await page.getByLabel("Title").fill(itemTitle)
      await page.getByRole("button", { name: "Save" }).click()
      await expect(page.getByText("Item created successfully")).toBeVisible()
      await expect(page.getByRole("dialog")).not.toBeVisible()
    })

    test("Edit an item successfully", async ({ page }) => {
      const itemRow = page.getByRole("row").filter({ hasText: itemTitle })
      await itemRow.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Edit Item" }).click()

      const updatedTitle = randomItemTitle()
      await page.getByLabel("Title").fill(updatedTitle)
      await page.getByRole("button", { name: "Save" }).click()

      await expect(page.getByText("Item updated successfully")).toBeVisible()
      await expect(page.getByText(updatedTitle)).toBeVisible()
    })

    test("Delete an item successfully", async ({ page }) => {
      const itemRow = page.getByRole("row").filter({ hasText: itemTitle })
      await itemRow.getByRole("button").last().click()
      await page.getByRole("menuitem", { name: "Delete Item" }).click()

      await page.getByRole("button", { name: "Delete" }).click()

      await expect(
        page.getByText("The item was deleted successfully"),
      ).toBeVisible()
      await expect(page.getByText(itemTitle)).not.toBeVisible()
    })
  })
})

test.describe("Items empty state", () => {
  test.use({ storageState: { cookies: [], origins: [] } })

  test("Shows empty state message when no items exist", async ({ page }) => {
    const email = randomEmail()
    const password = randomPassword()
    await createUser({ email, password })
    await logInUser(page, email, password)

    await page.goto("/items")

    await expect(page.getByText("You don't have any items yet")).toBeVisible()
    await expect(page.getByText("Add a new item to get started")).toBeVisible()
  })
})
