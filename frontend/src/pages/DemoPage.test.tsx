import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'

import { clearToken, getToken, saveToken } from '../api/token'
import { renderApp } from '../test/renderApp'

const fetchMock = vi.fn<typeof fetch>()
let serverIsAwake: boolean
let demoResponse: () => Response

beforeEach(() => {
  vi.stubEnv('VITE_DEMO_MODE', 'true')
  serverIsAwake = true
  demoResponse = () => Response.json({ access_token: 'demo-token', token_type: 'bearer' })

  fetchMock.mockReset()
  fetchMock.mockImplementation((input) => {
    const path = input as string
    if (!serverIsAwake) return Promise.resolve(new Response('Please wait', { status: 502 }))
    if (path.endsWith('/health')) return Promise.resolve(Response.json({ status: 'ok' }))
    if (path.endsWith('/auth/demo')) return Promise.resolve(demoResponse())
    return Promise.resolve(Response.json({ items: [], total: 0, limit: 20, offset: 0 }))
  })
  vi.stubGlobal('fetch', fetchMock)
})

afterEach(() => {
  vi.useRealTimers()
  clearToken()
})

function demoRequests() {
  return fetchMock.mock.calls.filter(([input]) => (input as string).endsWith('/auth/demo'))
}

test('starts a demo with one click and shows that it is temporary', async () => {
  renderApp('/')

  await userEvent.click(screen.getByRole('button', { name: 'Try the demo' }))

  expect(await screen.findByText(/This is a demo for 24 hours/)).toBeInTheDocument()
  expect(getToken()).toBe('demo-token')
})

test('has no login form and no registration', () => {
  renderApp('/register')

  expect(screen.getByRole('button', { name: 'Try the demo' })).toBeInTheDocument()
  expect(screen.queryByLabelText('Email')).not.toBeInTheDocument()
})

test('explains the waiting time and starts the demo when the server is awake', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  serverIsAwake = false
  renderApp('/')

  await user.click(screen.getByRole('button', { name: 'Try the demo' }))
  expect(await screen.findByRole('status')).toHaveTextContent('The server is starting')
  expect(screen.getByRole('button', { name: 'Starting…' })).toBeDisabled()

  await vi.advanceTimersByTimeAsync(30_000)
  expect(demoRequests()).toHaveLength(0)

  serverIsAwake = true
  await vi.advanceTimersByTimeAsync(3_000)

  expect(await screen.findByText(/This is a demo for 24 hours/)).toBeInTheDocument()
  expect(demoRequests()).toHaveLength(1)
})

test('shows an error when the demo cannot start, and lets the visitor try again', async () => {
  demoResponse = () => Response.json({ detail: 'Oops' }, { status: 500 })
  renderApp('/')

  await userEvent.click(screen.getByRole('button', { name: 'Try the demo' }))
  expect(await screen.findByRole('alert')).toHaveTextContent('The demo could not start')

  demoResponse = () => Response.json({ access_token: 'demo-token', token_type: 'bearer' })
  await userEvent.click(screen.getByRole('button', { name: 'Try the demo' }))
  await waitFor(() => expect(getToken()).toBe('demo-token'))
})

test('explains why the visitor is back on this page when the demo has ended', () => {
  saveToken('old-token')
  clearToken({ expired: true })
  renderApp('/')

  expect(screen.getByRole('status')).toHaveTextContent('Your demo has ended')
})
