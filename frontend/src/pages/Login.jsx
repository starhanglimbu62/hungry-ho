import { useEffect } from 'react'
import { loginWithToken } from '../utils/auth'

export default function Login({ navigate }) {
  useEffect(() => {
    // load Google Identity script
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

    return () => { document.head.removeChild(s) }
  }, [])

  async function handleCredentialResponse(resp) {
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
        // If backend returned a DRF token, save it and validate.
        if (data.token) {
          try {
            await loginWithToken(data.token)
          } catch (e) {
            // ignore validation error; token still stored
          }
        }
        // navigate to onboarding
        window.location = '/onboard/'
      } else {
        alert('Google sign-in failed: ' + JSON.stringify(data))
      }
    } catch (err) {
      alert('Error during Google sign-in: ' + err)
    }
  }

  return (
    <div style={{ maxWidth: 600, margin: '40px auto', padding: 16 }}>
      <h2>Login</h2>
      <div id="g_btn"></div>
      <div style={{ marginTop: 12 }}>
        <button onClick={() => navigate('/')}>Back to Register</button>
      </div>
    </div>
  )
}
