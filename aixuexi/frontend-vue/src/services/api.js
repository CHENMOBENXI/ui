import { request } from './http'

export const authApi = {
  login: (payload) => request('/api/auth/login', { method: 'POST', body: JSON.stringify(payload) }),
  register: (payload) => request('/api/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  logout: () => request('/api/auth/logout', { method: 'POST', body: JSON.stringify({}) }),
  check: () => request('/api/auth/check'),
  forgotPassword: (payload) =>
    request('/api/auth/forgot-password', { method: 'POST', body: JSON.stringify(payload) }),
  changePassword: (payload) =>
    request('/api/auth/change_password', { method: 'POST', body: JSON.stringify(payload) })
}

export const questionsApi = {
  getCategories: () => request('/api/questions/categories'),
  getRandom: (params) => request(`/api/questions/random${toQueryString(params)}`),
  submit: (payload) => request('/api/questions/submit', { method: 'POST', body: JSON.stringify(payload) }),
  getWrong: () => request('/api/questions/wrong'),
  getStatistics: () => request('/api/questions/statistics'),
  getAnalysis: () => request('/api/questions/analysis')
}

export const diagnosisApi = {
  getReport: () => request('/api/diagnosis/report')
}

function toQueryString(params = {}) {
  const searchParams = new URLSearchParams()

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.set(key, value)
    }
  })

  const text = searchParams.toString()
  return text ? `?${text}` : ''
}
