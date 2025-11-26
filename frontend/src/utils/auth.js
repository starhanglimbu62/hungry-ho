export function setToken(token) {
  if (typeof window !== 'undefined' && token) {
    localStorage.setItem('hh_token', token)
  }
}

export function getToken() {
  if (typeof window === 'undefined') return null
  return localStorage.getItem('hh_token')
}

export function clearToken() {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('hh_token')
  }
}

/**
 * Attempt to call an API with auth. Behavior:
 * - If a token is present in localStorage, attach `Authorization: Token <token>` and omit credentials.
 * - Otherwise, use credentials: 'include' to rely on the session cookie.
 * Callers that specifically need the session can set `opts.forceSession = true`.
 */
export async function fetchWithAuth(url, opts = {}) {
  const token = getToken()
  const headers = opts.headers ? { ...opts.headers } : {}

  if (opts.forceSession) {
    // Force using session cookie
    return fetch(url, { ...opts, headers, credentials: 'include' })
  }

  if (token) {
    headers['Authorization'] = `Token ${token}`
    return fetch(url, { ...opts, headers, credentials: 'omit' })
  }

  // No token: attempt with session cookie
  return fetch(url, { ...opts, headers, credentials: 'include' })
}

/**
 * Check current authentication status.
 * Tries session first (credentials included), falls back to token if present.
 * Returns { authed: boolean, method: 'session'|'token'|null }
 */
export async function checkAuth() {
  // First try session-based check
  try {
    const sResp = await fetch('/api/users/profile/', { credentials: 'include' })
    if (sResp.status === 200) return { authed: true, method: 'session' }
  } catch (e) {
    // ignore
  }

  // Fall back to token
  const token = getToken()
  if (token) {
    try {
      const tResp = await fetch('/api/users/profile/', { headers: { 'Authorization': `Token ${token}` }, credentials: 'omit' })
      if (tResp.status === 200) return { authed: true, method: 'token' }
    } catch (e) {
      // ignore
    }
  }

  return { authed: false, method: null }
}

/**
 * Login using a DRF token: store token and return result of profile fetch.
 */
export async function loginWithToken(token) {
  setToken(token)
  const res = await fetch('/api/users/profile/', { headers: { 'Authorization': `Token ${token}` }, credentials: 'omit' })
  return res
}

/**
 * Logout: clear stored token and attempt to clear server session.
 */
export async function logout() {
  clearToken()
  try {
    // Hit server logout to clear session cookie
    await fetch('/logout/', { method: 'GET', credentials: 'include' })
  } catch (e) {
    // ignore
  }
}
