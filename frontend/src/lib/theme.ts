// Shared design tokens and helpers (Black & White Football Theme)

export const POS_COLOR: Record<string, string> = {
  FWD: '#f43f5e',
  MID: '#38bdf8',
  DEF: '#34d399',
  GK:  '#facc15',
}

export const CHART_PALETTE = ['#38bdf8','#f43f5e','#facc15','#34d399','#a78bfa','#fb923c','#2dd4bf','#f472b6']

export const CHART_BG   = 'transparent'
export const GRID_COLOR = 'rgba(63,63,70,0.65)'
export const TEXT_COLOR = '#a1a1aa'
export const TEXT_LIGHT = '#fafafa'
export const ACCENT     = '#ffffff'

/** Base ECharts theme options injected into every chart */
export function baseChartOpts() {
  return {
    backgroundColor: CHART_BG,
    textStyle: { color: TEXT_LIGHT, fontFamily: "'Inter', system-ui, sans-serif" },
    grid: { left: 56, right: 20, top: 48, bottom: 40, containLabel: true },
    xAxis: { axisLine: { lineStyle: { color: GRID_COLOR } }, splitLine: { lineStyle: { color: GRID_COLOR, type: 'dashed' as const } }, axisLabel: { color: TEXT_COLOR } },
    yAxis: { axisLine: { lineStyle: { color: GRID_COLOR } }, splitLine: { lineStyle: { color: GRID_COLOR, type: 'dashed' as const } }, axisLabel: { color: TEXT_COLOR } },
  }
}

export function posBadgeClass(pos: string) {
  return `badge badge-${pos.toLowerCase()}`
}

export function fmt(n: number | undefined | null, decimals = 0) {
  if (n === undefined || n === null || isNaN(n)) return '—'
  return n.toFixed(decimals)
}

export function fmtK(n: number) {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(1) + 'K'
  return String(n)
}
