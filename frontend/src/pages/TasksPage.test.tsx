import { fireEvent, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, test, vi } from 'vitest'

import { saveToken } from '../api/token'
import { fakeTaskApi, makeTask, renderApp } from '../test/renderApp'

beforeEach(() => saveToken('my-token'))

describe('the list', () => {
  test('shows a loading message and then the tasks', async () => {
    fakeTaskApi([makeTask({ title: 'Pay rent', priority: 'high', due_date: '2026-12-31' })])
    renderApp('/')

    expect(screen.getByText('Loading tasks...')).toBeInTheDocument()
    const task = await screen.findByRole('listitem')
    expect(within(task).getByRole('heading', { name: 'Pay rent' })).toBeInTheDocument()
    expect(within(task).getByText('High')).toBeInTheDocument()
    expect(within(task).getByText('Due: 31 Dec 2026')).toBeInTheDocument()
  })

  test('explains why the list is empty', async () => {
    fakeTaskApi([])
    renderApp('/')
    expect(await screen.findByText(/You have no tasks yet/)).toBeInTheDocument()

    await userEvent.selectOptions(screen.getByLabelText('Status'), 'Done')
    expect(await screen.findByText('No tasks match your filters.')).toBeInTheDocument()
  })

  test('shows an error, and loads the tasks after "Try again"', async () => {
    const { fetchMock } = fakeTaskApi([makeTask({ title: 'Pay rent' })])
    fetchMock.mockResolvedValueOnce(Response.json({ detail: 'Not allowed' }, { status: 403 }))
    renderApp('/')

    expect(await screen.findByRole('alert')).toHaveTextContent('Not allowed')
    await userEvent.click(screen.getByRole('button', { name: 'Try again' }))

    expect(await screen.findByRole('heading', { name: 'Pay rent' })).toBeInTheDocument()
  })
})

describe('changing tasks', () => {
  test('creates a task and empties the form', async () => {
    const { requests } = fakeTaskApi([])
    renderApp('/')

    await userEvent.type(screen.getByLabelText('Title'), 'Call the bank')
    await userEvent.click(screen.getByRole('button', { name: 'Add task' }))

    expect(await screen.findByRole('heading', { name: 'Call the bank' })).toBeInTheDocument()
    expect(screen.getByLabelText('Title')).toHaveValue('')
    expect(requests.find((request) => request.method === 'POST')?.body).toEqual({
      title: 'Call the bank',
      description: null,
      priority: 'medium',
      due_date: null,
    })
  })

  test('a fast double-click creates only one task', async () => {
    const { requests } = fakeTaskApi([])
    renderApp('/')
    await userEvent.type(screen.getByLabelText('Title'), 'Call the bank')

    // fireEvent has no pause between the clicks, so the button is not disabled yet.
    const button = screen.getByRole('button', { name: 'Add task' })
    fireEvent.click(button)
    fireEvent.click(button)

    await screen.findByRole('heading', { name: 'Call the bank' })
    expect(requests.filter((request) => request.method === 'POST')).toHaveLength(1)
  })

  test('keeps the text in the form when creating fails', async () => {
    const { fetchMock } = fakeTaskApi([])
    renderApp('/')
    await screen.findByText(/You have no tasks yet/)
    fetchMock.mockResolvedValueOnce(
      Response.json({ detail: [{ loc: ['body', 'title'], msg: 'Too short' }] }, { status: 422 }),
    )

    await userEvent.type(screen.getByLabelText('Title'), 'x')
    await userEvent.click(screen.getByRole('button', { name: 'Add task' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('title: Too short')
    expect(screen.getByLabelText('Title')).toHaveValue('x')
  })

  test('changes only the status', async () => {
    const { requests } = fakeTaskApi([makeTask({ title: 'Pay rent' })])
    renderApp('/')

    await userEvent.selectOptions(await screen.findByLabelText('Status of Pay rent'), 'Done')

    await waitFor(() => expect(screen.getByLabelText('Status of Pay rent')).toHaveValue('done'))
    expect(requests.find((request) => request.method === 'PATCH')?.body).toEqual({ status: 'done' })
  })

  test('edits a task', async () => {
    fakeTaskApi([makeTask({ title: 'Old title', due_date: '2026-12-31' })])
    renderApp('/')

    await userEvent.click(await screen.findByRole('button', { name: 'Edit Old title' }))
    const item = within(screen.getByRole('listitem'))
    expect(item.getByLabelText('Due date')).toHaveValue('2026-12-31')
    await userEvent.clear(item.getByLabelText('Title'))
    await userEvent.type(item.getByLabelText('Title'), 'New title')
    await userEvent.click(item.getByRole('button', { name: 'Save' }))

    expect(await screen.findByRole('heading', { name: 'New title' })).toBeInTheDocument()
  })

  test('deletes a task only after the user confirms', async () => {
    const { requests } = fakeTaskApi([makeTask({ title: 'Pay rent' })])
    const confirm = vi.spyOn(window, 'confirm').mockReturnValueOnce(false).mockReturnValueOnce(true)
    renderApp('/')
    const deleteButton = await screen.findByRole('button', { name: 'Delete Pay rent' })

    await userEvent.click(deleteButton)
    expect(requests.some((request) => request.method === 'DELETE')).toBe(false)

    await userEvent.click(deleteButton)
    expect(await screen.findByText(/You have no tasks yet/)).toBeInTheDocument()
    expect(confirm).toHaveBeenCalledTimes(2)
  })
})

describe('filters and pages', () => {
  test('sends the filters from the URL and ignores unknown values', async () => {
    const { requests } = fakeTaskApi([makeTask()])
    renderApp('/?status=done&priority=wrong&sort=priority&search=milk&page=-5')
    await screen.findByRole('listitem')

    expect(Object.fromEntries(requests[0]?.url.searchParams ?? [])).toEqual({
      status: 'done',
      search: 'milk',
      sort: 'priority',
      order: 'desc',
      limit: '10',
      offset: '0',
    })
  })

  test('goes to the next page, and back to page 1 after a new search', async () => {
    const tasks = Array.from({ length: 11 }, (_, index) => makeTask({ title: `Task ${index + 1}` }))
    const { requests } = fakeTaskApi(tasks)
    renderApp('/')

    await screen.findByText('Page 1 of 2')
    await userEvent.click(screen.getByRole('button', { name: 'Next' }))
    expect(await screen.findByRole('heading', { name: 'Task 11' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Next' })).toBeDisabled()

    await userEvent.type(screen.getByLabelText('Search in titles'), 'Task{Enter}')
    await screen.findByText('Page 1 of 2')
    expect(requests.at(-1)?.url.searchParams.get('search')).toBe('Task')
    expect(requests.at(-1)?.url.searchParams.get('offset')).toBe('0')
  })
})
