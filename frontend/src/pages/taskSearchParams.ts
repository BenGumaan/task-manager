import {
  PRIORITY_LABELS,
  STATUS_LABELS,
  type Priority,
  type Status,
  type TaskFilters,
} from '../api/tasks'

export const PAGE_SIZE = 10

export const SORT_LABELS = {
  newest: 'Newest first',
  oldest: 'Oldest first',
  due_date: 'Due date',
  priority: 'Priority',
  title: 'Title',
}
type SortOption = keyof typeof SORT_LABELS

const SORT_VALUES: Record<SortOption, Pick<TaskFilters, 'sort' | 'order'>> = {
  newest: { sort: 'created_at', order: 'desc' },
  oldest: { sort: 'created_at', order: 'asc' },
  due_date: { sort: 'due_date', order: 'asc' },
  priority: { sort: 'priority', order: 'desc' },
  title: { sort: 'title', order: 'asc' },
}

export interface TaskView {
  status: Status | undefined
  priority: Priority | undefined
  search: string
  sort: SortOption
  page: number
}

/**
 * Read the filters from the URL, for example ?status=todo&page=2.
 * People can type anything in the URL, so unknown values are ignored.
 */
export function readTaskView(params: URLSearchParams): TaskView {
  const page = Number(params.get('page'))
  return {
    status: readKey(params.get('status'), STATUS_LABELS),
    priority: readKey(params.get('priority'), PRIORITY_LABELS),
    search: (params.get('search') ?? '').trim().slice(0, 200),
    sort: readKey(params.get('sort'), SORT_LABELS) ?? 'newest',
    page: Number.isSafeInteger(page) && page >= 1 && page <= 1_000_000 ? page : 1,
  }
}

export function toTaskFilters({ sort, page, ...filters }: TaskView): TaskFilters {
  return {
    ...filters,
    ...SORT_VALUES[sort],
    limit: PAGE_SIZE,
    offset: (page - 1) * PAGE_SIZE,
  }
}

/** Return `value` if it is a key of `labels`, otherwise undefined. */
function readKey<Key extends string>(
  value: string | null,
  labels: Record<Key, string>,
): Key | undefined {
  return value !== null && Object.hasOwn(labels, value) ? (value as Key) : undefined
}
