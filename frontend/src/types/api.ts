// Shared API types

export interface FilterParams {
  seasons?: string[]
  competitions?: string[]
  teams?: string[]
  positions?: string[]
  players?: string[]
  nationalities?: string[]
  min_minutes?: number
  min_age?: number
  max_age?: number
  search?: string
}

export interface FilterOptions {
  seasons: string[]
  competitions: string[]
  teams: string[]
  positions: string[]
  nationalities: string[]
  players: string[]
  age_bounds: [number, number]
  max_minutes: number
}

export interface OverviewKpis {
  total_players: number
  total_teams: number
  total_matches: number
  total_goals: number
  total_assists: number
  total_minutes: number
  avg_rating: number
  avg_goals_per_match: number
  total_xg: number
  top_scorer: { player_name: string; team: string; goals: number } | null
  top_assister: { player_name: string; team: string; assists: number } | null
}

export interface PlayerRow {
  player_id: number
  player_name: string
  team: string
  team_id: string
  competition: string
  season: string
  position: 'GK' | 'DEF' | 'MID' | 'FWD'
  age: number
  nationality: string
  matches_played: number
  starts: number
  minutes_played: number
  goals: number
  assists: number
  goal_contributions: number
  shots: number
  shots_on_target: number
  xg: number
  xa: number
  passes_completed: number
  passes_attempted: number
  key_passes: number
  progressive_passes: number
  tackles: number
  tackles_won: number
  interceptions: number
  recoveries: number
  blocks: number
  clearances: number
  aerial_duels: number
  aerial_duels_won: number
  saves: number
  shots_faced: number
  clean_sheets: number
  goals_conceded: number
  yellow_cards: number
  red_cards: number
  rating: number
  goals_p90: number
  assists_p90: number
  goal_contributions_p90: number
  shots_p90: number
  xg_p90: number
  xa_p90: number
  key_passes_p90: number
  progressive_passes_p90: number
  defensive_actions_p90: number
  tackles_p90: number
  interceptions_p90: number
  shooting_accuracy: number
  shot_conversion: number
  goals_minus_xg: number
  pass_accuracy: number
  tackle_success_rate: number
  aerial_success_rate: number
  save_percentage: number
  goals_conceded_p90: number
  seasons_count?: number
}

export interface TeamRow {
  team_id: string
  team: string
  competition: string
  matches_played: number
  wins: number
  draws: number
  losses: number
  points: number
  goals_scored: number
  goals_conceded: number
  goal_difference: number
  clean_sheets: number
  xg_for: number
  xg_against: number
  possession_avg: number
  win_pct: number
  goals_per_match: number
  goals_conceded_per_match: number
  xg_diff: number
  attack_efficiency: number
  defensive_overperformance: number
  squad_players?: number
  avg_rating?: number
  pass_accuracy?: number
}

export interface InsightItem {
  id: string
  category: string
  severity: 'highlight' | 'positive' | 'info' | 'warning'
  title: string
  metric: string
  observation: string
  sample_context: string
}

export interface InsightsResponse {
  min_minutes: number
  sample_size: number
  eligible_count: number
  insights: InsightItem[]
}

export interface ScatterData {
  data: PlayerRow[]
  regression: {
    n: number
    slope: number
    intercept: number
    r: number
    r2: number
    line: [[number, number], [number, number]]
  }
  x_col: string
  y_col: string
}

export interface PositionAverage {
  position: string
  player_count: number
  goals: number
  assists: number
  goals_p90: number
  assists_p90: number
  shots_p90: number
  xg_p90: number
  shot_conversion: number
  pass_accuracy: number
  key_passes_p90: number
  progressive_passes_p90: number
  tackles_p90: number
  interceptions_p90: number
  defensive_actions_p90: number
  aerial_success_rate: number
  saves_p90: number
  save_percentage: number
  rating: number
}

export interface BoxplotStat {
  group: string
  count: number
  mean: number
  stats: [number, number, number, number, number]
}

export interface PercentileResult {
  eligible: boolean
  min_minutes_threshold: number
  position: string
  peer_count: number
  percentiles: Record<string, {
    label: string
    value: number
    percentile: number
    peer_avg: number
  }>
}

export interface BestXIResult {
  formation: string
  players: {
    player_id: number
    player_name: string
    team: string
    position: string
    rating: number
    goals: number
    assists: number
    minutes_played: number
    clean_sheets: number
  }[]
  missing: string[]
  min_minutes: number
  fallback_used: boolean
}

export interface SeasonTrend {
  season: string
  goals: number
  assists: number
  xg: number
  xa: number
  players: number
  avg_rating: number
}

export interface CorrelationResult {
  columns: string[]
  matrix: [number, number, number][]
  n: number
}
