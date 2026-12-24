import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'

import {
  deleteTask,
  PRIORITY_LABELS,
  STATUS_LABELS,
  updateTask,
  type Status,
  type Task,
  type TaskUpdate,
} from '../api/tasks'
import OptionList from './OptionList'
import TaskForm from './TaskForm'

/** One task in the list. The user can change the status, edit the task, or delete it. */
function TaskItem({ task }: { task: Task }) {
  const [isEditing, setIsEditing] = useState(false)
  const queryClient = useQueryClient()
  const reloadTasks = () => queryClient.invalidateQueries({ queryKey: ['tasks'] })

  const update = useMutation({
    mutationFn: (changes: TaskUpdate) => updateTask(task.id, changes),
    onSuccess: reloadTasks,
  })
  const remove = useMutation({
    mutationFn: () => deleteTask(task.id),
    onSuccess: reloadTasks,
  })

  const isPending = update.isPending || remove.isPending
  const error = update.error ?? remove.error

  const handleDelete = () => {
    if (window.confirm(`Delete "${task.title}"?`)) remove.mutate()
  }

  if (isEditing) {
    return (
      <li className="card">
        <TaskForm
          task={task}
          submitLabel="Save"
          isPending={isPending}
          error={update.error}
          onSubmit={(values) => update.mutate(values, { onSuccess: () => setIsEditing(false) })}
          onCancel={() => {
            update.reset() // Forget an old error message.
            setIsEditing(false)
          }}
        />
      </li>
    )
  }

  return (
    <li className={`card task task-${task.priority}`}>
      <div className="row task-title">
        <h3 className={task.status === 'done' ? 'done' : undefined}>{task.title}</h3>
        <span className={`badge badge-${task.priority}`}>{PRIORITY_LABELS[task.priority]}</span>
      </div>
      {task.description && <p className="description">{task.description}</p>}
      {task.due_date && <p className="hint">Due: {formatDate(task.due_date)}</p>}

      <div className="row task-actions">
        <select
          aria-label={`Status of ${task.title}`}
          value={task.status}
          disabled={isPending}
          onChange={(event) => update.mutate({ status: event.target.value as Status })}
        >
          <OptionList labels={STATUS_LABELS} />
        </select>
        <button
          type="button"
          aria-label={`Edit ${task.title}`}
          disabled={isPending}
          onClick={() => {
            update.reset()
            setIsEditing(true)
          }}
        >
          Edit
        </button>
        <button
          type="button"
          className="danger"
          aria-label={`Delete ${task.title}`}
          disabled={isPending}
          onClick={handleDelete}
        >
          Delete
        </button>
      </div>

      {error && (
        <p className="error" role="alert">
          {error.message}
        </p>
      )}
    </li>
  )
}

/** '2026-12-31' -> '31 Dec 2026' */
function formatDate(date: string): string {
  // Without a time, JavaScript reads the date as UTC. Some time zones then show the day before.
  return new Date(`${date}T00:00`).toLocaleDateString('en-GB', { dateStyle: 'medium' })
}

export default TaskItem
