import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { beforeEach, expect, test, vi } from 'vitest'

import { getToken } from '../api/token'
import LoginPage from './LoginPage'

const fetchMock = vi.fn<typeof fetch>()

beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})

function renderLoginPage() {
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/login']}>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/" element={<p>Home page</p>} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

async function fillInAndSubmit() {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Email'), 'sara@example.com')
  await user.type(screen.getByLabelText('Password'), 'my-password')
  await user.click(screen.getByRole('button', { name: 'Log in' }))
}

test('shows a form with an email field, a password field and a button', () => {
  renderLoginPage()

  expect(screen.getByLabelText('Email')).toHaveAttribute('type', 'email')
  expect(screen.getByLabelText('Password')).toHaveAttribute('type', 'password')
  expect(screen.getByRole('button', { name: 'Log in' })).toBeEnabled()
})

test('saves the token and goes to the home page after a successful login', async () => {
  fetchMock.mockResolvedValue(Response.json({ access_token: 'my-token', token_type: 'bearer' }))
  renderLoginPage()

  await fillInAndSubmit()

  expect(await screen.findByText('Home page')).toBeInTheDocument()
  expect(getToken()).toBe('my-token')
})

test('shows the error message when the password is wrong', async () => {
  fetchMock.mockResolvedValue(
    Response.json({ detail: 'Incorrect email or password' }, { status: 401 }),
  )
  renderLoginPage()

  await fillInAndSubmit()

  expect(await screen.findByRole('alert')).toHaveTextContent('Incorrect email or password')
  expect(getToken()).toBeNull()
})

test('lets the user try again after an error', async () => {
  fetchMock.mockRejectedValueOnce(new TypeError('Failed to fetch'))
  fetchMock.mockResolvedValueOnce(Response.json({ access_token: 'my-token', token_type: 'bearer' }))
  renderLoginPage()

  await fillInAndSubmit()
  expect(await screen.findByRole('alert')).toHaveTextContent('Could not reach the server')
  await userEvent.click(screen.getByRole('button', { name: 'Log in' }))

  expect(await screen.findByText('Home page')).toBeInTheDocument()
})

test('disables the button while the login request is running', async () => {
  fetchMock.mockReturnValue(new Promise(() => {})) // a request that never finishes
  renderLoginPage()

  await fillInAndSubmit()

  expect(screen.getByRole('button')).toBeDisabled()
})
