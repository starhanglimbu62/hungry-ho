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
      }
    }

    return () => {
      if (document.head.contains(s)) {
        document.head.removeChild(s)
      }
    }
  }, [])

  function handleGoogleButtonClick() {
    if (window.google && window.GOOGLE_CLIENT_ID) {
      window.google.accounts.id.renderButton(
        document.createElement('div'),
        { theme: 'outline', size: 'large' }
      )
      window.google.accounts.id.prompt((notification) => {
        if (notification.isNotDisplayed() || notification.isSkippedMoment()) {
          window.google.accounts.id.initialize({
            client_id: window.GOOGLE_CLIENT_ID,
            callback: handleGoogleResponse
          })
        }
      })
    }
  }

  function handleFacebookButtonClick() {
    if (!window.FB) {
      setError('Facebook SDK not loaded. Please refresh the page.')
      return
    }
    
    window.FB.login(async (response) => {
      if (response.authResponse) {
        const accessToken = response.authResponse.accessToken
        await handleFacebookResponse(accessToken)
      } else {
        setError('Facebook sign-up cancelled or failed')
      }
    }, { scope: 'public_profile,email' })
  }

  async function handleFacebookResponse(accessToken) {
    setError('')
    try {
      const r = await fetch('/api/auth/facebook/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ access_token: accessToken })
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
        setError('Facebook sign-up failed: ' + JSON.stringify(data))
      }
    } catch (err) {
      setError('Error during Facebook sign-up: ' + err.message)
    }
  }

  async function handleGoogleResponse(resp) {
    const id_token = resp.credential
    setError('')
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
          <button type="button" onClick={handleGoogleButtonClick} className="social-btn google-btn">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M19.6 10.23c0-.82-.14-1.42-.35-2.05H10v3.72h5.5c-.15.96-.74 2.31-2.04 3.22v2.45h3.16c1.89-1.73 2.98-4.3 2.98-7.34z" fill="#1f2937" />
              <path d="M13.46 15.13c-.83.63-1.96 1.04-3.46 1.04-2.64 0-4.84-1.74-5.64-4.05H1v2.52C2.56 19.54 6 22 10 22c1.69 0 3.37-.29 4.96-.84l-2.52-1.96z" fill="#1f2937" />
              <path d="M3.99 10c0-.69.12-1.35.32-1.97V5.51H1.07A9.973 9.973 0 000 10c0 1.61.29 3.16.79 4.59l3.15-2.46c-.21-.64-.35-1.32-.35-2.03z" fill="#1f2937" />
              <path d="M10 3.88c2.11 0 3.54.75 4.37 1.37l3.27-3.3C13.36.98 11.69 0 10 0 6 0 2.56 2.46 1.07 5.51l3.15 2.46c.9-2.31 3.12-4.09 5.78-4.09z" fill="#1f2937" />
            </svg>
            Sign up with Google
          </button>
          <button type="button" onClick={handleFacebookButtonClick} className="social-btn facebook-btn">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M20 10.055C20 4.505 15.5 0 10 0S0 4.505 0 10.055C0 15.066 3.656 19.195 8.438 19.895V12.969H5.898V10.055H8.438V7.844c0-2.513 1.493-3.903 3.781-3.903 1.095 0 2.238.195 2.238.195v2.46H13.53c-1.242 0-1.63.771-1.63 1.562v1.876h2.773l-.443 2.89h-2.33v6.926C16.344 19.129 20 15.066 20 10.055z" fill="#1877F2" />
            </svg>
            Sign up with Facebook
          </button>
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

