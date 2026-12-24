import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router'

import { listTasks, type TaskPage } from '../api/tasks'
import CreateTask from '../components/CreateTask'
import TaskFilterBar from '../components/TaskFilterBar'
import TaskItem from '../components/TaskItem'
import { PAGE_SIZE, readTaskView, toTaskFilters, type TaskView } from './taskSearchParams'

function TasksPage() {
  // The filters live in the URL, so a refresh, the Back button and a bookmark all keep them.
  const [searchParams, setSearchParams] = useSearchParams()
  const view = readTaskView(searchParams)
  const filters = toTaskFilters(view)

  const query = useQuery({
    // A different key is a different list: TanStack Query stores each one separately.
    queryKey: ['tasks', filters],
    queryFn: () => listTasks(filters),
    // Keep showing the old list while the next one loads, so the page does not jump.
    placeholderData: keepPreviousData,
  })

  /** Change one part of the URL. An empty value removes it. */
  const setParam = (name: string, value: string) => {
    setSearchParams((previous) => {
      const next = new URLSearchParams(previous)
      if (name !== 'page') next.delete('page') // A new filter starts at page 1 again.
      if (value) next.set(name, value)
      else next.delete(name)
      return next
    })
  }

  return (
    <div className="tasks-page">
      <CreateTask />

      <section>
        <h2>My tasks</h2>
        <TaskFilterBar
          // Reset the search field when the search in the URL changes, for example with Back.
          key={view.search}
          view={view}
          onChange={setParam}
        />

        {query.isPending && <p role="status">Loading tasks...</p>}
        {query.isError && (
          <div className="error" role="alert">
            <p>{query.error.message}</p>
            <button type="button" onClick={() => void query.refetch()}>
              Try again
            </button>
          </div>
        )}
        {query.isSuccess && (
          <TaskList
            data={query.data}
            view={view}
            isUpdating={query.isPlaceholderData}
            onPageChange={(page) => setParam('page', String(page))}
          />
        )}
      </section>
    </div>
  )
}

interface TaskListProps {
  data: TaskPage
  view: TaskView
  isUpdating: boolean
  onPageChange: (page: number) => void
}

function TaskList({ data, view, isUpdating, onPageChange }: TaskListProps) {
  const lastPage = Math.max(1, Math.ceil(data.total / PAGE_SIZE))
  const hasFilters = Boolean(view.status ?? view.priority ?? view.search)

  if (data.total === 0) {
    return (
      <p className="empty">
        {hasFilters ? 'No tasks match your filters.' : 'You have no tasks yet. Add your first one!'}
      </p>
    )
  }

  return (
    <div aria-busy={isUpdating} className={isUpdating ? 'updating' : undefined}>
      <ul className="tasks">
        {data.items.map((task) => (
          <TaskItem key={task.id} task={task} />
        ))}
      </ul>

      {(lastPage > 1 || view.page > 1) && (
        <nav className="row pages" aria-label="Pages">
          <button
            type="button"
            disabled={view.page <= 1 || isUpdating}
            // Math.min: after deleting the last task of the last page, go to a page that exists.
            onClick={() => onPageChange(Math.min(view.page - 1, lastPage))}
          >
            Previous
          </button>
          <span>
            Page {view.page} of {lastPage}
          </span>
          <button
            type="button"
            disabled={view.page >= lastPage || isUpdating}
            onClick={() => onPageChange(view.page + 1)}
          >
            Next
          </button>
        </nav>
      )}
    </div>
  )
}

export default TasksPage
