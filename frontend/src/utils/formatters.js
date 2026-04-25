export const formatDate = (iso) => {
  if (!iso) return '—'
  return new Date(iso).toLocaleDateString('en-GB', {
    day: '2-digit', month: 'short', year: 'numeric',
  })
}

export const formatDateTime = (iso) => {
  if (!iso) return '—'
  return new Date(iso).toLocaleString('en-GB', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

export const positionLabel = (pos) => ({
  goalkeeper: 'GK',
  defender:   'DEF',
  midfielder: 'MID',
  forward:    'FWD',
}[pos] ?? pos)

export const positionColor = (pos) => ({
  goalkeeper: 'badge-yellow',
  defender:   'badge-blue',
  midfielder: 'badge-green',
  forward:    'badge-red',
}[pos] ?? 'badge-gray')

export const statusColor = (status) => ({
  scheduled:  'badge-blue',
  live:       'badge-green',
  completed:  'badge-gray',
  postponed:  'badge-yellow',
  cancelled:  'badge-red',
}[status] ?? 'badge-gray')

export const roleColor = (role) => ({
  admin:   'badge-red',
  manager: 'badge-yellow',
  viewer:  'badge-blue',
}[role] ?? 'badge-gray')
