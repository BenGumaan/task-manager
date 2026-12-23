import { fireEvent, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'

import { getToken } from '../api/token'
import { fakeTaskApi, renderApp } from '../test/renderApp'

async function fillInAndSubmit() {
  await userEvent.type(screen.getByLabelText('Email'), 'sara@example.com')
  await userEvent.type(screen.getByLabelText('Password'), 'my-password')
  await userEvent.click(screen.getByRole('button', { name: 'Create account' }))
}

test('creates the account, logs in and shows the task page', async () => {
  const { fetchMock } = fakeTaskApi([])
  fetchMock
    .mockResolvedValueOnce(Response.json({ id: '1' }, { status: 201 }))
    .mockResolvedValueOnce(Response.json({ access_token: 'my-token', token_type: 'bearer' }))
  renderApp('/register')

  await fillInAndSubmit()

  expect(await screen.findByRole('heading', { name: 'My tasks' })).toBeInTheDocument()
  expect(getToken()).toBe('my-token')
})

test('a fast double-click registers only once', async () => {
  const { fetchMock } = fakeTaskApi([])
  fetchMock.mockReturnValue(new Promise(() => {})) // a request that never finishes
  renderApp('/register')
  await userEvent.type(screen.getByLabelText('Email'), 'sara@example.com')
  await userEvent.type(screen.getByLabelText('Password'), 'my-password')

  const button = screen.getByRole('button', { name: 'Create account' })
  fireEvent.click(button)
  fireEvent.click(button)

  await waitFor(() => expect(fetchMock).toHaveBeenCalled())
  expect(fetchMock).toHaveBeenCalledTimes(1)
})

test('shows an error when the email is already used', async () => {
  const { fetchMock } = fakeTaskApi([])
  fetchMock.mockResolvedValueOnce(
    Response.json({ detail: 'Email is already registered' }, { status: 409 }),
  )
  renderApp('/register')

  await fillInAndSubmit()

  expect(await screen.findByRole('alert')).toHaveTextContent('Email is already registered')
  expect(getToken()).toBeNull()
})
