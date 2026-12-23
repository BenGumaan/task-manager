// Stores the access token in sessionStorage: it survives a page refresh and is removed when the
// tab closes. JavaScript can read it, so an XSS bug could steal it. Never render HTML from users
// with dangerouslySetInnerHTML.
const TOKEN_KEY = 'access_token'

const listeners = new Set<() => void>()

export function getToken(): string | null {
  return sessionStorage.getItem(TOKEN_KEY)
}

export function saveToken(token: string): void {
  sessionStorage.setItem(TOKEN_KEY, token)
  notifyListeners()
}

export function clearToken(): void {
  sessionStorage.removeItem(TOKEN_KEY)
  notifyListeners()
}

/** Call `listener` when the token changes. Returns a function that stops this. */
export function subscribeToToken(listener: () => void): () => void {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

function notifyListeners(): void {
  listeners.forEach((listener) => listener())
}
