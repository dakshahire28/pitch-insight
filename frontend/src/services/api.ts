import {
  FilterParams, FilterOptions, OverviewKpis, PlayerRow, TeamRow,
  InsightsResponse, ScatterData, PositionAverage, BoxplotStat,
  PercentileResult, BestXIResult, SeasonTrend, CorrelationResult
} from '../types/api'

const BASE = '/api'

function buildQuery(params: FilterParams & Record<string, unknown>): string {
  const q = new URLSearchParams()
  const append = (key: string, val: unknown) => {
    if (Array.isArray(val)) val.forEach(v => q.append(key, String(v)))
    else if (val !== undefined && val !== null && val !== '' && val !== 0) q.append(key, String(val))
  }
  Object.entries(params).forEach(([k, v]) => append(k, v))
  const s = q.toString()
  return s ? `?${s}` : ''
}

async function get<T>(path: string, params: Record<string, unknown> = {}): Promise<T> {
  const qs = buildQuery(params as FilterParams & Record<string, unknown>)
  const res = await fetch(`${BASE}${path}${qs}`)
  if (!res.ok) throw new Error(`API ${path} → ${res.status}`)
  return res.json()
}

export const api = {
  filterOptions: (f: FilterParams = {}) => get<FilterOptions>('/filters/options', f as Record<string, unknown>),
  overviewKpis: (f: FilterParams = {}) => get<OverviewKpis>('/overview/kpis', f as Record<string, unknown>),
  topScorers: (f: FilterParams = {}, limit = 10) => get<PlayerRow[]>('/overview/top-scorers', { ...f, limit } as Record<string, unknown>),
  topAssisters: (f: FilterParams = {}, limit = 10) => get<PlayerRow[]>('/overview/top-assisters', { ...f, limit } as Record<string, unknown>),
  seasonTrend: (f: FilterParams = {}) => get<SeasonTrend[]>('/overview/season-trend', f as Record<string, unknown>),
  positionDistribution: (f: FilterParams = {}) => get<any[]>('/overview/position-distribution', f as Record<string, unknown>),
  insights: (f: FilterParams = {}, min_minutes = 450) => get<InsightsResponse>('/overview/insights', { ...f, min_minutes } as Record<string, unknown>),
  players: (f: FilterParams = {}, limit = 50, offset = 0) => get<{ total: number; players: PlayerRow[] }>('/players/', { ...f, limit, offset } as Record<string, unknown>),
  playerProfile: (id: number, f: FilterParams = {}) => get<PlayerRow & { seasons?: PlayerRow[] }>(`/players/profile/${id}`, f as Record<string, unknown>),
  comparePlayers: (ids: number[], f: FilterParams = {}) => get<PlayerRow[]>('/players/compare', { ...f, player_ids: ids } as Record<string, unknown>),
  playerPercentiles: (id: number, min_minutes = 450, f: FilterParams = {}) => get<PercentileResult>(`/players/percentiles/${id}`, { ...f, min_minutes } as Record<string, unknown>),
  bestXI: (f: FilterParams = {}, min_minutes = 900) => get<BestXIResult>('/players/best-xi', { ...f, min_minutes } as Record<string, unknown>),
  teams: (f: FilterParams = {}) => get<TeamRow[]>('/teams/', f as Record<string, unknown>),
  teamSquad: (team: string, f: FilterParams = {}) => get<PlayerRow[]>(`/teams/${encodeURIComponent(team)}/squad`, f as Record<string, unknown>),
  teamPositionBreakdown: (team: string, f: FilterParams = {}) => get<any[]>(`/teams/${encodeURIComponent(team)}/position-breakdown`, f as Record<string, unknown>),
  positionAverages: (f: FilterParams = {}) => get<PositionAverage[]>('/positions/averages', f as Record<string, unknown>),
  ratingBoxplot: (f: FilterParams = {}) => get<BoxplotStat[]>('/positions/rating-boxplot', f as Record<string, unknown>),
  positionTopPerformers: (f: FilterParams = {}) => get<Record<string, PlayerRow[]>>('/positions/top-performers', f as Record<string, unknown>),
  scatter: (x: string, y: string, f: FilterParams = {}, min_minutes = 0) => get<ScatterData>('/analytics/scatter', { ...f, x, y, min_minutes } as Record<string, unknown>),
  correlation: (f: FilterParams = {}, min_minutes = 0) => get<CorrelationResult>('/analytics/correlation', { ...f, min_minutes } as Record<string, unknown>),
  outliers: (metric: string, f: FilterParams = {}, min_minutes = 450) => get<any[]>('/analytics/outliers', { ...f, metric, min_minutes } as Record<string, unknown>),
  explorer: (f: FilterParams = {}, sort_by = 'rating', sort_asc = false, limit = 25, offset = 0) =>
    get<{ total: number; rows: any[]; columns: string[] }>('/explorer/', { ...f, sort_by, sort_asc, limit, offset } as Record<string, unknown>),
  exportUrl: (f: FilterParams = {}) => {
    const q = buildQuery(f as FilterParams & Record<string, unknown>)
    return `${BASE}/explorer/export${q}`
  },
  matchesSummary: (f: FilterParams = {}) => get<any>('/matches/summary', f as Record<string, unknown>),
}
