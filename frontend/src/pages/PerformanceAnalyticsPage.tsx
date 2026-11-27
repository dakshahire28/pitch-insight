import { useState } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { EChart } from '../components/charts/EChart'
import { Loading } from '../components/ui/States'
import { baseChartOpts, POS_COLOR, fmt } from '../lib/theme'
import type { ScatterData, CorrelationResult } from '../types/api'

const METRIC_OPTIONS = [
  { value: 'goals_p90', label: 'Goals/90' },
  { value: 'assists_p90', label: 'Assists/90' },
  { value: 'xg_p90', label: 'xG/90' },
  { value: 'xa_p90', label: 'xA/90' },
  { value: 'shots_p90', label: 'Shots/90' },
  { value: 'shot_conversion', label: 'Shot Conversion %' },
  { value: 'pass_accuracy', label: 'Pass Accuracy %' },
  { value: 'key_passes_p90', label: 'Key Passes/90' },
  { value: 'progressive_passes_p90', label: 'Prog Passes/90' },
  { value: 'defensive_actions_p90', label: 'Def Actions/90' },
  { value: 'tackles_p90', label: 'Tackles/90' },
  { value: 'interceptions_p90', label: 'Interceptions/90' },
  { value: 'aerial_success_rate', label: 'Aerial Win %' },
  { value: 'rating', label: 'Rating' },
  { value: 'age', label: 'Age' },
  { value: 'minutes_played', label: 'Minutes' },
]

