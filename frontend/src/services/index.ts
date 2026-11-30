import { apiRequest, API_BASE_URL } from '@/src/lib/api'
import {
  auditEvents as demoAuditEvents,
  cases as demoCases,
  customers as demoCustomers,
  screenings as demoScreenings,
  riskDistribution as demoRiskDistribution,
  screeningActivity as demoScreeningActivity,
  investigationTrend as demoInvestigationTrend,
} from './demo-data'
import type { Customer, CaseRecord, ScreeningRecord, AuditEvent } from '@/src/types'

// Helper for safe API call with fallback to demo data if backend is offline during build
async function safeApi<T>(fn: () => Promise<T>, fallback: T): Promise<T> {
  try {
    return await fn()
  } catch (err) {
    console.warn('API call failed, falling back to demo state:', err)
    return fallback
  }
}

export const authService = {
  login: async (body: { email: string; password: string }) => {
    const res = await apiRequest<{ access_token: string; user: any }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(body),
    })
    if (typeof window !== 'undefined' && res.access_token) {
      localStorage.setItem('trustlayer_token', res.access_token)
      localStorage.setItem('trustlayer_user', JSON.stringify(res.user))
    }
    return res
  },
  register: async (body: { name: string; email: string; password: string; role?: string }) => {
    const res = await apiRequest<{ access_token: string; user: any }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(body),
    })
    if (typeof window !== 'undefined' && res.access_token) {
      localStorage.setItem('trustlayer_token', res.access_token)
      localStorage.setItem('trustlayer_user', JSON.stringify(res.user))
    }
    return res
  },
  forgotPassword: (email: string) =>
    apiRequest<{ message: string; reset_sent: boolean }>('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    }),
  me: () => apiRequest<any>('/auth/me'),
  logout: () => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('trustlayer_token')
      localStorage.removeItem('trustlayer_user')
    }
  },
}

export const customerService = {
  list: async (query?: string, filter?: string) => {
    const params = new URLSearchParams()
    if (query) params.append('q', query)
    if (filter && filter !== 'All customers') params.append('filter', filter)
    const qs = params.toString() ? `?${params.toString()}` : ''
    return safeApi(() => apiRequest<Customer[]>(`/customers${qs}`), demoCustomers)
  },
  get: async (id: string) => {
    return safeApi(
      () => apiRequest<Customer>(`/customers/${encodeURIComponent(id)}`),
      demoCustomers.find(c => c.id === id) ?? null
    )
  },
  create: async (data: Partial<Customer>) => {
    return apiRequest<Customer>('/customers', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },
  update: async (id: string, data: Partial<Customer>) => {
    return apiRequest<Customer>(`/customers/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    })
  },
  delete: async (id: string) => {
    return apiRequest<any>(`/customers/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    })
  },
}

export const screeningService = {
  list: async (subject?: string, category?: string) => {
    const params = new URLSearchParams()
    if (subject) params.append('subject', subject)
    if (category && category !== 'All categories') params.append('category', category)
    const qs = params.toString() ? `?${params.toString()}` : ''
    return safeApi(() => apiRequest<ScreeningRecord[]>(`/screening${qs}`), demoScreenings)
  },
  run: async (subject: string, category: string = 'All categories') => {
    return apiRequest<{ subject: string; matches_found: number; results: ScreeningRecord[] }>('/screening', {
      method: 'POST',
      body: JSON.stringify({ subject, category }),
    })
  },
  get: async (id: string) => {
    return safeApi(
      () => apiRequest<ScreeningRecord>(`/screening/${encodeURIComponent(id)}`),
      demoScreenings.find(s => s.id === id) ?? null
    )
  },
  review: async (id: string, decision: string, notes?: string) => {
    return apiRequest<ScreeningRecord>(`/screening/${encodeURIComponent(id)}/review`, {
      method: 'POST',
      body: JSON.stringify({ decision, notes }),
    })
  },
  addNote: async (id: string, note: string) => {
    return apiRequest<any>(`/screening/${encodeURIComponent(id)}/notes`, {
      method: 'POST',
      body: JSON.stringify({ note }),
    })
  },
}

export const riskService = {
  overview: async () => {
    return safeApi(() => apiRequest<any>('/risk/overview'), {
      portfolio_health: 82,
      total_customers: 24891,
      distribution: demoRiskDistribution,
      history: [],
      factors: [],
    })
  },
  distribution: async () => {
    return safeApi(() => apiRequest<any[]>('/analytics/risk-distribution'), demoRiskDistribution)
  },
  activity: async (period: string = 'Last 7 days') => {
    return safeApi(
      () => apiRequest<any[]>(`/analytics/screening-activity?period=${encodeURIComponent(period)}`),
      demoScreeningActivity
    )
  },
  getScore: async (customerId: string) => {
    try {
      const res = await apiRequest<{ risk_score: number }>(`/risk/${encodeURIComponent(customerId)}`)
      return res.risk_score
    } catch {
      return demoCustomers.find(c => c.id === customerId)?.score ?? 0
    }
  },
  assess: async (customerId: string) => {
    return apiRequest<any>(`/risk/assess?customer_id=${encodeURIComponent(customerId)}`, {
      method: 'POST',
    })
  },
}

