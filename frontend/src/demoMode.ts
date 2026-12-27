/**
 * True for the public demo website. Set VITE_DEMO_MODE=true when you build the frontend, and
 * DEMO_MODE=true for the backend.
 *
 * Vite puts the value in the JavaScript files during the build, so the page also knows it while
 * the server is still starting.
 */
export function isDemoMode(): boolean {
  return import.meta.env.VITE_DEMO_MODE === 'true'
}
