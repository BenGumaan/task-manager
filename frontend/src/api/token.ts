// Stores the access token in sessionStorage: it survives a page refresh and is removed when the
// tab closes. JavaScript can read it, so an XSS bug could steal it. Never render HTML from users
// with dangerouslySetInnerHTML.
const TOKEN_KEY = 'access_token'

export function getToken(): string | null {
  return sessionStorage.getItem(TOKEN_KEY)
}

export function saveToken(token: string): void {
  sessionStorage.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  sessionStorage.removeItem(TOKEN_KEY)
}
