import { Route, Routes } from 'react-router'

function App() {
  return (
    <main>
      <h1>Task Manager</h1>
      <Routes>
        {/* Next: add <Route path="/login" element={<LoginPage />} /> */}
        <Route path="/" element={<p>The frontend works. The login page comes next.</p>} />
        <Route path="*" element={<p>Page not found.</p>} />
      </Routes>
    </main>
  )
}

export default App