export function PerformanceAnalyticsPage() {
  const { filters } = useFilters()
  const [xMetric, setXMetric] = useState('xg_p90')
  const [yMetric, setYMetric] = useState('goals_p90')
  const [minMins, setMinMins] = useState(450)

  const scatter = useApi<ScatterData>(
    () => api.scatter(xMetric, yMetric, filters, minMins),
    [xMetric, yMetric, minMins, JSON.stringify(filters)]
  )

  const corr = useApi<CorrelationResult>(
    () => api.correlation(filters, minMins),
    [minMins, JSON.stringify(filters)]
  )

  const outliers = useApi<any[]>(
    () => api.outliers(yMetric, filters, minMins),
    [yMetric, minMins, JSON.stringify(filters)]
  )

  const scatterChart = (): any => {
    const sd = scatter.data
    if (!sd) return {}
    const xLabel = METRIC_OPTIONS.find(m => m.value === xMetric)?.label ?? xMetric
    const yLabel = METRIC_OPTIONS.find(m => m.value === yMetric)?.label ?? yMetric
    const series: any[] = [{
      type: 'scatter',
      symbolSize: 8,
      data: sd.data.map(p => [p[xMetric as keyof typeof p], p[yMetric as keyof typeof p], p.player_name, p.position, p.team]),
      itemStyle: { color: (p: any) => POS_COLOR[p.data[3]] || '#8b949e' },
    }]
    if (sd.regression?.line?.length === 2) {
      series.push({
        type: 'line',
        data: sd.regression.line,
        lineStyle: { color: 'rgba(255,255,255,0.4)', type: 'dashed', width: 1.5 },
        symbol: 'none',
        silent: true,
      })
    }
    return {
      ...baseChartOpts(),
      xAxis: { type: 'value', name: xLabel, ...baseChartOpts().xAxis },
      yAxis: { type: 'value', name: yLabel, ...baseChartOpts().yAxis },
      tooltip: { trigger: 'item', formatter: (p: any) => `${p.data[2]}<br/>${p.data[4]}<br/>${xLabel}: ${fmt(p.data[0], 2)}<br/>${yLabel}: ${fmt(p.data[1], 2)}` },
      series,
    }
  }

  const heatmapChart = (): any => {
    const c = corr.data
    if (!c || !c.matrix.length) return {}
    const labels = c.columns.map(col => METRIC_OPTIONS.find(m => m.value === col)?.label ?? col)
    return {
      ...baseChartOpts(),
      grid: { left: 110, right: 20, top: 12, bottom: 95 },
      xAxis: { ...baseChartOpts().xAxis, type: 'category', data: labels, axisLabel: { color: '#8b949e', fontSize: 9, rotate: 45 } },
      yAxis: { ...baseChartOpts().yAxis, type: 'category', data: labels, axisLabel: { color: '#8b949e', fontSize: 9 } },
      visualMap: { min: -1, max: 1, calculable: true, orient: 'horizontal', left: 'center', bottom: 0, inRange: { color: ['#f43f5e', '#18181b', '#38bdf8'] }, textStyle: { color: '#a1a1aa' } },
      tooltip: { formatter: (p: any) => `${labels[p.data[0]]} × ${labels[p.data[1]]}<br/>r = ${p.data[2]}` },
      series: [{ type: 'heatmap', data: c.matrix, label: { show: c.columns.length <= 8, color: '#e6edf3', fontSize: 9 } }],
    }
  }

  const selStyle: React.CSSProperties = { background: 'var(--bg-canvas)', border: '1px solid var(--border)', color: 'var(--text-primary)', borderRadius: 6, padding: '6px 10px', fontSize: 12, outline: 'none' }

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Performance Analytics</h1>

      <div className="card" style={{ display: 'flex', gap: 16, alignItems: 'center', marginBottom: 16, flexWrap: 'wrap' }}>
        <div>
          <label style={{ color: 'var(--text-secondary)', fontSize: 11, display: 'block', marginBottom: 3 }}>X Axis</label>
          <select value={xMetric} onChange={e => setXMetric(e.target.value)} style={selStyle}>
            {METRIC_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
          </select>
        </div>
        <div>
          <label style={{ color: 'var(--text-secondary)', fontSize: 11, display: 'block', marginBottom: 3 }}>Y Axis</label>
          <select value={yMetric} onChange={e => setYMetric(e.target.value)} style={selStyle}>
            {METRIC_OPTIONS.map(m => <option key={m.value} value={m.value}>{m.label}</option>)}
          </select>
        </div>
        <div>
          <label style={{ color: 'var(--text-secondary)', fontSize: 11, display: 'block', marginBottom: 3 }}>Min Minutes: {minMins}</label>
          <input type="range" min={0} max={3000} step={90} value={minMins} onChange={e => setMinMins(Number(e.target.value))} style={{ accentColor: 'var(--accent)' }} />
        </div>
        {scatter.data?.regression && (
          <div style={{ marginLeft: 'auto', textAlign: 'right', fontSize: 12, color: 'var(--text-secondary)' }}>
            <div>n = {scatter.data.regression.n} · r = <strong style={{ color: 'var(--accent)' }}>{fmt(scatter.data.regression.r, 3)}</strong> · R² = {fmt(scatter.data.regression.r2, 3)}</div>
          </div>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Scatter Plot & OLS Trendline</div>
          {scatter.loading ? <Loading /> : <EChart option={scatterChart()} style={{ height: 380 }} />}
        </div>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Correlation Heatmap</div>
          {corr.loading ? <Loading /> : <EChart option={heatmapChart()} style={{ height: 380 }} />}
        </div>
      </div>

      {outliers.data && outliers.data.length > 0 && (
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Statistical Outliers ({METRIC_OPTIONS.find(m => m.value === yMetric)?.label})</div>
          <table className="data-table">
            <thead><tr>{['Player', 'Team', 'Pos', 'Mins', 'Value', 'Z-Score', 'Dir'].map(h => <th key={h}>{h}</th>)}</tr></thead>
            <tbody>
              {outliers.data.map((o: any) => (
                <tr key={o.player_id}>
                  <td style={{ fontWeight: 600 }}>{o.player_name}</td>
                  <td>{o.team}</td>
                  <td><span className={`badge badge-${o.position.toLowerCase()}`}>{o.position}</span></td>
                  <td>{o.minutes_played?.toLocaleString()}</td>
                  <td style={{ fontWeight: 700 }}>{fmt(o.value, 2)}</td>
                  <td style={{ color: Math.abs(o.z_score) > 2.5 ? '#f87171' : '#fb923c', fontWeight: 600 }}>{fmt(o.z_score, 2)}</td>
                  <td><span style={{ color: o.direction === 'High' ? '#34d399' : '#f87171' }}>{o.direction}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
