import { useQueryClient } from '@tanstack/react-query'
import { Navigate, Outlet, Route, Routes } from 'react-router'

import RequireAuth from './auth/RequireAuth'
import { isDemoMode } from './demoMode'
import DemoPage from './pages/DemoPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import TasksPage from './pages/TasksPage'
import { logout } from './queryClient'

function App() {
  const isDemo = isDemoMode()

  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/login" element={isDemo ? <DemoPage /> : <LoginPage />} />
        <Route
          path="/register"
          element={isDemo ? <Navigate to="/login" replace /> : <RegisterPage />}
        />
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
        {showLogout && isDemoMode() && (
          <p className="notice demo-notice">
            This is a demo for 24 hours. After you log out, you cannot return to these tasks. Please
            do not enter personal information.
          </p>
        )}
        <Outlet />
      </main>
    </>
  )
}

export default App
