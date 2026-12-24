// Stores the access token in sessionStorage: it survives a page refresh and is removed when the
// tab closes. JavaScript can read it, so an XSS bug could steal it. Never render HTML from users
// with dangerouslySetInnerHTML.
const TOKEN_KEY = 'access_token'

const listeners = new Set<() => void>()
let loginExpired = false

export function getToken(): string | null {
  return sessionStorage.getItem(TOKEN_KEY)
}

export function saveToken(token: string): void {
  sessionStorage.setItem(TOKEN_KEY, token)
  loginExpired = false
  notifyListeners()
}

/** Use `expired: true` when the server refused the token, so the login page can explain it. */
export function clearToken({ expired = false } = {}): void {
  sessionStorage.removeItem(TOKEN_KEY)
  loginExpired = expired
  notifyListeners()
}

/** True when the user was logged out by the app, and not by a click on "Log out". */
export function hasLoginExpired(): boolean {
  return loginExpired
}

/** Call `listener` when the token changes. Returns a function that stops this. */
export function subscribeToToken(listener: () => void): () => void {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

function notifyListeners(): void {
  listeners.forEach((listener) => listener())
}
