import { queryOptions } from '@tanstack/react-query'

import { request } from './client'
import type { components } from './schema'

const RETRY_DELAY = 3000 // milliseconds
const MAX_RETRIES = 40 // 40 x 3 seconds = 2 minutes

/**
 * Wakes up the server. Free hosting stops a server that nobody uses for 15 minutes, and starting
 * it again takes about a minute. Until then the requests fail, so try again many times.
 */
export const serverAwakeQuery = queryOptions({
  queryKey: ['server-awake'],
  queryFn: () => request<{ status: string }>('/health'),
  retry: MAX_RETRIES,
  retryDelay: RETRY_DELAY,
  staleTime: 10 * 60 * 1000, // the server stays awake for 15 minutes
})

export function startDemo(): Promise<components['schemas']['Token']> {
  return request('/auth/demo', { method: 'POST' })
}
