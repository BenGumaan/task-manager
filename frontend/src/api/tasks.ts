import { request } from './client'
import type { components } from './schema'

export type Task = components['schemas']['TaskRead']
export type TaskPage = components['schemas']['TaskPage']
export type TaskCreate = components['schemas']['TaskCreate']
export type TaskUpdate = components['schemas']['TaskUpdate']
export type Status = Task['status']
export type Priority = Task['priority']

export const STATUS_LABELS: Record<Status, string> = {
  todo: 'To do',
  in_progress: 'In progress',
  done: 'Done',
}

export const PRIORITY_LABELS: Record<Priority, string> = {
  low: 'Low',
  medium: 'Medium',
  high: 'High',
}

export interface TaskFilters {
  status?: Status | undefined
  priority?: Priority | undefined
  search?: string | undefined
  sort: 'created_at' | 'due_date' | 'priority' | 'title'
  order: 'asc' | 'desc'
  limit: number
  offset: number
}

export function listTasks(filters: TaskFilters): Promise<TaskPage> {
  const params = new URLSearchParams()
  for (const [name, value] of Object.entries(filters)) {
    // Do not send empty filters: the API rejects ?search= with a 422.
    if (value !== undefined && value !== '') params.set(name, String(value))
  }
  return request(`/tasks?${params}`)
}

export function createTask(task: TaskCreate): Promise<Task> {
  return request('/tasks', { method: 'POST', body: task })
}

export function updateTask(id: string, changes: TaskUpdate): Promise<Task> {
  return request(`/tasks/${id}`, { method: 'PATCH', body: changes })
}

export function deleteTask(id: string): Promise<void> {
  return request(`/tasks/${id}`, { method: 'DELETE' })
}
