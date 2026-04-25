import { standingsAPI } from '../services/api'
import { useFetch } from '../hooks/useFetch'
import { PageHeader, LoadingSpinner, EmptyState, ErrorBanner } from '../components/ui/index'

export default function StandingsPage() {
  const { data: standings, loading, error } = useFetch(() => standingsAPI.table())

  if (loading) return <LoadingSpinner />
  if (error)   return <ErrorBanner message={error} />

  return (
    <div>
      <PageHeader title="Standings" subtitle="League table — 2024/25 season" />

      {!standings?.length ? (
        <EmptyState message="No standings data yet. Record some match results to see the table." />
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="table-base">
            <thead>
              <tr>
                <th className="w-10">#</th>
                <th>Club</th>
                <th className="text-center">P</th>
                <th className="text-center">W</th>
                <th className="text-center">D</th>
                <th className="text-center">L</th>
                <th className="text-center">GF</th>
                <th className="text-center">GA</th>
                <th className="text-center">GD</th>
                <th className="text-center font-bold">Pts</th>
              </tr>
            </thead>
            <tbody>
              {standings.map((s) => {
                const isTop4    = s.position <= 4
                const isTop6    = s.position <= 6
                const isBottom3 = s.position > standings.length - 3

                return (
                  <tr key={s.team_id} className={s.position === 1 ? 'bg-pitch-500/5' : ''}>
                    <td className="w-10">
                      <div className="flex items-center gap-1.5">
                        <div className={`w-1 h-5 rounded-full ${
                          isTop4    ? 'bg-pitch-500' :
                          isTop6    ? 'bg-blue-400' :
                          isBottom3 ? 'bg-red-500'  : 'bg-transparent'
                        }`} />
                        <span className={`font-mono text-sm ${s.position === 1 ? 'text-pitch-400 font-bold' : 'text-slate-400'}`}>
                          {s.position}
                        </span>
                      </div>
                    </td>
                    <td>
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-white">{s.team_name}</span>
                        <span className="text-xs text-slate-600 hidden sm:inline">{s.team_short_name}</span>
                      </div>
                    </td>
                    <td className="text-center text-slate-400">{s.played}</td>
                    <td className="text-center text-pitch-400 font-semibold">{s.won}</td>
                    <td className="text-center text-slate-400">{s.drawn}</td>
                    <td className="text-center text-red-400">{s.lost}</td>
                    <td className="text-center text-slate-400">{s.goals_for}</td>
                    <td className="text-center text-slate-400">{s.goals_against}</td>
                    <td className={`text-center font-semibold ${
                      s.goal_difference > 0 ? 'text-pitch-400' :
                      s.goal_difference < 0 ? 'text-red-400' : 'text-slate-400'
                    }`}>
                      {s.goal_difference > 0 ? '+' : ''}{s.goal_difference}
                    </td>
                    <td className="text-center">
                      <span className={`font-display text-lg font-bold ${s.position === 1 ? 'text-pitch-400' : 'text-white'}`}>
                        {s.points}
                      </span>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>

          {/* Legend */}
          <div className="px-4 py-3 border-t border-white/5 flex flex-wrap gap-4 text-xs text-slate-500">
            <div className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full bg-pitch-500" /> Champions League</div>
            <div className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full bg-blue-400" /> Europa League</div>
            <div className="flex items-center gap-1.5"><div className="w-2 h-2 rounded-full bg-red-500" /> Relegation</div>
          </div>
        </div>
      )}
    </div>
  )
}
