const DEFAULT_API_URL = 'http://localhost:8000/api/v1'

export function getApiBaseUrl(): string {
  if (typeof process !== 'undefined' && process.env?.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL.replace(/\/$/, '')
  }
  return DEFAULT_API_URL
}

export function getAuthToken(): string | null {
  if (typeof window !== 'undefined') {
    return localStorage.getItem('trustlayer_token')
  }
  return null
}

export function setAuthToken(token: string): void {
  if (typeof window !== 'undefined') {
    localStorage.setItem('trustlayer_token', token)
  }
}

export function clearAuthToken(): void {
  if (typeof window !== 'undefined') {
    localStorage.removeItem('trustlayer_token')
  }
}

export async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  }

  const token = getAuthToken()
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const mergedHeaders = { ...headers, ...(init?.headers as Record<string, string>) }
  const baseUrl = getApiBaseUrl()
  const cleanPath = path.startsWith('/') ? path : `/${path}`
  const url = `${baseUrl}${cleanPath}`

  const response = await fetch(url, {
    ...init,
    headers: mergedHeaders,
  })

  if (!response.ok) {
    let errorDetail = `Request failed (${response.status})`
    try {
      const errJson = await response.json()
      if (errJson && errJson.detail) {
        errorDetail = Array.isArray(errJson.detail)
          ? errJson.detail.map((d: any) => d.msg || JSON.stringify(d)).join(', ')
          : String(errJson.detail)
      }
    } catch {
      // ignore
    }
    throw new Error(errorDetail)
  }

  return response.json() as Promise<T>
}

export const apiConfigured = true
