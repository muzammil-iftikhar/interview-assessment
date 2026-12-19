import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useState } from "react"

import { ItemsService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddItem from "@/components/Items/AddItem"
import { columns } from "@/components/Items/columns"
import PendingItems from "@/components/Pending/PendingItems"
import { Input } from "@/components/ui/input"

type ItemsQuery = { skip: number; limit: number; tag?: string }

function getItemsQueryOptions(tag?: string) {
  const query: ItemsQuery = tag
    ? { skip: 0, limit: 100, tag }
    : { skip: 0, limit: 100 }

  return {
    queryFn: async () => (await ItemsService.readItems({ query })).data,
    queryKey: ["items", { tag: tag ?? "" }],
  }
}

export const Route = createFileRoute("/_layout/items")({
  component: Items,
  head: () => ({
    meta: [
      {
        title: "Items - FastAPI Template",
      },
    ],
  }),
})

function ItemsTableContent({ tag }: { tag?: string }) {
  const { data: items } = useSuspenseQuery(getItemsQueryOptions(tag))

  if (items.data.length === 0) {
    if (tag) {
      return (
        <div className="flex flex-col items-center justify-center text-center py-12">
          <div className="rounded-full bg-muted p-4 mb-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">No items match this tag</h3>
          <p className="text-muted-foreground">
            Try a different tag or clear the filter
          </p>
        </div>
      )
    }

    return (
      <div className="flex flex-col items-center justify-center text-center py-12">
        <div className="rounded-full bg-muted p-4 mb-4">
          <Search className="h-8 w-8 text-muted-foreground" />
        </div>
        <h3 className="text-lg font-semibold">You don't have any items yet</h3>
        <p className="text-muted-foreground">Add a new item to get started</p>
      </div>
    )
  }

  return <DataTable columns={columns} data={items.data} />
}

function ItemsTable({ tag }: { tag?: string }) {
  return (
    <Suspense fallback={<PendingItems />}>
      <ItemsTableContent tag={tag} />
    </Suspense>
  )
}

function Items() {
  const [tagFilter, setTagFilter] = useState("")
  const tag = tagFilter.trim()

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Items</h1>
          <p className="text-muted-foreground">Create and manage your items</p>
        </div>
        <AddItem />
      </div>
      <Input
        aria-label="Filter by tag"
        placeholder="Filter by tag"
        value={tagFilter}
        onChange={(event) => setTagFilter(event.target.value)}
        className="max-w-xs"
      />
      <ItemsTable tag={tag || undefined} />
    </div>
  )
}
