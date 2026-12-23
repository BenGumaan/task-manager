import { QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { vi } from 'vitest'

import type { Task } from '../api/tasks'
import App from '../App'
import { createQueryClient } from '../queryClient'

/** Render the whole app at this URL. */
export function renderApp(url: string) {
  render(
    <QueryClientProvider client={createQueryClient()}>
      <MemoryRouter initialEntries={[url]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

export function makeTask(fields: Partial<Task> = {}): Task {
  return {
    id: crypto.randomUUID(),
    title: 'Buy milk',
    description: null,
    priority: 'medium',
    status: 'todo',
    due_date: null,
    created_at: '2026-12-01T10:00:00Z',
    updated_at: '2026-12-01T10:00:00Z',
    ...fields,
  }
}

/**
 * Replace fetch with a small fake API that remembers its tasks.
 * It does not filter or sort: the backend tests check that. `requests` shows what the app sent.
 */
export function fakeTaskApi(tasks: Task[]) {
  const requests: { method: string; url: URL; body: unknown }[] = []

  const fetchMock = vi.fn<typeof fetch>((input, init) => {
    const url = new URL(input as string, 'http://localhost')
    const method = init?.method ?? 'GET'
    const body: unknown = typeof init?.body === 'string' ? JSON.parse(init.body) : undefined
    requests.push({ method, url, body })

    const id = url.pathname.split('/tasks/')[1]
    const index = tasks.findIndex((task) => task.id === id)
    const found = tasks[index]

    if (method === 'POST') {
      const task = makeTask(body as Partial<Task>)
      tasks.unshift(task)
      return Promise.resolve(Response.json(task, { status: 201 }))
    }
    if (method === 'PATCH' && found) {
      tasks[index] = { ...found, ...(body as Partial<Task>) }
      return Promise.resolve(Response.json(tasks[index]))
    }
    if (method === 'DELETE' && found) {
      tasks.splice(index, 1)
      return Promise.resolve(new Response(null, { status: 204 }))
    }
    const limit = Number(url.searchParams.get('limit'))
    const offset = Number(url.searchParams.get('offset'))
    const items = tasks.slice(offset, offset + limit)
    return Promise.resolve(Response.json({ items, total: tasks.length, limit, offset }))
  })
  vi.stubGlobal('fetch', fetchMock)

  return { requests, fetchMock }
}
