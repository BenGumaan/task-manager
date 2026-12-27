import { getToken } from './token'

const API_URL = '/api/v1'

/**
 * A request failed. `message` is safe to show to the user.
 * `status` is the HTTP status code, or 0 when the server could not be reached.
 */
export class ApiError extends Error {
  readonly status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

interface RequestOptions {
  method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
  /** Sent as JSON, or as a form when it is a URLSearchParams object. */
  body?: unknown
}

/**
 * Send a request to the backend, with the access token if there is one.
 * T is the type of the response. TypeScript trusts it, so take it from schema.d.ts.
 */
export async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body } = options
  const headers = new Headers()

  const token = getToken()
  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }

  let requestBody: BodyInit | undefined
  if (body instanceof URLSearchParams) {
    requestBody = body // fetch sets the form Content-Type itself
  } else if (body !== undefined) {
    headers.set('Content-Type', 'application/json')
    requestBody = JSON.stringify(body)
  }

  let response: Response
  try {
    response = await fetch(API_URL + path, { method, headers, body: requestBody })
  } catch {
    // fetch throws only when there is no answer at all, for example without internet.
    throw new ApiError(0, 'Could not reach the server. Check your connection and try again.')
  }

  if (!response.ok) {
    throw new ApiError(response.status, await readErrorMessage(response))
  }
  if (response.status === 204) {
    return undefined as T // DELETE has no response body
  }
  try {
    return (await response.json()) as T
  } catch {
    // Not JSON, for example the "please wait" page of a hosting company.
    throw new ApiError(response.status, 'The server sent an unexpected answer. Try again.')
  }
}

/** FastAPI sends { detail: "text" }, or { detail: [{ loc, msg }] } for a 422. */
async function readErrorMessage(response: Response): Promise<string> {
  const fallback = `Something went wrong (error ${response.status}).`
  const body: unknown = await response.json().catch(() => null) // the body may not be JSON

  if (typeof body !== 'object' || body === null || !('detail' in body)) return fallback
  if (typeof body.detail === 'string') return body.detail
  if (!Array.isArray(body.detail)) return fallback

  const messages = body.detail.filter(isValidationError).map(({ loc, msg }) => {
    return `${loc.at(-1) ?? 'request'}: ${msg}`
  })
  return messages.join('. ') || fallback
}

function isValidationError(item: unknown): item is { loc: (string | number)[]; msg: string } {
  return (
    typeof item === 'object' &&
    item !== null &&
    'loc' in item &&
    Array.isArray(item.loc) &&
    'msg' in item &&
    typeof item.msg === 'string'
  )
}
