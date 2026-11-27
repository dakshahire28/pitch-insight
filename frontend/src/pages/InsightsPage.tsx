import { useState } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { Loading, Empty } from '../components/ui/States'
import type { InsightsResponse, InsightItem } from '../types/api'

const SEVERITY_COLORS: Record<string, string> = {
  highlight: '#facc15',
  positive: '#34d399',
  info: '#38bdf8',
  warning: '#fb923c',
}

const SEVERITY_BG: Record<string, string> = {
  highlight: 'rgba(250,204,21,0.06)',
  positive: 'rgba(52,211,153,0.06)',
  info: 'rgba(56,189,248,0.06)',
  warning: 'rgba(251,146,60,0.06)',
}

export function InsightsPage() {
  const { filters } = useFilters()
  const [minMins, setMinMins] = useState(450)

  const insights = useApi<InsightsResponse>(
    () => api.insights(filters, minMins),
    [minMins, JSON.stringify(filters)]
  )

  const data = insights.data

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Analytical Insights</h1>

      <div className="card" style={{ display: 'flex', alignItems: 'center', gap: 20, marginBottom: 20 }}>
        <div>
          <label style={{ color: 'var(--text-secondary)', fontSize: 11, display: 'block', marginBottom: 4 }}>Minimum Minutes: {minMins}</label>
          <input type="range" min={0} max={3000} step={90} value={minMins} onChange={e => setMinMins(Number(e.target.value))} style={{ width: 200, accentColor: 'var(--accent)' }} />
        </div>
        {data && (
          <div style={{ marginLeft: 'auto', fontSize: 12, color: 'var(--text-secondary)' }}>
            {data.insights.length} insights · {data.sample_size} players · {data.eligible_count} eligible
          </div>
        )}
      </div>

      {insights.loading && <Loading />}
      {!insights.loading && (!data || data.insights.length === 0) && <Empty message="No insights generated for current filters." />}

      {data && data.insights.length > 0 && (
        <div style={{ display: 'grid', gap: 14 }}>
          {data.insights.map((ins: InsightItem) => (
            <div
              key={ins.id}
              className={`card insight-${ins.severity}`}
              style={{ borderLeft: `4px solid ${SEVERITY_COLORS[ins.severity] || '#8b949e'}`, background: SEVERITY_BG[ins.severity] || 'var(--bg-surface)' }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
                <span className="badge" style={{ background: `${SEVERITY_COLORS[ins.severity]}22`, color: SEVERITY_COLORS[ins.severity] }}>{ins.category}</span>
                <span style={{ background: 'var(--bg-hover)', color: 'var(--text-primary)', padding: '2px 8px', borderRadius: 999, fontSize: 11, fontWeight: 700 }}>{ins.metric}</span>
              </div>
              <div style={{ fontSize: 15, fontWeight: 700, marginBottom: 6 }}>{ins.title}</div>
              <div style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{ins.observation}</div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 8, fontStyle: 'italic' }}>{ins.sample_context}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
