import { NavLink } from 'react-router-dom'
import { LayoutDashboard, Users, UserRound, Calendar, Trophy, LogOut } from 'lucide-react'
import { useAuth } from '../../store/AuthContext'
import clsx from 'clsx'

const NAV = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/standings', icon: Trophy,          label: 'Standings' },
  { to: '/matches',   icon: Calendar,        label: 'Matches'   },
  { to: '/teams',     icon: Users,           label: 'Teams'     },
  { to: '/players',   icon: UserRound,       label: 'Players'   },
]

export default function Sidebar() {
  const { user, logout } = useAuth()

  return (
    <aside className="w-56 flex-shrink-0 bg-navy-700 border-r border-white/5 flex flex-col min-h-screen">
      {/* Logo */}
      <div className="px-5 py-5 border-b border-white/5">
        <div className="flex items-center gap-2.5">
          <span className="text-2xl">⚽</span>
          <div>
            <p className="font-display text-base font-bold text-white uppercase tracking-wider leading-none">
              League
            </p>
            <p className="font-display text-xs text-pitch-400 uppercase tracking-widest">
              Manager
            </p>
          </div>
        </div>
      </div>

      {/* Nav links */}
      <nav className="flex-1 px-3 py-4 space-y-0.5">
        {NAV.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-pitch-500/15 text-pitch-400'
                  : 'text-slate-400 hover:text-slate-100 hover:bg-white/5'
              )
            }
          >
            <Icon size={16} />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* User footer */}
      <div className="px-3 pb-4 border-t border-white/5 pt-3">
        <div className="px-3 py-2 mb-1">
          <p className="text-sm font-semibold text-white truncate">{user?.username}</p>
          <p className="text-xs text-slate-500 capitalize">{user?.role}</p>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-slate-400
                     hover:text-red-400 hover:bg-red-500/10 transition-colors"
        >
          <LogOut size={15} />
          Sign out
        </button>
      </div>
    </aside>
  )
}
