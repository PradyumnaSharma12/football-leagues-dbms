import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Redirect to login on 401
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ─── Auth ─────────────────────────────────────────────────────────────────────
export const authAPI = {
  login:    (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  me:       ()     => api.get('/auth/me'),
}

// ─── Teams ────────────────────────────────────────────────────────────────────
export const teamsAPI = {
  list:   ()           => api.get('/teams'),
  get:    (id)         => api.get(`/teams/${id}`),
  create: (data)       => api.post('/teams', data),
  update: (id, data)   => api.put(`/teams/${id}`, data),
  delete: (id)         => api.delete(`/teams/${id}`),
}

// ─── Players ──────────────────────────────────────────────────────────────────
export const playersAPI = {
  list:       (params) => api.get('/players', { params }),
  get:        (id)     => api.get(`/players/${id}`),
  topScorers: (limit)  => api.get('/players/top-scorers', { params: { limit } }),
  create:     (data)   => api.post('/players', data),
  update:     (id, data) => api.put(`/players/${id}`, data),
  delete:     (id)     => api.delete(`/players/${id}`),
}

// ─── Matches ──────────────────────────────────────────────────────────────────
export const matchesAPI = {
  list:         (params)     => api.get('/matches', { params }),
  get:          (id)         => api.get(`/matches/${id}`),
  create:       (data)       => api.post('/matches', data),
  recordResult: (id, data)   => api.post(`/matches/${id}/result`, data),
  delete:       (id)         => api.delete(`/matches/${id}`),
}

// ─── Standings ────────────────────────────────────────────────────────────────
export const standingsAPI = {
  table: () => api.get('/standings'),
}

// ─── Dashboard ────────────────────────────────────────────────────────────────
export const dashboardAPI = {
  stats:           () => api.get('/dashboard/stats'),
  goalsTrend:      (season) => api.get('/dashboard/goals-trend', { params: { season } }),
  teamPerformance: () => api.get('/dashboard/team-performance'),
}

export default api
