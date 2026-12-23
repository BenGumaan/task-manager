import { useId, useState, type SubmitEvent } from 'react'

import { PRIORITY_LABELS, type Priority, type Task } from '../api/tasks'
import OptionList from './OptionList'

export type TaskFormValues = Pick<Task, 'title' | 'description' | 'priority' | 'due_date'>

interface TaskFormProps {
  /** The task to edit. Without it, the form starts empty. */
  task?: Task
  submitLabel: string
  isPending: boolean
  error: Error | null
  onSubmit: (values: TaskFormValues) => void
  onCancel?: () => void
}

/** The form to create or edit a task. The parent component sends the request. */
function TaskForm({ task, submitLabel, isPending, error, onSubmit, onCancel }: TaskFormProps) {
  const [title, setTitle] = useState(task?.title ?? '')
  const [description, setDescription] = useState(task?.description ?? '')
  const [priority, setPriority] = useState<Priority>(task?.priority ?? 'medium')
  const [dueDate, setDueDate] = useState(task?.due_date ?? '')
  // Several forms can be on the page at the same time, so each one needs its own ids.
  const id = useId()

  const handleSubmit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault()
    // An empty field means "no value". The API expects null for that, not "".
    onSubmit({ title, description: description || null, priority, due_date: dueDate || null })
  }

  return (
    <form className="form" onSubmit={handleSubmit}>
      <label htmlFor={`${id}-title`}>Title</label>
      <input
        id={`${id}-title`}
        required
        maxLength={200}
        value={title}
        onChange={(event) => setTitle(event.target.value)}
      />

      <label htmlFor={`${id}-description`}>Description</label>
      <textarea
        id={`${id}-description`}
        rows={3}
        maxLength={2000}
        value={description}
        onChange={(event) => setDescription(event.target.value)}
      />

      <div className="row">
        <label>
          Priority
          <select
            value={priority}
            onChange={(event) => setPriority(event.target.value as Priority)}
          >
            <OptionList labels={PRIORITY_LABELS} />
          </select>
        </label>
        <label>
          Due date
          <input type="date" value={dueDate} onChange={(event) => setDueDate(event.target.value)} />
        </label>
      </div>

      {error && (
        <p className="error" role="alert">
          {error.message}
        </p>
      )}

      <div className="row">
        <button type="submit" className="primary" disabled={isPending}>
          {submitLabel}
        </button>
        {onCancel && (
          <button type="button" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  )
}

export default TaskForm
