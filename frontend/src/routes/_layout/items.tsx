import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Search } from "lucide-react"
import { Suspense, useState } from "react"

import { type ItemStatus, ItemsService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import AddItem from "@/components/Items/AddItem"
import { columns } from "@/components/Items/columns"
import PendingItems from "@/components/Pending/PendingItems"
import { Input } from "@/components/ui/input"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"

type ItemsQuery = {
  skip: number
  limit: number
  tag?: string
  status?: ItemStatus
}

type StatusFilter = "all" | ItemStatus

function getItemsQueryOptions(tag?: string, status?: ItemStatus) {
  const query: ItemsQuery = { skip: 0, limit: 100 }
  if (tag) query.tag = tag
  if (status) query.status = status

  return {
    queryFn: async () => (await ItemsService.readItems({ query })).data,
    queryKey: ["items", { tag: tag ?? "", status: status ?? "" }],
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

function ItemsTableContent({
  tag,
  status,
}: {
  tag?: string
  status?: ItemStatus
}) {
  const { data: items } = useSuspenseQuery(getItemsQueryOptions(tag, status))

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

    if (status) {
      return (
        <div className="flex flex-col items-center justify-center text-center py-12">
          <div className="rounded-full bg-muted p-4 mb-4">
            <Search className="h-8 w-8 text-muted-foreground" />
          </div>
          <h3 className="text-lg font-semibold">No items match this status</h3>
          <p className="text-muted-foreground">
            Try a different status or clear the filter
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

function ItemsTable({ tag, status }: { tag?: string; status?: ItemStatus }) {
  return (
    <Suspense fallback={<PendingItems />}>
      <ItemsTableContent tag={tag} status={status} />
    </Suspense>
  )
}

function Items() {
  const [tagFilter, setTagFilter] = useState("")
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all")
  const tag = tagFilter.trim()
  const status = statusFilter === "all" ? undefined : statusFilter

  const handleTagChange = (value: string) => {
    setTagFilter(value)
    if (value.trim()) {
      setStatusFilter("all")
    }
  }

  const handleStatusChange = (value: string) => {
    if (
      value !== "all" &&
      value !== "pending" &&
      value !== "in_progress" &&
      value !== "done"
    ) {
      return
    }
    setStatusFilter(value)
    if (value !== "all") {
      setTagFilter("")
    }
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Items</h1>
          <p className="text-muted-foreground">Create and manage your items</p>
        </div>
        <AddItem />
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <Input
          aria-label="Filter by tag"
          placeholder="Filter by tag"
          value={tagFilter}
          onChange={(event) => handleTagChange(event.target.value)}
          className="max-w-xs"
        />
        <Select value={statusFilter} onValueChange={handleStatusChange}>
          <SelectTrigger aria-label="Filter by status" className="w-[160px]">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All</SelectItem>
            <SelectItem value="pending">Pending</SelectItem>
            <SelectItem value="in_progress">In Progress</SelectItem>
            <SelectItem value="done">Done</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <ItemsTable tag={tag || undefined} status={status} />
    </div>
  )
}
