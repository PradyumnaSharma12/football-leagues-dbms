import { useState } from 'react'
import { Plus, Pencil, Trash2, Filter } from 'lucide-react'
import toast from 'react-hot-toast'
import { playersAPI, teamsAPI } from '../services/api'
import { useFetch, useMutation } from '../hooks/useFetch'
import { useAuth } from '../store/AuthContext'
import {
  PageHeader, LoadingSpinner, EmptyState, ErrorBanner,
  Modal, ConfirmDialog, FormField,
} from '../components/ui/index'
import { positionLabel, positionColor } from '../utils/formatters'

const POSITIONS = ['goalkeeper', 'defender', 'midfielder', 'forward']
const EMPTY_FORM = { name: '', position: 'forward', team_id: '', jersey_number: '', nationality: '', goals: 0, assists: 0 }

export default function PlayersPage() {
  const { canEdit } = useAuth()
  const [filters, setFilters] = useState({ position: '', team_id: '' })

  const { data: players, loading, error, refetch } = useFetch(
    () => playersAPI.list({ position: filters.position || undefined, team_id: filters.team_id || undefined }),
    [filters.position, filters.team_id]
  )
  const { data: teams } = useFetch(() => teamsAPI.list())

  const [modal, setModal]       = useState(false)
  const [editing, setEditing]   = useState(null)
  const [deleting, setDeleting] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)

  const { mutate: save, loading: saving }        = useMutation((d) => editing ? playersAPI.update(editing.id, d) : playersAPI.create(d))
  const { mutate: destroy, loading: destroying } = useMutation((id) => playersAPI.delete(id))

  const openCreate = () => { setEditing(null); setForm(EMPTY_FORM); setModal(true) }
  const openEdit   = (p)  => {
    setEditing(p)
    setForm({ name: p.name, position: p.position, team_id: p.team_id || '', jersey_number: p.jersey_number || '', nationality: p.nationality || '', goals: p.goals, assists: p.assists })
    setModal(true)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const payload = {
        ...form,
        team_id:       form.team_id       ? Number(form.team_id)       : null,
        jersey_number: form.jersey_number ? Number(form.jersey_number) : null,
        goals:         Number(form.goals),
        assists:       Number(form.assists),
      }
      await save(payload)
      toast.success(editing ? 'Player updated' : 'Player created')
      setModal(false)
      refetch()
    } catch (err) {
      toast.error(err.message)
    }
  }

  const handleDelete = async () => {
    try {
      await destroy(deleting.id)
      toast.success('Player removed')
      setDeleting(null)
      refetch()
    } catch (err) { toast.error(err.message) }
  }

  if (loading) return <LoadingSpinner />
  if (error)   return <ErrorBanner message={error} />

  return (
    <div>
      <PageHeader
        title="Players"
        subtitle={`${players?.length ?? 0} players`}
        action={canEdit && (
          <button className="btn-primary flex items-center gap-2" onClick={openCreate}>
            <Plus size={15} /> Add Player
          </button>
        )}
      />

      {/* Filters */}
      <div className="flex gap-3 mb-5">
        <div className="flex items-center gap-2 text-slate-500"><Filter size={14} /></div>
        <select className="select w-40" value={filters.position} onChange={e => setFilters({...filters, position: e.target.value})}>
          <option value="">All Positions</option>
          {POSITIONS.map(p => <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
        </select>
        <select className="select w-44" value={filters.team_id} onChange={e => setFilters({...filters, team_id: e.target.value})}>
          <option value="">All Teams</option>
          {teams?.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
        </select>
      </div>

      {!players?.length ? (
        <EmptyState message="No players found" />
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="table-base">
            <thead>
              <tr>
                <th>#</th><th>Name</th><th>Position</th><th>Team</th>
                <th>Goals</th><th>Assists</th><th>YC</th><th>RC</th>
                {canEdit && <th />}
              </tr>
            </thead>
            <tbody>
              {players.map((p) => (
                <tr key={p.id}>
                  <td className="text-slate-500 font-mono w-10">{p.jersey_number || '—'}</td>
                  <td>
                    <div>
                      <p className="font-semibold text-white">{p.name}</p>
                      {p.nationality && <p className="text-xs text-slate-500">{p.nationality}</p>}
                    </div>
                  </td>
                  <td><span className={positionColor(p.position)}>{positionLabel(p.position)}</span></td>
                  <td className="text-slate-400">{p.team_name || <span className="text-slate-600">Unattached</span>}</td>
                  <td><span className="font-bold text-pitch-400">{p.goals}</span></td>
                  <td className="text-slate-400">{p.assists}</td>
                  <td><span className="text-yellow-400">{p.yellow_cards}</span></td>
                  <td><span className="text-red-400">{p.red_cards}</span></td>
                  {canEdit && (
                    <td>
                      <div className="flex gap-1 justify-end">
                        <button onClick={() => openEdit(p)} className="p-1.5 rounded hover:bg-white/5 text-slate-400 hover:text-white transition-colors"><Pencil size={14} /></button>
                        <button onClick={() => setDeleting(p)} className="p-1.5 rounded hover:bg-red-500/10 text-slate-400 hover:text-red-400 transition-colors"><Trash2 size={14} /></button>
                      </div>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal open={modal} onClose={() => setModal(false)} title={editing ? 'Edit Player' : 'Add Player'} width="max-w-xl">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div className="col-span-2">
              <FormField label="Full Name" required>
                <input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required />
              </FormField>
            </div>
            <FormField label="Position" required>
              <select className="select" value={form.position} onChange={e => setForm({...form, position: e.target.value})}>
                {POSITIONS.map(p => <option key={p} value={p}>{p.charAt(0).toUpperCase() + p.slice(1)}</option>)}
              </select>
            </FormField>
            <FormField label="Team">
              <select className="select" value={form.team_id} onChange={e => setForm({...form, team_id: e.target.value})}>
                <option value="">No team</option>
                {teams?.map(t => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
            </FormField>
            <FormField label="Jersey Number">
              <input type="number" className="input" min="1" max="99" value={form.jersey_number} onChange={e => setForm({...form, jersey_number: e.target.value})} />
            </FormField>
            <FormField label="Nationality">
              <input className="input" value={form.nationality} onChange={e => setForm({...form, nationality: e.target.value})} />
            </FormField>
            <FormField label="Goals">
              <input type="number" className="input" min="0" value={form.goals} onChange={e => setForm({...form, goals: e.target.value})} />
            </FormField>
            <FormField label="Assists">
              <input type="number" className="input" min="0" value={form.assists} onChange={e => setForm({...form, assists: e.target.value})} />
            </FormField>
          </div>
          <div className="flex gap-3 justify-end pt-2">
            <button type="button" className="btn-secondary" onClick={() => setModal(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? 'Saving...' : editing ? 'Update' : 'Create Player'}
            </button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={!!deleting} onClose={() => setDeleting(null)}
        onConfirm={handleDelete} loading={destroying}
        title="Remove Player"
        message={`Remove "${deleting?.name}" from the system?`}
      />
    </div>
  )
}
