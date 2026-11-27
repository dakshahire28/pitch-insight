import React from 'react'
import { PageId } from './Layout'
import { useFilters } from '../../context/FilterContext'
import {
  LayoutDashboard, Users, GitCompare, Shield,
  Target, BarChart2, Lightbulb, Table2, RefreshCw, Download
} from 'lucide-react'
import { Logo } from '../ui/Logo'

const NAV: { id: PageId; label: string; icon: React.ReactNode }[] = [
  { id: 'overview',   label: 'Overview',              icon: <LayoutDashboard size={16}/> },
  { id: 'players',    label: 'Player Analysis',       icon: <Users size={16}/> },
  { id: 'comparison', label: 'Player Comparison',     icon: <GitCompare size={16}/> },
  { id: 'teams',      label: 'Team Analysis',         icon: <Shield size={16}/> },
  { id: 'positions',  label: 'Position Analysis',     icon: <Target size={16}/> },
  { id: 'analytics',  label: 'Performance Analytics', icon: <BarChart2 size={16}/> },
  { id: 'insights',   label: 'Analytical Insights',   icon: <Lightbulb size={16}/> },
  { id: 'explorer',   label: 'Data Explorer',         icon: <Table2 size={16}/> },
]

interface Props { activePage: PageId; onNavigate: (p: PageId) => void }

export function Sidebar({ activePage, onNavigate }: Props) {
  const { filters, options, setFilter, resetFilters } = useFilters()

  const multi = (key: keyof typeof filters, arr: string[] | undefined, opt: string[]) => {
    const sel: string[] = (filters[key] as string[] | undefined) || []
    return (
      <div>
        <label style={{ color: 'var(--text-secondary)', fontSize: 11, fontWeight: 600, letterSpacing: '0.6px', textTransform: 'uppercase', display: 'block', marginBottom: 6 }}>{key.replace(/_/g,' ')}</label>
        <select
          multiple
          value={sel}
          onChange={e => setFilter(key, Array.from(e.target.selectedOptions).map(o => o.value))}
          style={{
            width: '100%', background: 'var(--bg-canvas)', border: '1px solid var(--border)',
            color: 'var(--text-primary)', borderRadius: 6, padding: '4px 8px', fontSize: 12,
            maxHeight: opt.length > 6 ? 90 : undefined, overflowY: 'auto', outline: 'none'
          }}
        >
          {opt.map(o => <option key={o} value={o}>{o}</option>)}
        </select>
      </div>
    )
  }

  return (
    <aside style={{
      width: 240, minWidth: 240, background: 'var(--bg-surface)',
      borderRight: '1px solid var(--border)', display: 'flex',
      flexDirection: 'column', overflowY: 'auto', padding: '0 0 20px'
    }}>
      {/* Brand */}
      <div style={{ padding: '20px 16px 16px', borderBottom: '1px solid var(--border)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{
            width: 34, height: 34, borderRadius: 8, background: 'rgba(255, 255, 255, 0.08)',
            border: '1px solid rgba(255, 255, 255, 0.3)',
            display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, padding: 3
          }}>
            <Logo size={26} />
          </div>
          <div>
            <div style={{ fontWeight: 800, fontSize: 15, color: 'var(--text-primary)', letterSpacing: '-0.3px' }}>Pitch Insight</div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav style={{ padding: '12px 10px' }}>
        {NAV.map(n => (
          <button
            key={n.id}
            className={`nav-item${activePage === n.id ? ' active' : ''}`}
            style={{ width: '100%', border: 'none', background: 'none', textAlign: 'left', marginBottom: 2 }}
            onClick={() => onNavigate(n.id)}
          >
            {n.icon}
            <span>{n.label}</span>
          </button>
        ))}
      </nav>

      <div style={{ height: 1, background: 'var(--border)', margin: '4px 10px' }} />

      {/* Filters */}
      <div style={{ padding: '12px 14px', display: 'flex', flexDirection: 'column', gap: 12 }}>
        <div style={{ color: 'var(--accent)', fontSize: 11, fontWeight: 700, letterSpacing: '1px', textTransform: 'uppercase', display: 'flex', alignItems: 'center', gap: 6 }}>
          ⚡ Filters
        </div>

        {options && multi('seasons', options.seasons, options.seasons)}
        {options && multi('competitions', options.competitions, options.competitions)}
        {options && multi('teams', options.teams, options.teams)}
        {options && multi('positions', ['GK','DEF','MID','FWD'], ['GK','DEF','MID','FWD'])}

        {/* Min Minutes */}
        <div>
          <label style={{ color: 'var(--text-secondary)', fontSize: 11, fontWeight: 600, letterSpacing: '0.6px', textTransform: 'uppercase', display: 'block', marginBottom: 4 }}>
            Min Minutes: {filters.min_minutes ?? 0}
          </label>
          <input type="range" min={0} max={3420} step={90}
            value={filters.min_minutes ?? 0}
            onChange={e => setFilter('min_minutes', Number(e.target.value))}
            style={{ width: '100%', accentColor: 'var(--accent)' }}
          />
        </div>

        {/* Search */}
        <div>
          <input
            type="text"
            placeholder="Search player / team…"
            value={filters.search ?? ''}
            onChange={e => setFilter('search', e.target.value)}
            style={{
              width: '100%', background: 'var(--bg-canvas)', border: '1px solid var(--border)',
              color: 'var(--text-primary)', borderRadius: 6, padding: '6px 10px', fontSize: 12, outline: 'none'
            }}
          />
        </div>

        {/* Actions */}
        <div style={{ display: 'flex', gap: 8 }}>
          <button onClick={resetFilters} style={{
            flex: 1, background: 'var(--bg-hover)', border: '1px solid var(--border)',
            color: 'var(--text-secondary)', borderRadius: 6, padding: '6px 0', fontSize: 12, cursor: 'pointer',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 4
          }}>
            <RefreshCw size={12}/> Reset
          </button>
          <a href="/api/explorer/export" target="_blank" style={{
            flex: 1, background: 'rgba(255,255,255,0.08)', border: '1px solid var(--accent-dim)',
            color: 'var(--accent)', borderRadius: 6, padding: '6px 0', fontSize: 12, cursor: 'pointer',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 4, textDecoration: 'none'
          }}>
            <Download size={12}/> Export
          </a>
        </div>

        {/* Synthetic notice */}
        <div style={{
          background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)',
          borderRadius: 6, padding: '8px 10px', fontSize: 11, color: 'var(--text-secondary)', lineHeight: 1.5
        }}>
          ℹ️ All data is synthetic (seed=42). Not real football statistics.
        </div>
      </div>
    </aside>
  )
}
