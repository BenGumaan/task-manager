import { request } from './client'
import type { components } from './schema'

export type User = components['schemas']['UserRead']
type Credentials = components['schemas']['UserCreate']
type Token = components['schemas']['Token']

export function register(credentials: Credentials): Promise<User> {
  return request('/auth/register', { method: 'POST', body: credentials })
}

/** Returns the token. The caller decides what to do with it (see saveToken in token.ts). */
export function login({ email, password }: Credentials): Promise<Token> {
  // OAuth2 wants a form, and it calls the email field "username".
  const form = new URLSearchParams({ username: email, password })
  return request('/auth/login', { method: 'POST', body: form })
}

export function getCurrentUser(): Promise<User> {
  return request('/users/me')
}
