import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { expect, test } from 'vitest'

import App from './App'

test('shows the app title', () => {
  render(<App />, { wrapper: MemoryRouter })

  expect(screen.getByRole('heading', { name: 'Task Manager' })).toBeInTheDocument()
})

test('shows a message for an unknown page', () => {
  render(
    <MemoryRouter initialEntries={['/does-not-exist']}>
      <App />
    </MemoryRouter>,
  )

  expect(screen.getByText('Page not found.')).toBeInTheDocument()
})
