import { useState } from 'react'
import { Plus, CheckCircle, Trash2, Filter } from 'lucide-react'
import toast from 'react-hot-toast'
import { matchesAPI, teamsAPI } from '../services/api'
import { useFetch, useMutation } from '../hooks/useFetch'
import { useAuth } from '../store/AuthContext'
import {
  PageHeader, LoadingSpinner, EmptyState, ErrorBanner,
  Modal, ConfirmDialog, FormField,
} from '../components/ui/index'
import { formatDateTime, statusColor } from '../utils/formatters'

const EMPTY_MATCH = { home_team_id: '', away_team_id: '', match_date: '', venue: '', matchday: '', season: '2024-25' }
const EMPTY_RESULT = { home_goals: '', away_goals: '' }

export default function MatchesPage() {
  const { canEdit } = useAuth()
  const [statusFilter, setStatusFilter] = useState('')

  const { data: matches, loading, error, refetch } = useFetch(
    () => matchesAPI.list({ status: statusFilter || undefined }),
    [statusFilter]
  )
  const { data: teams } = useFetch(() => teamsAPI.list())

  const [matchModal, setMatchModal]   = useState(false)
  const [resultModal, setResultModal] = useState(null)
  const [deleting, setDeleting]       = useState(null)
  const [form, setForm]               = useState(EMPTY_MATCH)
  const [result, setResult]           = useState(EMPTY_RESULT)

  const { mutate: createMatch, loading: creating }  = useMutation((d) => matchesAPI.create(d))
  const { mutate: recordRes,   loading: recording } = useMutation((id, d) => matchesAPI.recordResult(id, d))
  const { mutate: destroy,     loading: destroying } = useMutation((id) => matchesAPI.delete(id))

  const handleCreateMatch = async (e) => {
    e.preventDefault()
    try {
      await createMatch({ ...form, home_team_id: Number(form.home_team_id), away_team_id: Number(form.away_team_id), matchday: form.matchday ? Number(form.matchday) : null })
      toast.success('Match scheduled')
      setMatchModal(false)
      setForm(EMPTY_MATCH)
      refetch()
    } catch (err) { toast.error(err.message) }
  }

  const handleRecordResult = async (e) => {
    e.preventDefault()
    try {
      await recordRes(resultModal.id, { home_goals: Number(result.home_goals), away_goals: Number(result.away_goals) })
      toast.success('Result recorded & standings updated')
      setResultModal(null)
      setResult(EMPTY_RESULT)
      refetch()
    } catch (err) { toast.error(err.message) }
  }

  const handleDelete = async () => {
    try {
      await destroy(deleting.id)
      toast.success('Match removed')
      setDeleting(null)
      refetch()
    } catch (err) { toast.error(err.message) }
  }

  const teamName = (id) => teams?.find(t => t.id === id)?.name ?? '—'

  if (loading) return <LoadingSpinner />
  if (error)   return <ErrorBanner message={error} />

  return (
    <div>
      <PageHeader
        title="Matches"
        subtitle={`${matches?.length ?? 0} fixtures`}
        action={canEdit && (
          <button className="btn-primary flex items-center gap-2" onClick={() => setMatchModal(true)}>
            <Plus size={15} /> Schedule Match
          </button>
        )}
      />

      {/* Status filter */}
      <div className="flex items-center gap-3 mb-5">
        <Filter size={14} className="text-slate-500" />
        {['', 'scheduled', 'completed', 'live', 'postponed'].map((s) => (
          <button
            key={s}
            onClick={() => setStatusFilter(s)}
            className={`px-3 py-1.5 rounded text-xs font-semibold transition-colors ${
              statusFilter === s ? 'bg-pitch-500 text-white' : 'bg-navy-700 text-slate-400 hover:text-white'
            }`}
          >
            {s ? s.charAt(0).toUpperCase() + s.slice(1) : 'All'}
          </button>
        ))}
      </div>

      {!matches?.length ? (
        <EmptyState message="No matches found" />
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="table-base">
            <thead>
              <tr>
                <th>MD</th><th>Home</th><th>Score</th><th>Away</th>
                <th>Date</th><th>Status</th>
                {canEdit && <th />}
              </tr>
            </thead>
            <tbody>
              {matches.map((m) => (
                <tr key={m.id}>
                  <td className="text-slate-500 w-10 font-mono">{m.matchday ?? '—'}</td>
                  <td className="font-semibold text-white text-right pr-2">{m.home_team_name}</td>
                  <td className="text-center w-20">
                    {m.status === 'completed' ? (
                      <span className="font-display text-lg font-bold text-white">
                        {m.home_goals} – {m.away_goals}
                      </span>
                    ) : (
                      <span className="text-slate-600 text-sm">vs</span>
                    )}
                  </td>
                  <td className="font-semibold text-white pl-2">{m.away_team_name}</td>
                  <td className="text-slate-400 text-xs">{formatDateTime(m.match_date)}</td>
                  <td><span className={statusColor(m.status)}>{m.status}</span></td>
                  {canEdit && (
                    <td>
                      <div className="flex gap-1 justify-end">
                        {m.status !== 'completed' && (
                          <button
                            onClick={() => { setResultModal(m); setResult(EMPTY_RESULT) }}
                            className="p-1.5 rounded hover:bg-pitch-500/10 text-slate-400 hover:text-pitch-400 transition-colors"
                            title="Record result"
                          >
                            <CheckCircle size={14} />
                          </button>
                        )}
                        <button onClick={() => setDeleting(m)} className="p-1.5 rounded hover:bg-red-500/10 text-slate-400 hover:text-red-400 transition-colors">
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Schedule match modal */}
      <Modal open={matchModal} onClose={() => setMatchModal(false)} title="Schedule Match">
        <form onSubmit={handleCreateMatch} className="space-y-4">
          <FormField label="Home Team" required>
            <select className="select" value={form.home_team_id} onChange={e => setForm({...form, home_team_id: e.target.value})} required>
              <option value="">Select team</option>
              {teams?.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </FormField>
          <FormField label="Away Team" required>
            <select className="select" value={form.away_team_id} onChange={e => setForm({...form, away_team_id: e.target.value})} required>
              <option value="">Select team</option>
              {teams?.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
            </select>
          </FormField>
          <div className="grid grid-cols-2 gap-3">
            <FormField label="Match Date & Time" required>
              <input type="datetime-local" className="input" value={form.match_date} onChange={e => setForm({...form, match_date: e.target.value})} required />
            </FormField>
            <FormField label="Matchday">
              <input type="number" className="input" min="1" value={form.matchday} onChange={e => setForm({...form, matchday: e.target.value})} />
            </FormField>
          </div>
          <FormField label="Venue">
            <input className="input" value={form.venue} onChange={e => setForm({...form, venue: e.target.value})} />
          </FormField>
          <FormField label="Season">
            <input className="input" value={form.season} onChange={e => setForm({...form, season: e.target.value})} />
          </FormField>
          <div className="flex gap-3 justify-end pt-2">
            <button type="button" className="btn-secondary" onClick={() => setMatchModal(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={creating}>
              {creating ? 'Scheduling...' : 'Schedule'}
            </button>
          </div>
        </form>
      </Modal>

      {/* Record result modal */}
      <Modal open={!!resultModal} onClose={() => setResultModal(null)} title="Record Result" width="max-w-sm">
        {resultModal && (
          <form onSubmit={handleRecordResult} className="space-y-5">
            <div className="text-center text-sm text-slate-400 mb-2">
              <span className="font-semibold text-white">{resultModal.home_team_name}</span>
              {' '}<span className="text-slate-600">vs</span>{' '}
              <span className="font-semibold text-white">{resultModal.away_team_name}</span>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <FormField label={`${resultModal.home_team_name} Goals`} required>
                <input type="number" className="input text-center text-2xl font-bold" min="0" max="99"
                  value={result.home_goals} onChange={e => setResult({...result, home_goals: e.target.value})} required />
              </FormField>
              <FormField label={`${resultModal.away_team_name} Goals`} required>
                <input type="number" className="input text-center text-2xl font-bold" min="0" max="99"
                  value={result.away_goals} onChange={e => setResult({...result, away_goals: e.target.value})} required />
              </FormField>
            </div>
            <div className="flex gap-3 justify-end">
              <button type="button" className="btn-secondary" onClick={() => setResultModal(null)}>Cancel</button>
              <button type="submit" className="btn-primary" disabled={recording}>
                {recording ? 'Saving...' : 'Confirm Result'}
              </button>
            </div>
          </form>
        )}
      </Modal>

      <ConfirmDialog
        open={!!deleting} onClose={() => setDeleting(null)}
        onConfirm={handleDelete} loading={destroying}
        title="Remove Match"
        message={`Remove this fixture? If completed, standings will be adjusted.`}
      />
    </div>
  )
}
