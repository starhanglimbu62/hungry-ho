import { useEffect, useState } from 'react'
import Login from './pages/Login'
import Onboarding from './pages/Onboarding'
import Register from './pages/Register'
import { checkAuth, logout } from './utils/auth'

export default function App() {
  const [route, setRoute] = useState(window.location.pathname || '/')
  const [authed, setAuthed] = useState(null) // null = unknown, false/true known

  window.onpopstate = () => setRoute(window.location.pathname)

  function navigate(path) {
    window.history.pushState({}, '', path)
    setRoute(path)
  }

  useEffect(() => {
    let cancelled = false
    async function check() {
      try {
        const status = await checkAuth()
        if (cancelled) return
        setAuthed(status.authed)
      } catch (err) {
        if (cancelled) return
        setAuthed(false)
      }
    }

    check()
    return () => { cancelled = true }
  }, [])

  // Show nothing while auth check is in progress
  if (authed === null) return null

  function handleLogout() {
    logout()
    navigate('/login')
  }

  if (route.startsWith('/onboard')) {
    if (!authed) {
      navigate('/login')
      return <Login navigate={navigate} />
    }
    return <Onboarding navigate={navigate} />
  }

  if (route.startsWith('/login')) {
    return <Login navigate={navigate} />
  }

  // Default to registration page for unauthenticated users
  return (
    <div>
      {authed && (
        <div style={{ position: 'fixed', right: 12, top: 12 }}>
          <button onClick={handleLogout}>Logout</button>
        </div>
      )}
      <Register navigate={navigate} />
    </div>
  )
}
