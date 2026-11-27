import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { EChart } from '../components/charts/EChart'
import { Loading, Empty } from '../components/ui/States'
import { baseChartOpts, POS_COLOR, fmt, posBadgeClass } from '../lib/theme'
import type { PositionAverage, BoxplotStat, PlayerRow } from '../types/api'

export function PositionAnalysisPage() {
  const { filters } = useFilters()
  const averages = useApi<PositionAverage[]>(() => api.positionAverages(filters), [JSON.stringify(filters)])
  const boxplot = useApi<BoxplotStat[]>(() => api.ratingBoxplot(filters), [JSON.stringify(filters)])
  const topPerf = useApi<Record<string, PlayerRow[]>>(() => api.positionTopPerformers(filters), [JSON.stringify(filters)])

  const avgs = averages.data ?? []
  const posOrder = ['GK', 'DEF', 'MID', 'FWD']

  const avgChart = (): any => {
    const metrics = [
      { key: 'goals_p90', label: 'Goals/90' },
      { key: 'assists_p90', label: 'Assists/90' },
      { key: 'tackles_p90', label: 'Tackles/90' },
      { key: 'key_passes_p90', label: 'Key Passes/90' },
    ]
    return {
      ...baseChartOpts(),
      legend: { data: posOrder, textStyle: { color: '#8b949e' }, top: 4 },
      xAxis: { type: 'category', data: metrics.map(m => m.label), ...baseChartOpts().xAxis },
      yAxis: { type: 'value', ...baseChartOpts().yAxis },
      tooltip: { trigger: 'axis' },
      series: posOrder.map(pos => ({
        name: pos,
        type: 'bar',
        data: metrics.map(m => {
          const row = avgs.find(a => a.position === pos)
          return row ? (row as any)[m.key] ?? 0 : 0
        }),
        itemStyle: { color: POS_COLOR[pos], borderRadius: [4, 4, 0, 0] },
      })),
    }
  }

  const boxChart = (): any => {
    const bp = boxplot.data ?? []
    return {
      ...baseChartOpts(),
      xAxis: { type: 'category', data: bp.map(b => b.group), ...baseChartOpts().xAxis },
      yAxis: { type: 'value', name: 'Rating', min: 4, max: 10, ...baseChartOpts().yAxis },
      tooltip: { trigger: 'item' },
      series: [{
        type: 'boxplot',
        data: bp.map(b => ({
          value: b.stats,
          itemStyle: { color: 'transparent', borderColor: POS_COLOR[b.group] || '#8b949e', borderWidth: 2 },
        })),
      }],
    }
  }

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Position Analysis</h1>

      {averages.loading && <Loading />}
      {!averages.loading && avgs.length === 0 && <Empty />}

      {avgs.length > 0 && (
        <>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
            <div className="card">
              <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Position Averages (Per 90)</div>
              <EChart option={avgChart()} />
            </div>
            <div className="card">
              <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Rating Distribution by Position</div>
              {boxplot.loading ? <Loading /> : <EChart option={boxChart()} />}
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 14, marginBottom: 16 }}>
            {avgs.map(a => (
              <div key={a.position} className="card" style={{ borderLeft: `4px solid ${POS_COLOR[a.position] || '#8b949e'}` }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                  <span className={posBadgeClass(a.position)}>{a.position}</span>
                  <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{a.player_count} players</span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6, fontSize: 12 }}>
                  <div><span style={{ color: 'var(--text-secondary)' }}>Avg Rating:</span> <strong>{fmt(a.rating, 2)}</strong></div>
                  <div><span style={{ color: 'var(--text-secondary)' }}>Goals/90:</span> <strong>{fmt(a.goals_p90, 2)}</strong></div>
                  <div><span style={{ color: 'var(--text-secondary)' }}>Pass Acc:</span> <strong>{fmt(a.pass_accuracy, 1)}%</strong></div>
                  <div><span style={{ color: 'var(--text-secondary)' }}>Def/90:</span> <strong>{fmt(a.defensive_actions_p90, 2)}</strong></div>
                </div>
              </div>
            ))}
          </div>

          {topPerf.data && posOrder.map(pos => {
            const players = topPerf.data?.[pos] ?? []
            if (players.length === 0) return null
            const metricLabel = pos === 'GK' ? 'Save %' : pos === 'DEF' ? 'Def Acts/90' : pos === 'MID' ? 'G+A/90' : 'Goals/90'
            const metricKey = pos === 'GK' ? 'save_percentage' : pos === 'DEF' ? 'defensive_actions_p90' : pos === 'MID' ? 'goal_contributions_p90' : 'goals_p90'
            return (
              <div key={pos} className="card" style={{ marginBottom: 12 }}>
                <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span className={posBadgeClass(pos)}>{pos}</span> Top Performers
                </div>
                <table className="data-table">
                  <thead><tr>{['Player', 'Team', 'G', 'A', 'Mins', 'Rating', metricLabel].map(h => <th key={h}>{h}</th>)}</tr></thead>
                  <tbody>
                    {players.map((p: any) => (
                      <tr key={p.player_id}>
                        <td style={{ fontWeight: 600 }}>{p.player_name}</td>
                        <td>{p.team}</td>
                        <td>{p.goals}</td>
                        <td>{p.assists}</td>
                        <td>{p.minutes_played?.toLocaleString()}</td>
                        <td style={{ color: 'var(--accent)', fontWeight: 700 }}>{fmt(p.rating, 2)}</td>
                        <td style={{ fontWeight: 700 }}>{fmt(p[metricKey], 2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )
          })}
        </>
      )}
    </div>
  )
}
