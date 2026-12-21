import { useMutation, useQueryClient } from "@tanstack/react-query"
import type { ColumnDef } from "@tanstack/react-table"
import { Check, Copy } from "lucide-react"

import { type ItemPublic, type ItemStatus, ItemsService } from "@/client"
import type { DataTableFeatures } from "@/components/Common/DataTable"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { useCopyToClipboard } from "@/hooks/useCopyToClipboard"
import useCustomToast from "@/hooks/useCustomToast"
import { cn } from "@/lib/utils"
import { handleError } from "@/utils"
import { ItemActionsMenu } from "./ItemActionsMenu"

type ItemPublicWithTags = ItemPublic & { tags?: Array<string> }

const statusLabels: Record<ItemStatus, string> = {
  pending: "Pending",
  done: "Done",
  in_progress: "In Progress",
}

function StatusCell({ item }: { item: ItemPublic }) {
  const queryClient = useQueryClient()
  const { showErrorToast } = useCustomToast()
  const status: ItemStatus = item.status ?? "pending"

  const mutation = useMutation({
    mutationFn: (value: ItemStatus) =>
      ItemsService.updateItem({
        path: { id: item.id },
        body: { status: value },
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["items"] })
    },
    onError: handleError.bind(showErrorToast),
  })

  return (
    <Select
      value={status}
      onValueChange={(value) => mutation.mutate(value as ItemStatus)}
      disabled={mutation.isPending}
    >
      <SelectTrigger
        size="sm"
        className="w-32"
        aria-label={`Status for ${item.title}`}
      >
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {(Object.keys(statusLabels) as Array<ItemStatus>).map((value) => (
          <SelectItem key={value} value={value}>
            {statusLabels[value]}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

function CopyId({ id }: { id: string }) {
  const [copiedText, copy] = useCopyToClipboard()
  const isCopied = copiedText === id

  return (
    <div className="flex items-center gap-1.5 group">
      <span className="font-mono text-xs text-muted-foreground">{id}</span>
      <Button
        variant="ghost"
        size="icon"
        className="size-6 opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={() => copy(id)}
      >
        {isCopied ? (
          <Check className="size-3 text-green-500" />
        ) : (
          <Copy className="size-3" />
        )}
        <span className="sr-only">Copy ID</span>
      </Button>
    </div>
  )
}

export const columns: ColumnDef<DataTableFeatures, ItemPublic>[] = [
  {
    accessorKey: "id",
    header: "ID",
    cell: ({ row }) => <CopyId id={row.original.id} />,
  },
  {
    accessorKey: "title",
    header: "Title",
    cell: ({ row }) => (
      <span className="font-medium">{row.original.title}</span>
    ),
  },
  {
    accessorKey: "description",
    header: "Description",
    cell: ({ row }) => {
      const description = row.original.description
      return (
        <span
          className={cn(
            "max-w-xs truncate block text-muted-foreground",
            !description && "italic",
          )}
        >
          {description || "No description"}
        </span>
      )
    },
  },
  {
    id: "tags",
    header: "Tags",
    cell: ({ row }) => {
      const tags = (row.original as ItemPublicWithTags).tags ?? []
      if (tags.length === 0) {
        return <span className="text-muted-foreground italic">No tags</span>
      }
      return (
        <div className="flex flex-wrap gap-1">
          {tags.map((tag) => (
            <Badge key={tag} variant="secondary">
              {tag}
            </Badge>
          ))}
        </div>
      )
    },
  },
  {
    id: "assigned",
    accessorKey: "assigned",
    header: "Assigned",
    cell: ({ row }) => {
      const assigned = row.original.assigned ?? ""
      if (!assigned) {
        return <span className="text-muted-foreground italic">Unassigned</span>
      }
      return <span>{assigned}</span>
    },
  },
  {
    id: "status",
    header: "Status",
    cell: ({ row }) => <StatusCell item={row.original} />,
  },
  {
    id: "actions",
    header: () => <span className="sr-only">Actions</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <ItemActionsMenu item={row.original} />
      </div>
    ),
  },
]
