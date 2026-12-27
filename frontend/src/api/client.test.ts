import { beforeEach, expect, test, vi } from 'vitest'

import { login } from './auth'
import { ApiError, request } from './client'
import { saveToken } from './token'

const fetchMock = vi.fn<typeof fetch>()

beforeEach(() => {
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})

function sentRequest(): Request {
  const [url, init] = fetchMock.mock.calls[0] ?? []
  if (typeof url !== 'string') throw new Error('fetch was not called with a URL')
  return new Request(new URL(url, 'http://localhost'), init)
}

test('sends the access token and returns the JSON body', async () => {
  saveToken('my-token')
  fetchMock.mockResolvedValue(Response.json({ id: '1' }))

  await expect(request('/users/me')).resolves.toEqual({ id: '1' })

  expect(sentRequest().url).toBe('http://localhost/api/v1/users/me')
  expect(sentRequest().headers.get('Authorization')).toBe('Bearer my-token')
})

test('sends no Authorization header when the user is not logged in', async () => {
  fetchMock.mockResolvedValue(Response.json({}))

  await request('/users/me')

  expect(sentRequest().headers.has('Authorization')).toBe(false)
})

test('login sends the email as a form field called username', async () => {
  fetchMock.mockResolvedValue(Response.json({ access_token: 'abc', token_type: 'bearer' }))

  await login({ email: 'sara@example.com', password: 'secret & safe' })

  expect(sentRequest().headers.get('Content-Type')).toContain('application/x-www-form-urlencoded')
  expect(await sentRequest().text()).toBe('username=sara%40example.com&password=secret+%26+safe')
})

test('returns undefined for 204 No Content', async () => {
  fetchMock.mockResolvedValue(new Response(null, { status: 204 }))

  await expect(request('/tasks/1', { method: 'DELETE' })).resolves.toBeUndefined()
})

test.each([
  ['a text', Response.json({ detail: 'Wrong password' }, { status: 401 }), 401, 'Wrong password'],
  [
    'validation errors',
    Response.json({ detail: [{ loc: ['body', 'title'], msg: 'Too short' }] }, { status: 422 }),
    422,
    'title: Too short',
  ],
  [
    'something that is not JSON',
    new Response('<html>', { status: 502 }),
    502,
    'Something went wrong (error 502).',
  ],
])('throws an ApiError when the error is %s', async (_name, response, status, message) => {
  fetchMock.mockResolvedValue(response)

  const error: unknown = await request('/tasks').catch((reason: unknown) => reason)

  expect(error).toBeInstanceOf(ApiError)
  expect(error).toMatchObject({ status, message })
})

test('throws a readable ApiError when the server cannot be reached', async () => {
  fetchMock.mockRejectedValue(new TypeError('Failed to fetch'))

  const error: unknown = await request('/tasks').catch((reason: unknown) => reason)

  expect(error).toBeInstanceOf(ApiError)
  expect(error).toMatchObject({ status: 0 })
})

test('throws an ApiError when a successful answer is not JSON', async () => {
  fetchMock.mockResolvedValue(new Response('<html>Please wait</html>'))

  await expect(request('/tasks')).rejects.toThrow('The server sent an unexpected answer')
})
