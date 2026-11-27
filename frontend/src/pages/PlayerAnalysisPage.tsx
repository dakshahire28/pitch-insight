import { useState, useMemo } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { KpiCard } from '../components/ui/KpiCard'
import { EChart } from '../components/charts/EChart'
import { Loading, Empty } from '../components/ui/States'
import { baseChartOpts, POS_COLOR, fmt, posBadgeClass } from '../lib/theme'
import type { PlayerRow, PercentileResult } from '../types/api'

export function PlayerAnalysisPage() {
  const { filters } = useFilters()
  const [search, setSearch] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)

  const players = useApi<{ total: number; players: PlayerRow[] }>(() => api.players(filters, 500, 0), [JSON.stringify(filters)])
  const profile = useApi<PlayerRow & { seasons?: PlayerRow[] }>(() => selectedId ? api.playerProfile(selectedId, filters) : Promise.resolve(null as any), [selectedId, JSON.stringify(filters)])
  const percentiles = useApi<PercentileResult>(() => selectedId ? api.playerPercentiles(selectedId, 450, filters) : Promise.resolve(null as any), [selectedId, JSON.stringify(filters)])

  const filtered = useMemo(() => {
    if (!players.data?.players) return []
    if (!search) return players.data.players.slice(0, 30)
    return players.data.players.filter(p => p.player_name.toLowerCase().includes(search.toLowerCase()) || p.team.toLowerCase().includes(search.toLowerCase())).slice(0, 30)
  }, [players.data, search])

  const p = profile.data

  const radarChart = (): any => {
    if (!percentiles.data?.percentiles) return {}
    const entries = Object.entries(percentiles.data.percentiles)
    return {
      ...baseChartOpts(),
      radar: { indicator: entries.map(([, v]) => ({ name: v.label, max: 100 })), axisLine: { lineStyle: { color: 'rgba(48,54,61,0.8)' } }, splitLine: { lineStyle: { color: 'rgba(48,54,61,0.6)' } }, splitArea: { show: false }, axisName: { color: '#8b949e', fontSize: 10 } },
      series: [{ type: 'radar', data: [{ value: entries.map(([, v]) => v.percentile), name: p?.player_name ?? '', areaStyle: { color: 'rgba(56,189,248,0.18)' }, lineStyle: { color: '#38bdf8', width: 2 }, itemStyle: { color: '#38bdf8' } }] }],
      tooltip: { trigger: 'item' },
    }
  }

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Player Analysis</h1>
      <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr', gap: 20 }}>
        <div className="card" style={{ maxHeight: '80vh', overflowY: 'auto' }}>
          <input type="text" placeholder="Search players…" value={search} onChange={e => setSearch(e.target.value)} style={{ width: '100%', background: 'var(--bg-canvas)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 6, padding: '8px 10px', fontSize: 12, marginBottom: 10, outline: 'none' }} />
          {filtered.map(pl => (
            <div key={pl.player_id} onClick={() => setSelectedId(pl.player_id)} style={{ padding: '8px 10px', cursor: 'pointer', borderRadius: 6, marginBottom: 2, background: selectedId === pl.player_id ? 'var(--bg-hover)' : 'transparent', color: selectedId === pl.player_id ? 'var(--accent)' : 'var(--text-primary)' }}>
              <div style={{ fontSize: 13, fontWeight: 600 }}>{pl.player_name}</div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{pl.team} · <span className={posBadgeClass(pl.position)}>{pl.position}</span></div>
            </div>
          ))}
        </div>
        <div>
          {!selectedId && <Empty message="Select a player from the list" />}
          {selectedId && profile.loading && <Loading />}
          {selectedId && p && (
            <div>
              <div className="card" style={{ marginBottom: 16, display: 'flex', alignItems: 'center', gap: 20 }}>
                <div style={{ width: 56, height: 56, borderRadius: 12, background: POS_COLOR[p.position] || '#8b949e', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 24, fontWeight: 800, color: '#0d1117' }}>{p.player_name.charAt(0)}</div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontSize: 20, fontWeight: 800 }}>{p.player_name}</div>
                  <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{p.team} · <span className={posBadgeClass(p.position)}>{p.position}</span> · Age {p.age} · {p.nationality}</div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 2 }}>{p.season} · {p.matches_played} apps · {p.minutes_played?.toLocaleString()} mins</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: 32, fontWeight: 800, color: 'var(--accent)' }}>{fmt(p.rating, 2)}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>Rating</div>
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 12, marginBottom: 16 }}>
                <KpiCard label="Goals/90" value={fmt(p.goals_p90, 2)} sub={`${p.goals} total`} />
                <KpiCard label="Assists/90" value={fmt(p.assists_p90, 2)} sub={`${p.assists} total`} accent="#e4e4e7" />
                <KpiCard label="xG/90" value={fmt(p.xg_p90, 2)} sub={`G-xG: ${fmt(p.goals_minus_xg, 2)}`} accent="#d4d4d8" />
                <KpiCard label="Shot Conv." value={`${fmt(p.shot_conversion, 1)}%`} sub={`${p.shots_on_target}/${p.shots} SoT`} accent="#a1a1aa" />
                <KpiCard label="Pass Acc." value={`${fmt(p.pass_accuracy, 1)}%`} accent="#d4d4d8" />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                <div className="card">
                  <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Position Percentiles</div>
                  {percentiles.loading ? <Loading /> : percentiles.data?.percentiles ? (
                    <>
                      <EChart option={radarChart()} style={{ height: 300 }} />
                      <div style={{ fontSize: 11, color: 'var(--text-secondary)', textAlign: 'center' }}>vs {percentiles.data.peer_count} {percentiles.data.position} peers</div>
                    </>
                  ) : <Empty message="Not enough data" />}
                </div>
                <div className="card">
                  <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 12 }}>Percentile Breakdown</div>
                  {percentiles.data?.percentiles && Object.entries(percentiles.data.percentiles).map(([key, v]) => (
                    <div key={key} style={{ marginBottom: 10 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, marginBottom: 3 }}>
                        <span style={{ color: 'var(--text-secondary)' }}>{v.label}</span>
                        <span style={{ fontWeight: 700 }}>{fmt(v.percentile, 0)}%</span>
                      </div>
                      <div className="pct-bar-track"><div className="pct-bar-fill" style={{ width: `${v.percentile}%` }} /></div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 10, color: 'var(--text-secondary)', marginTop: 2 }}>
                        <span>Value: {fmt(v.value, 2)}</span><span>Avg: {fmt(v.peer_avg, 2)}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              {p.seasons && p.seasons.length > 1 && (
                <div className="card" style={{ marginTop: 16 }}>
                  <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Season Breakdown</div>
                  <table className="data-table">
                    <thead><tr>{['Season','Team','Apps','Mins','G','A','xG','xA','Rating'].map(h => <th key={h}>{h}</th>)}</tr></thead>
                    <tbody>
                      {(p.seasons as PlayerRow[]).map((s, i) => (
                        <tr key={i}><td>{s.season}</td><td>{s.team}</td><td>{s.matches_played}</td><td>{s.minutes_played}</td><td>{s.goals}</td><td>{s.assists}</td><td>{fmt(s.xg, 1)}</td><td>{fmt(s.xa, 1)}</td><td style={{ color: 'var(--accent)', fontWeight: 700 }}>{fmt(s.rating, 2)}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
