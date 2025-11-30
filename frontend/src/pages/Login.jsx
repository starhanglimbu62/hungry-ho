import { useEffect, useState } from 'react'
import { loginWithToken } from '../utils/auth'

export default function Login({ navigate }) {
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
          callback: handleCredentialResponse
        })
        window.google.accounts.id.renderButton(document.getElementById('g_btn'), { theme: 'outline', size: 'large' })
      }
    }

    return () => {
      if (document.head.contains(s)) {
        document.head.removeChild(s)
      }
    }
  }, [])

  async function handleCredentialResponse(resp) {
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
        setError('Google sign-in failed: ' + JSON.stringify(data))
      }
    } catch (err) {
      setError('Error during Google sign-in: ' + err.message)
    }
  }

  return (
    <div className="auth-container">
      <div className="auth-card">
        <h2 className="auth-title">Welcome Back</h2>
        <p className="auth-subtitle">Sign in to your account</p>

        {error && <div className="auth-error">{error}</div>}

        {/* Social Sign-In */}
        <div className="auth-social">
          <div id="g_btn" className="social-btn-container"></div>
        </div>

        <div className="auth-divider">OR</div>

        <p className="auth-note">Email login coming soon. Use Google sign-in or create a new account.</p>

        {/* Footer */}
        <div className="auth-footer">
          <p>Don't have an account? <button onClick={() => navigate('/')} className="link-btn">Sign Up</button></p>
        </div>
      </div>
    </div>
  )
}

