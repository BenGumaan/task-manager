import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router'

import { serverAwakeQuery, startDemo } from '../api/demo'
import { hasLoginExpired, saveToken } from '../api/token'

const CODE_URL = 'https://github.com/BenGumaan/task-manager'

/** Replaces the login page on the public demo website. */
function DemoPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  // Wake up the server now, while the visitor is still reading this page.
  const server = useQuery(serverAwakeQuery)

  const mutation = useMutation({
    mutationFn: async () => {
      // Waits for the request above if it is still running. It does not send a second one.
      await queryClient.fetchQuery(serverAwakeQuery)
      return startDemo()
    },
    onSuccess: async (data) => {
      saveToken(data.access_token)
      await navigate('/', { replace: true })
    },
  })

  return (
    <section className="card auth-card">
      <h2>Try Task Manager</h2>

      {hasLoginExpired() && mutation.isIdle && (
        <p className="notice" role="status">
          Your demo has ended. You can start a new one.
        </p>
      )}

      <p>
        You get your own temporary account with a few example tasks. You do not need an email
        address or a password.
      </p>

      {mutation.isPending && server.isFetching && (
        <p className="notice" role="status">
          The server is starting. This can take about one minute, because it sleeps when nobody uses
          the demo.
        </p>
      )}

      {mutation.isError && (
        <p className="error" role="alert">
          The demo could not start. Please try again in a minute.
        </p>
      )}

      <button
        type="button"
        className="primary"
        disabled={mutation.isPending}
        onClick={() => mutation.mutate()}
      >
        {mutation.isPending ? 'Starting…' : 'Try the demo'}
      </button>

      <p className="hint">
        You can use the demo for 24 hours. <a href={CODE_URL}>See the code on GitHub</a>
      </p>
    </section>
  )
}

export default DemoPage
