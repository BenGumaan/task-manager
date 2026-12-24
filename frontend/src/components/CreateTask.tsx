import { useMutation, useQueryClient } from '@tanstack/react-query'

import { createTask } from '../api/tasks'
import TaskForm, { type TaskFormValues } from './TaskForm'

const MUTATION_KEY = ['create-task']

function CreateTask() {
  const queryClient = useQueryClient()
  const mutation = useMutation({
    mutationKey: MUTATION_KEY,
    mutationFn: createTask,
    // The loaded task lists are now outdated, so load them again.
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['tasks'] }),
  })

  const handleSubmit = (values: TaskFormValues) => {
    // A fast second click can arrive before React has disabled the button. isMutating knows
    // immediately that a request is running, so a double-click does not create two tasks.
    if (queryClient.isMutating({ mutationKey: MUTATION_KEY })) return
    mutation.mutate(values)
  }

  return (
    <section className="card">
      <h2>New task</h2>
      <TaskForm
        // A new key makes React build a new, empty form after each created task.
        key={mutation.data?.id}
        submitLabel="Add task"
        isPending={mutation.isPending}
        error={mutation.error}
        onSubmit={handleSubmit}
      />
      <p role="status" className="hint">
        {mutation.isSuccess && `Added: ${mutation.data.title}`}
      </p>
    </section>
  )
}

export default CreateTask
