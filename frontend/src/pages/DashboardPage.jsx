import { Users, UserRound, Calendar, Trophy, Target, TrendingUp } from 'lucide-react'
import {
  BarChart, Bar, LineChart, Line, XAxis, YAxis,
  Tooltip, ResponsiveContainer, CartesianGrid,
} from 'recharts'
import { dashboardAPI, playersAPI } from '../services/api'
import { useFetch } from '../hooks/useFetch'
import { StatCard, LoadingSpinner, ErrorBanner, PageHeader } from '../components/ui/index'
import { positionLabel } from '../utils/formatters'

const CHART_TOOLTIP = {
  contentStyle: { background: '#1a2e44', border: '1px solid rgba(255,255,255,0.08)', borderRadius: 8, fontSize: 12 },
  labelStyle: { color: '#94a3b8' },
  itemStyle: { color: '#00b050' },
}

export default function DashboardPage() {
  const { data: stats,   loading: l1, error: e1 } = useFetch(() => dashboardAPI.stats())
  const { data: trend,   loading: l2 }             = useFetch(() => dashboardAPI.goalsTrend())
  const { data: perf,    loading: l3 }             = useFetch(() => dashboardAPI.teamPerformance())
  const { data: scorers, loading: l4 }             = useFetch(() => playersAPI.topScorers(5))

  const loading = l1 || l2 || l3 || l4

  if (loading) return <LoadingSpinner message="Loading dashboard..." />
  if (e1)      return <ErrorBanner message={e1} />

  return (
    <div>
      <PageHeader title="Dashboard" subtitle="League overview and analytics" />

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 mb-8">
        <StatCard label="Teams"      value={stats?.total_teams}       icon={Users}    accent />
        <StatCard label="Players"    value={stats?.total_players}     icon={UserRound} />
        <StatCard label="Matches"    value={stats?.total_matches}     icon={Calendar} />
        <StatCard label="Played"     value={stats?.completed_matches} icon={Trophy} />
        <StatCard label="Goals"      value={stats?.total_goals}       icon={Target}   accent />
        <StatCard label="Scheduled"  value={stats?.scheduled_matches} icon={TrendingUp} />
      </div>

      {/* Leader + Top scorer */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 mb-8">
        {stats?.leader && (
          <div className="card border-pitch-500/30">
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">
              🏆 League Leader
            </p>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xl font-bold text-white font-display">
                  {stats.leader.team_name}
                </p>
                <p className="text-sm text-slate-400 mt-0.5">
                  P{stats.leader.played} · W{stats.leader.won} D{stats.leader.drawn} L{stats.leader.lost}
                </p>
              </div>
              <div className="text-right">
                <p className="text-4xl font-bold text-pitch-400 font-display">
                  {stats.leader.points}
                </p>
                <p className="text-xs text-slate-500">points</p>
              </div>
            </div>
          </div>
        )}

        {stats?.top_scorer && (
          <div className="card">
            <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3">
              ⚽ Top Scorer
            </p>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xl font-bold text-white font-display">
                  {stats.top_scorer.name}
                </p>
                <p className="text-sm text-slate-400 mt-0.5">
                  {stats.top_scorer.team_name} · {positionLabel(stats.top_scorer.position)}
                </p>
              </div>
              <div className="text-right">
                <p className="text-4xl font-bold text-yellow-400 font-display">
                  {stats.top_scorer.goals}
                </p>
                <p className="text-xs text-slate-500">goals</p>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 mb-8">
        {/* Goals per matchday */}
        <div className="card">
          <p className="section-title text-sm mb-4">Goals Per Matchday</p>
          {trend?.length ? (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="matchday" tick={{ fontSize: 11, fill: '#64748b' }}
                       label={{ value: 'Matchday', position: 'insideBottom', offset: -2, fill: '#475569', fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11, fill: '#64748b' }} />
                <Tooltip {...CHART_TOOLTIP} />
                <Line type="monotone" dataKey="goals" stroke="#00b050" strokeWidth={2}
                      dot={{ fill: '#00b050', r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-slate-500 text-sm py-8 text-center">No match data yet</p>
          )}
        </div>

        {/* Team points */}
        <div className="card">
          <p className="section-title text-sm mb-4">Team Points</p>
          {perf?.length ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={perf} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 11, fill: '#64748b' }} />
                <YAxis dataKey="team" type="category" tick={{ fontSize: 11, fill: '#94a3b8' }} width={80} />
                <Tooltip {...CHART_TOOLTIP} />
                <Bar dataKey="points" fill="#00b050" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-slate-500 text-sm py-8 text-center">No standings data yet</p>
          )}
        </div>
      </div>

      {/* Top scorers table */}
      <div className="card">
        <p className="section-title text-sm mb-4">Top Scorers</p>
        {scorers?.length ? (
          <table className="table-base">
            <thead>
              <tr>
                <th>#</th><th>Player</th><th>Team</th>
                <th>Goals</th><th>Assists</th>
              </tr>
            </thead>
            <tbody>
              {scorers.map((p, i) => (
                <tr key={p.id}>
                  <td className="text-slate-500 font-mono">{i + 1}</td>
                  <td className="font-semibold text-white">{p.name}</td>
                  <td className="text-slate-400">{p.team_name || '—'}</td>
                  <td>
                    <span className="font-bold text-pitch-400">{p.goals}</span>
                  </td>
                  <td className="text-slate-400">{p.assists}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <p className="text-slate-500 text-sm">No scorer data yet</p>
        )}
      </div>
    </div>
  )
}
