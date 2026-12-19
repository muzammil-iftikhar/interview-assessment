import { expect, test } from "@playwright/test"
import { createUser } from "./utils/privateApi"
import {
  randomEmail,
  randomItemDescription,
  randomItemTitle,
  randomPassword,
} from "./utils/random"
import { logInUser } from "./utils/user"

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
        await expect(page.getByText("Item created successfully").first()).toBeVisible()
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
