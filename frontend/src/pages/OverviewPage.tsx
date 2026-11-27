import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { KpiCard } from '../components/ui/KpiCard'
import { EChart } from '../components/charts/EChart'
import { Loading, ErrorState, Empty } from '../components/ui/States'
import { baseChartOpts, POS_COLOR, fmt, fmtK } from '../lib/theme'
import type { OverviewKpis, PlayerRow, SeasonTrend } from '../types/api'

export function OverviewPage() {
  const { filters } = useFilters()
  const kpis = useApi<OverviewKpis>(() => api.overviewKpis(filters), [JSON.stringify(filters)])
  const scorers = useApi<PlayerRow[]>(() => api.topScorers(filters, 10), [JSON.stringify(filters)])
  const assisters = useApi<PlayerRow[]>(() => api.topAssisters(filters, 10), [JSON.stringify(filters)])
  const trend = useApi<SeasonTrend[]>(() => api.seasonTrend(filters), [JSON.stringify(filters)])
  const posDist = useApi<any[]>(() => api.positionDistribution(filters), [JSON.stringify(filters)])

  if (kpis.loading) return <Loading />
  if (kpis.error) return <ErrorState message={kpis.error} />
  if (!kpis.data) return <Empty />

  const k = kpis.data

  const scorerChart = (): any => {
    const d = (scorers.data ?? []).slice().reverse()
    return {
      ...baseChartOpts(),
      grid: { left: 120, right: 32, top: 12, bottom: 24 },
      xAxis: { type: 'value', ...baseChartOpts().xAxis },
      yAxis: { ...baseChartOpts().yAxis, type: 'category', data: d.map(p => p.player_name), axisLabel: { color: '#8b949e', fontSize: 11 } },
      tooltip: { trigger: 'axis' },
      series: [{ type: 'bar', data: d.map(p => p.goals), itemStyle: { color: '#f43f5e', borderRadius: [0, 4, 4, 0] }, barWidth: 16 }],
    }
  }

  const assisterChart = (): any => {
    const d = (assisters.data ?? []).slice().reverse()
    return {
      ...baseChartOpts(),
      grid: { left: 120, right: 32, top: 12, bottom: 24 },
      xAxis: { type: 'value', ...baseChartOpts().xAxis },
      yAxis: { ...baseChartOpts().yAxis, type: 'category', data: d.map(p => p.player_name), axisLabel: { color: '#8b949e', fontSize: 11 } },
      tooltip: { trigger: 'axis' },
      series: [{ type: 'bar', data: d.map(p => p.assists), itemStyle: { color: '#38bdf8', borderRadius: [0, 4, 4, 0] }, barWidth: 16 }],
    }
  }

  const trendChart = (): any => {
    const d = trend.data ?? []
    return {
      ...baseChartOpts(),
      legend: { data: ['Goals', 'Assists', 'xG'], textStyle: { color: '#8b949e' }, top: 4 },
      xAxis: { type: 'category', data: d.map(t => t.season), ...baseChartOpts().xAxis },
      yAxis: { type: 'value', ...baseChartOpts().yAxis },
      tooltip: { trigger: 'axis' },
      series: [
        { name: 'Goals', type: 'line', data: d.map(t => t.goals), lineStyle: { width: 2.5, color: '#f43f5e' }, itemStyle: { color: '#f43f5e' }, smooth: true },
        { name: 'Assists', type: 'line', data: d.map(t => t.assists), lineStyle: { width: 2.5, color: '#38bdf8' }, itemStyle: { color: '#38bdf8' }, smooth: true },
        { name: 'xG', type: 'line', data: d.map(t => t.xg), lineStyle: { width: 2, color: '#facc15', type: 'dashed' as const }, itemStyle: { color: '#facc15' }, smooth: true },
      ],
    }
  }

  const posChart = (): any => {
    const d = posDist.data ?? []
    return {
      ...baseChartOpts(),
      tooltip: { trigger: 'item' },
      series: [{
        type: 'pie', radius: ['42%', '72%'], center: ['50%', '50%'],
        label: { color: '#e6edf3', fontSize: 12 },
        data: d.map(p => ({
          name: p.position, value: p.goals,
          itemStyle: { color: POS_COLOR[p.position as keyof typeof POS_COLOR] || '#8b949e' }
        })),
      }],
    }
  }

  return (
    <div>
      <h1 style={{ fontSize: 22, fontWeight: 800, marginBottom: 20 }}>Dashboard Overview</h1>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: 14, marginBottom: 24 }}>
        <KpiCard label="Players" value={k.total_players} />
        <KpiCard label="Total Goals" value={fmtK(k.total_goals)} />
        <KpiCard label="Total Assists" value={fmtK(k.total_assists)} />
        <KpiCard label="Total xG" value={fmt(k.total_xg, 1)} accent="#e4e4e7" />
        <KpiCard label="Avg Rating" value={fmt(k.avg_rating, 2)} accent="#d4d4d8" />
        <KpiCard label="Goals/Match" value={fmt(k.avg_goals_per_match, 2)} accent="#a1a1aa" />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginBottom: 16 }}>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8, color: 'var(--text-primary)' }}>Top 10 Scorers</div>
          {scorers.loading ? <Loading /> : <EChart option={scorerChart()} style={{ height: 300 }} />}
        </div>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8, color: 'var(--text-primary)' }}>Top 10 Assist Providers</div>
          {assisters.loading ? <Loading /> : <EChart option={assisterChart()} style={{ height: 300 }} />}
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 16 }}>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Season Trend</div>
          {trend.loading ? <Loading /> : <EChart option={trendChart()} />}
        </div>
        <div className="card">
          <div style={{ fontSize: 14, fontWeight: 700, marginBottom: 8 }}>Goals by Position</div>
          {posDist.loading ? <Loading /> : <EChart option={posChart()} />}
        </div>
      </div>
    </div>
  )
}