export const investigationService = {
  list: async () => {
    return safeApi(
      () => apiRequest<any[]>('/investigations'),
      demoCases.filter(c => c.status !== 'Resolved')
    )
  },
  active: async () => {
    return safeApi(() => apiRequest<any>('/investigations/active'), null)
  },
  get: async (id: string) => {
    return safeApi(() => apiRequest<any>(`/investigations/${encodeURIComponent(id)}`), null)
  },
  update: async (id: string, patch: any) => {
    return apiRequest<any>(`/investigations/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: JSON.stringify(patch),
    })
  },
  trend: async (period: string = 'Last 7 days') => {
    return safeApi(
      () => apiRequest<any[]>(`/analytics/investigation-trends?period=${encodeURIComponent(period)}`),
      demoInvestigationTrend
    )
  },
  assistant: async (prompt: string, investigation_id?: string) => {
    try {
      const res = await apiRequest<{ analysis: string }>('/investigations/assistant', {
        method: 'POST',
        body: JSON.stringify({ prompt, investigation_id }),
      })
      return res.analysis
    } catch {
      return `Demo analysis: ${prompt}. Review supporting customer registry records and escalate any unresolved matches.`
    }
  },
}

export const caseService = {
  list: async (query?: string, filter?: string) => {
    const params = new URLSearchParams()
    if (query) params.append('q', query)
    if (filter && filter !== 'All cases') params.append('filter', filter)
    const qs = params.toString() ? `?${params.toString()}` : ''
    return safeApi(() => apiRequest<CaseRecord[]>(`/cases${qs}`), demoCases)
  },
  get: async (id: string) => {
    return safeApi(
      () => apiRequest<any>(`/cases/${encodeURIComponent(id)}`),
      demoCases.find(c => c.id === id) ?? null
    )
  },
  create: async (data: Partial<CaseRecord>) => {
    return apiRequest<CaseRecord>('/cases', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },
  update: async (id: string, changes: Partial<CaseRecord>) => {
    return apiRequest<CaseRecord>(`/cases/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: JSON.stringify(changes),
    })
  },
  addNote: async (id: string, note: string) => {
    return apiRequest<any>(`/cases/${encodeURIComponent(id)}/notes?note=${encodeURIComponent(note)}`, {
      method: 'POST',
    })
  },
}

export const analyticsService = {
  overview: async (period: string = 'Last 7 days') => {
    return safeApi(() => apiRequest<any>(`/analytics/overview?period=${encodeURIComponent(period)}`), {
      total_customers: demoCustomers.length,
      pending_verifications: demoCustomers.filter(item => item.status === 'Pending').length,
      high_risk_customers: demoCustomers.filter(item => item.risk === 'High' || item.risk === 'Critical').length,
      active_investigations: demoCases.filter(item => item.status !== 'Resolved').length,
      kpis: [],
      screening_activity: demoScreeningActivity,
      risk_distribution: demoRiskDistribution,
      investigation_trend: demoInvestigationTrend,
      compliance_score: 98.4,
      cdd_score: 99.2,
      ongoing_screening_score: 98.7,
      case_sla_score: 96.8,
      alerts: [],
    })
  },
}

export const businessService = {
  queue: async () => {
    return safeApi(() => apiRequest<any>('/businesses/queue'), {
      awaiting_review: 128,
      in_progress: 42,
      completed_today: 316,
      avg_review_time: '4.2h',
      records: [],
    })
  },
  list: async () => {
    return safeApi(() => apiRequest<any[]>('/businesses'), [])
  },
}

export const reportService = {
  export: async () => ({ customers: demoCustomers, cases: demoCases, screenings: demoScreenings }),
  audit: async (query?: string) => {
    const qs = query ? `?q=${encodeURIComponent(query)}` : ''
    return safeApi(() => apiRequest<AuditEvent[]>(`/audit-logs${qs}`), demoAuditEvents)
  },
  exportCsvUrl: (type: 'customers' | 'cases' | 'screenings' | 'audit') =>
    `${API_BASE_URL}/reports/export?type=${type}`,
}

export const auditService = {
  list: async (query?: string) => {
    const qs = query ? `?q=${encodeURIComponent(query)}` : ''
    return safeApi(() => apiRequest<AuditEvent[]>(`/audit-logs${qs}`), demoAuditEvents)
  },
  create: async (data: Partial<AuditEvent>) => {
    return apiRequest<AuditEvent>('/audit-logs', {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },
}
