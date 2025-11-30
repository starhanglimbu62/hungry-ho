import { useState, useEffect } from 'react'
import { loginWithToken } from '../utils/auth'

const API_BASE = '' // relative to same origin

export default function Register({ navigate }) {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    // Load Google Identity script
    const s = document.createElement('script')
    s.src = 'https://accounts.google.com/gsi/client'
    s.async = true
    s.defer = true
    document.head.appendChild(s)

    s.onload = () => {
      if (window.google && window.GOOGLE_CLIENT_ID) {
        window.google.accounts.id.initialize({
          client_id: window.GOOGLE_CLIENT_ID,
          callback: handleGoogleResponse
        })
        window.google.accounts.id.renderButton(document.getElementById('g_btn_signup'), { theme: 'outline', size: 'large' })
      }
    }

    return () => {
      if (document.head.contains(s)) {
        document.head.removeChild(s)
      }
    }
  }, [])

  async function handleGoogleResponse(resp) {
    const id_token = resp.credential
    try {
      const r = await fetch('/api/auth/google/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ id_token })
      })
      const data = await r.json()
      if (r.ok) {
        if (data.token) {
          try {
            await loginWithToken(data.token)
          } catch (e) {
            // ignore validation error; token still stored
          }
        }
        window.location = '/dashboard'
      } else {
        setError('Google sign-up failed: ' + JSON.stringify(data))
      }
    } catch (err) {
      setError('Error during Google sign-up: ' + err.message)
    }
  }

  async function submit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const resp = await fetch(`${API_BASE}/api/auth/register/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password })
      })
      const data = await resp.json()
      if (resp.ok) {
        alert('Registered! Redirecting to login...')
        navigate('/login')
      } else {
        setError('Registration failed: ' + Object.values(data).flat().join(', '))
      }
    } catch (err) {
      setError('Error: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h2 className="auth-title">Create Account</h2>
        <p className="auth-subtitle">Sign up with your email or social account</p>

        {error && <div className="auth-error">{error}</div>}

        {/* Social Sign-Up */}
        <div className="auth-social">
          <div id="g_btn_signup" className="social-btn-container"></div>
        </div>

        <div className="auth-divider">OR</div>

        {/* Email Form */}
        <form onSubmit={submit} className="auth-form">
          <div className="form-group">
            <label htmlFor="username">Username</label>
            <input
              id="username"
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              placeholder="Choose a username"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={e => setEmail(e.target.value)}
              placeholder="your@email.com"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="At least 8 characters"
              required
            />
          </div>

          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? 'Creating account...' : 'Create Account'}
          </button>
        </form>

        {/* Footer */}
        <div className="auth-footer">
          <p>Already have an account? <button onClick={() => navigate('/login')} className="link-btn">Sign In</button></p>
        </div>
      </div>
    </div>
  )
}

