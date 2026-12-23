import { useMutation } from '@tanstack/react-query'
import { useState, type SubmitEvent } from 'react'
import { Link, useNavigate } from 'react-router'

import { login } from '../api/auth'
import { saveToken } from '../api/token'

function LoginPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const navigate = useNavigate()

  const mutation = useMutation({
    mutationFn: login,
    onSuccess: async (data) => {
      saveToken(data.access_token)
      // replace: the Back button then does not return to the login page.
      await navigate('/', { replace: true })
    },
  })

  const handleSubmit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault()
    mutation.mutate({ email, password })
  }

  return (
    <form className="form form-narrow" onSubmit={handleSubmit}>
      <h2>Log in</h2>

      <label htmlFor="email">Email</label>
      <input
        type="email"
        id="email"
        autoComplete="username"
        required
        value={email}
        onChange={(event) => setEmail(event.target.value)}
      />

      <label htmlFor="password">Password</label>
      <input
        type="password"
        id="password"
        autoComplete="current-password"
        required
        value={password}
        onChange={(event) => setPassword(event.target.value)}
      />

      {mutation.isError && (
        <p className="error" role="alert">
          {mutation.error.message}
        </p>
      )}

      <button type="submit" disabled={mutation.isPending}>
        Log in
      </button>

      <p>
        No account yet? <Link to="/register">Create an account</Link>
      </p>
    </form>
  )
}

export default LoginPage
