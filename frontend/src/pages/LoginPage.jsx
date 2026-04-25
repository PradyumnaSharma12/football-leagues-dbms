import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../store/AuthContext'
import toast from 'react-hot-toast'

export default function LoginPage() {
  const { login } = useAuth()
  const navigate   = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    try {
      await login(form.email, form.password)
      toast.success('Welcome back!')
      navigate('/dashboard')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Login failed')
    } finally {
      setLoading(false)
    }
  }

  const quickLogin = (email, password) => setForm({ email, password })

  return (
    <div className="min-h-screen bg-navy-900 flex items-center justify-center p-4">
      {/* Background decoration */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-40 -right-40 w-96 h-96 bg-pitch-500/5 rounded-full blur-3xl" />
        <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-pitch-500/5 rounded-full blur-3xl" />
      </div>

      <div className="relative w-full max-w-sm">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="text-5xl mb-3">⚽</div>
          <h1 className="font-display text-3xl font-bold text-white uppercase tracking-wider">
            League Manager
          </h1>
          <p className="text-slate-500 text-sm mt-1">Football Analytics Platform</p>
        </div>

        {/* Card */}
        <div className="card border-white/10">
          <h2 className="text-lg font-semibold text-white mb-5">Sign in to your account</h2>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">Email</label>
              <input
                type="email"
                className="input"
                placeholder="you@example.com"
                value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                required
              />
            </div>

            <div>
              <label className="label">Password</label>
              <input
                type="password"
                className="input"
                placeholder="••••••••"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                required
              />
            </div>

            <button type="submit" className="btn-primary w-full py-2.5 mt-2" disabled={loading}>
              {loading ? 'Signing in...' : 'Sign in'}
            </button>
          </form>
        </div>

        {/* Quick login shortcuts */}
        <div className="mt-4 card border-white/5">
          <p className="text-xs text-slate-500 mb-3 font-semibold uppercase tracking-wider">
            Quick login (dev)
          </p>
          <div className="grid grid-cols-3 gap-2">
            {[
              { label: 'Admin',   email: 'admin@league.com',   pw: 'admin123'   },
              { label: 'Manager', email: 'manager@league.com', pw: 'manager123' },
              { label: 'Viewer',  email: 'viewer@league.com',  pw: 'viewer123'  },
            ].map(({ label, email, pw }) => (
              <button
                key={label}
                onClick={() => quickLogin(email, pw)}
                className="text-xs py-1.5 px-2 rounded bg-navy-500 hover:bg-navy-700
                           border border-white/5 text-slate-300 transition-colors"
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
