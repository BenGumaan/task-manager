import { MutationCache, QueryCache, QueryClient } from '@tanstack/react-query'

import { ApiError } from './api/client'
import { clearToken, getToken } from './api/token'

const MAX_RETRIES = 2

export function createQueryClient(): QueryClient {
  /** The token expired or is invalid: log out. RequireAuth then shows the login page. */
  function handleError(error: Error) {
    if (error instanceof ApiError && error.status === 401 && getToken()) {
      logout(queryClient, { expired: true })
    }
  }

  const queryClient = new QueryClient({
    queryCache: new QueryCache({ onError: handleError }),
    mutationCache: new MutationCache({ onError: handleError }),
    defaultOptions: {
      queries: {
        // Try again after a connection or server problem. A 4xx error (for example 404) stays the
        // same when we repeat the request, so show it immediately.
        retry: (failureCount, error) => {
          const isClientError =
            error instanceof ApiError && error.status >= 400 && error.status < 500
          return !isClientError && failureCount < MAX_RETRIES
        },
      },
    },
  })

  return queryClient
}

/** Remove the token and all loaded data, so the next user of this tab cannot see it. */
export function logout(queryClient: QueryClient, { expired = false } = {}): void {
  clearToken({ expired })
  queryClient.clear()
}
