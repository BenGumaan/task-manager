import { useQueryClient } from '@tanstack/react-query'
import { Outlet, Route, Routes } from 'react-router'

import RequireAuth from './auth/RequireAuth'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import TasksPage from './pages/TasksPage'
import { logout } from './queryClient'

function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="*" element={<p>Page not found.</p>} />
      </Route>

      {/* Every route in here needs a logged-in user. */}
      <Route element={<RequireAuth />}>
        <Route element={<Layout showLogout />}>
          <Route path="/" element={<TasksPage />} />
        </Route>
      </Route>
    </Routes>
  )
}

/** The page header. Outlet is the place where the current page appears. */
function Layout({ showLogout = false }: { showLogout?: boolean }) {
  const queryClient = useQueryClient()

  return (
    <>
      <header className="header">
        <div className="header-content">
          <img src="/favicon.svg" alt="" className="logo" />
          <h1>Task Manager</h1>
          {showLogout && (
            <button type="button" onClick={() => logout(queryClient)}>
              Log out
            </button>
          )}
        </div>
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}

export default App
