import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'

import { getToken, saveToken } from './api/token'
import { fakeTaskApi, makeTask, renderApp } from './test/renderApp'

test('shows a message for an unknown page', () => {
  renderApp('/does-not-exist')

  expect(screen.getByText('Page not found.')).toBeInTheDocument()
})

test('sends a user without a token to the login page and loads no tasks', () => {
  const { requests } = fakeTaskApi([])
  renderApp('/')

  expect(screen.getByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  expect(requests).toEqual([])
})

test('log out removes the token and goes to the login page', async () => {
  saveToken('my-token')
  fakeTaskApi([makeTask({ title: 'Private task' })])
  renderApp('/')
  await screen.findByText('Private task')

  await userEvent.click(screen.getByRole('button', { name: 'Log out' }))

  expect(screen.getByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  expect(screen.queryByText('Private task')).not.toBeInTheDocument()
  expect(screen.queryByText(/Your login has expired/)).not.toBeInTheDocument()
  expect(getToken()).toBeNull()
})

test('an expired token sends the user to the login page and explains why', async () => {
  saveToken('expired-token')
  const { fetchMock } = fakeTaskApi([])
  fetchMock.mockResolvedValue(
    Response.json({ detail: 'Could not validate credentials' }, { status: 401 }),
  )
  renderApp('/')

  expect(await screen.findByRole('heading', { name: 'Log in' })).toBeInTheDocument()
  expect(screen.getByRole('status')).toHaveTextContent('Your login has expired')
  await waitFor(() => expect(getToken()).toBeNull())
})
