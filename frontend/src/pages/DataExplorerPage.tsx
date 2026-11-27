import { useState } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { Loading } from '../components/ui/States'
import { fmt, posBadgeClass } from '../lib/theme'

const DISPLAY_COLS = [
  'player_name', 'team', 'position', 'age', 'nationality', 'matches_played',
  'minutes_played', 'goals', 'assists', 'xg', 'xa', 'goals_p90', 'assists_p90',
  'shot_conversion', 'pass_accuracy', 'defensive_actions_p90', 'rating'
]

const COL_LABELS: Record<string, string> = {
  player_name: 'Player', team: 'Team', position: 'Pos', age: 'Age', nationality: 'Nat',
  matches_played: 'Apps', minutes_played: 'Mins', goals: 'G', assists: 'A',
  xg: 'xG', xa: 'xA', goals_p90: 'G/90', assists_p90: 'A/90',
  shot_conversion: 'Shot%', pass_accuracy: 'Pass%', defensive_actions_p90: 'Def/90', rating: 'Rat',
}

export function DataExplorerPage() {
  const { filters } = useFilters()
  const [sortBy, setSortBy] = useState('rating')
  const [sortAsc, setSortAsc] = useState(false)
  const [page, setPage] = useState(0)
  const [search, setSearch] = useState('')
  const limit = 25

  const explorerFilters = { ...filters, search: search || filters.search }

  const data = useApi<{ total: number; rows: any[]; columns: string[] }>(
    () => api.explorer(explorerFilters, sortBy, sortAsc, limit, page * limit),
    [sortBy, sortAsc, page, search, JSON.stringify(filters)]
  )

  const handleSort = (col: string) => {
    if (sortBy === col) setSortAsc(!sortAsc)
    else { setSortBy(col); setSortAsc(false) }
    setPage(0)
  }

  const total = data.data?.total ?? 0
  const totalPages = Math.ceil(total / limit)

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Data Explorer</h1>

      <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 16, marginBottom: 16, flexWrap: 'wrap' }}>
        <input
          type="text"
          placeholder="Search players, teams…"
          value={search}
          onChange={e => { setSearch(e.target.value); setPage(0) }}
          style={{ flex: 1, minWidth: 200, background: 'var(--bg-canvas)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 6, padding: '8px 12px', fontSize: 12, outline: 'none' }}
        />
        <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{total} records</div>
        <a
          href={api.exportUrl(filters)}
          target="_blank"
          rel="noopener noreferrer"
          style={{ background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.28)', color: 'var(--accent)', borderRadius: 6, padding: '7px 14px', fontSize: 12, textDecoration: 'none', fontWeight: 600 }}
        >
          ↓ Export CSV
        </a>
      </div>

      {data.loading && <Loading />}

      {!data.loading && data.data && (
        <div className="card" style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                {DISPLAY_COLS.map(col => (
                  <th
                    key={col}
                    onClick={() => handleSort(col)}
                    style={{ color: sortBy === col ? 'var(--accent)' : undefined, cursor: 'pointer' }}
                  >
                    {COL_LABELS[col] ?? col}
                    {sortBy === col && (sortAsc ? ' ↑' : ' ↓')}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {data.data.rows.length === 0 && (
                <tr><td colSpan={DISPLAY_COLS.length} style={{ textAlign: 'center', padding: 24, color: 'var(--text-secondary)' }}>No data</td></tr>
              )}
              {data.data.rows.map((row: any, i: number) => (
                <tr key={i}>
                  {DISPLAY_COLS.map(col => {
                    const v = row[col]
                    if (col === 'position') return <td key={col}><span className={posBadgeClass(v)}>{v}</span></td>
                    if (col === 'player_name') return <td key={col} style={{ fontWeight: 600, whiteSpace: 'nowrap' }}>{v}</td>
                    if (col === 'rating') return <td key={col} style={{ color: 'var(--accent)', fontWeight: 700 }}>{fmt(v, 2)}</td>
                    if (col === 'minutes_played') return <td key={col} className="font-tabular">{v?.toLocaleString?.() ?? v}</td>
                    if (typeof v === 'number') return <td key={col} className="font-tabular">{fmt(v, col.includes('p90') || col.includes('accuracy') || col.includes('conversion') || col === 'xg' || col === 'xa' ? 2 : 0)}</td>
                    return <td key={col}>{v}</td>
                  })}
                </tr>
              ))}
            </tbody>
          </table>

          {totalPages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'center', gap: 8, marginTop: 16, alignItems: 'center' }}>
              <button
                onClick={() => setPage(Math.max(0, page - 1))}
                disabled={page === 0}
                style={{ background: 'var(--bg-hover)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 6, padding: '5px 12px', fontSize: 12, cursor: page === 0 ? 'default' : 'pointer', opacity: page === 0 ? 0.4 : 1 }}
              >
                ← Prev
              </button>
              <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Page {page + 1} of {totalPages}</span>
              <button
                onClick={() => setPage(Math.min(totalPages - 1, page + 1))}
                disabled={page >= totalPages - 1}
                style={{ background: 'var(--bg-hover)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 6, padding: '5px 12px', fontSize: 12, cursor: page >= totalPages - 1 ? 'default' : 'pointer', opacity: page >= totalPages - 1 ? 0.4 : 1 }}
              >
                Next →
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
