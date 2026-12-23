import { Route, Routes } from 'react-router'
import LoginPage from './pages/LoginPage'

function App() {
  return (
    <main>
      <h1>Task Manager</h1>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<p>The frontend works. The login page comes next.</p>} />
        <Route path="*" element={<p>Page not found.</p>} />
      </Routes>
    </main>
  )
}

export default App
