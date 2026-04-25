import { useState } from 'react'
import { Plus, Pencil, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import { teamsAPI } from '../services/api'
import { useFetch, useMutation } from '../hooks/useFetch'
import { useAuth } from '../store/AuthContext'
import {
  PageHeader, LoadingSpinner, EmptyState, ErrorBanner,
  Modal, ConfirmDialog, FormField,
} from '../components/ui/index'
import { formatDate } from '../utils/formatters'

const EMPTY_FORM = { name: '', short_name: '', coach: '', stadium: '', founded_year: '', description: '' }

export default function TeamsPage() {
  const { canEdit } = useAuth()
  const { data: teams, loading, error, refetch } = useFetch(() => teamsAPI.list())

  const [modal, setModal]     = useState(false)
  const [editing, setEditing] = useState(null)
  const [deleting, setDeleting] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)

  const { mutate: save, loading: saving }     = useMutation((d) => editing ? teamsAPI.update(editing.id, d) : teamsAPI.create(d))
  const { mutate: destroy, loading: destroying } = useMutation((id) => teamsAPI.delete(id))

  const openCreate = () => { setEditing(null); setForm(EMPTY_FORM); setModal(true) }
  const openEdit   = (t)  => { setEditing(t);  setForm({ name: t.name, short_name: t.short_name, coach: t.coach, stadium: t.stadium, founded_year: t.founded_year || '', description: t.description || '' }); setModal(true) }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const payload = { ...form, founded_year: form.founded_year ? Number(form.founded_year) : null }
      await save(payload)
      toast.success(editing ? 'Team updated' : 'Team created')
      setModal(false)
      refetch()
    } catch (err) {
      toast.error(err.message)
    }
  }

  const handleDelete = async () => {
    try {
      await destroy(deleting.id)
      toast.success('Team deleted')
      setDeleting(null)
      refetch()
    } catch (err) {
      toast.error(err.message)
    }
  }

  if (loading) return <LoadingSpinner />
  if (error)   return <ErrorBanner message={error} />

  return (
    <div>
      <PageHeader
        title="Teams"
        subtitle={`${teams?.length ?? 0} clubs registered`}
        action={canEdit && (
          <button className="btn-primary flex items-center gap-2" onClick={openCreate}>
            <Plus size={15} /> Add Team
          </button>
        )}
      />

      {!teams?.length ? (
        <EmptyState message="No teams yet" action={canEdit && <button className="btn-primary" onClick={openCreate}>Add first team</button>} />
      ) : (
        <div className="card p-0 overflow-hidden">
          <table className="table-base">
            <thead>
              <tr>
                <th>Club</th><th>Coach</th><th>Stadium</th>
                <th>Founded</th><th>Created</th>
                {canEdit && <th />}
              </tr>
            </thead>
            <tbody>
              {teams.map((t) => (
                <tr key={t.id}>
                  <td>
                    <div>
                      <p className="font-semibold text-white">{t.name}</p>
                      <p className="text-xs text-slate-500">{t.short_name}</p>
                    </div>
                  </td>
                  <td>{t.coach}</td>
                  <td>{t.stadium}</td>
                  <td className="text-slate-400">{t.founded_year || '—'}</td>
                  <td className="text-slate-500">{formatDate(t.created_at)}</td>
                  {canEdit && (
                    <td>
                      <div className="flex items-center gap-1 justify-end">
                        <button onClick={() => openEdit(t)}
                          className="p-1.5 rounded hover:bg-white/5 text-slate-400 hover:text-white transition-colors">
                          <Pencil size={14} />
                        </button>
                        <button onClick={() => setDeleting(t)}
                          className="p-1.5 rounded hover:bg-red-500/10 text-slate-400 hover:text-red-400 transition-colors">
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

      {/* Create / Edit modal */}
      <Modal open={modal} onClose={() => setModal(false)} title={editing ? 'Edit Team' : 'Add Team'}>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <FormField label="Club Name" required>
              <input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required />
            </FormField>
            <FormField label="Short Name" required>
              <input className="input" maxLength={10} value={form.short_name} onChange={e => setForm({...form, short_name: e.target.value.toUpperCase()})} required />
            </FormField>
          </div>
          <FormField label="Head Coach" required>
            <input className="input" value={form.coach} onChange={e => setForm({...form, coach: e.target.value})} required />
          </FormField>
          <FormField label="Stadium" required>
            <input className="input" value={form.stadium} onChange={e => setForm({...form, stadium: e.target.value})} required />
          </FormField>
          <FormField label="Founded Year">
            <input type="number" className="input" min="1800" max="2024" value={form.founded_year} onChange={e => setForm({...form, founded_year: e.target.value})} />
          </FormField>
          <FormField label="Description">
            <textarea className="input resize-none h-20" value={form.description} onChange={e => setForm({...form, description: e.target.value})} />
          </FormField>
          <div className="flex gap-3 justify-end pt-2">
            <button type="button" className="btn-secondary" onClick={() => setModal(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={saving}>
              {saving ? 'Saving...' : editing ? 'Update Team' : 'Create Team'}
            </button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={!!deleting}
        onClose={() => setDeleting(null)}
        onConfirm={handleDelete}
        loading={destroying}
        title="Delete Team"
        message={`Are you sure you want to delete "${deleting?.name}"? This will also remove all associated players and matches.`}
      />
    </div>
  )
}
