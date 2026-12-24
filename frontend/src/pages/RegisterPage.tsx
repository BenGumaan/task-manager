import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState, type SubmitEvent } from 'react'
import { Link, useNavigate } from 'react-router'

import { login, register } from '../api/auth'
import { saveToken } from '../api/token'

const MUTATION_KEY = ['register']

function RegisterPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const mutation = useMutation({
    mutationKey: MUTATION_KEY,
    // Register and log in with one click.
    mutationFn: async (credentials: { email: string; password: string }) => {
      await register(credentials)
      return login(credentials)
    },
    onSuccess: async (data) => {
      saveToken(data.access_token)
      await navigate('/', { replace: true })
    },
  })

  const handleSubmit = (event: SubmitEvent<HTMLFormElement>) => {
    event.preventDefault()
    // Ignore a fast double-click: a second request would fail with "Email is already registered".
    if (queryClient.isMutating({ mutationKey: MUTATION_KEY })) return
    mutation.mutate({ email, password })
  }

  return (
    <form className="card form auth-card" onSubmit={handleSubmit}>
      <h2>Create an account</h2>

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
        autoComplete="new-password"
        required
        minLength={8}
        maxLength={128}
        aria-describedby="password-hint"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
      />
      <small id="password-hint" className="hint">
        At least 8 characters
      </small>

      {mutation.isError && (
        <p className="error" role="alert">
          {mutation.error.message}
        </p>
      )}

      <button type="submit" className="primary" disabled={mutation.isPending}>
        Create account
      </button>

      <p>
        Already have an account? <Link to="/login">Log in</Link>
      </p>
    </form>
  )
}

export default RegisterPage
