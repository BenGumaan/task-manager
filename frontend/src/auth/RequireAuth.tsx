import { useSyncExternalStore } from 'react'
import { Navigate, Outlet } from 'react-router'

import { getToken, subscribeToToken } from '../api/token'

/**
 * Shows the page only when there is a token. Otherwise it goes to the login page.
 *
 * This is only for a good user experience. The real protection is in the backend, which checks
 * the token on every request.
 */
function RequireAuth() {
  // Renders again when the token changes, for example after a logout.
  const token = useSyncExternalStore(subscribeToToken, getToken)

  return token ? <Outlet /> : <Navigate to="/login" replace />
}

export default RequireAuth
