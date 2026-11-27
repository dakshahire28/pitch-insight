interface Props { label: string; value: string | number; sub?: string; accent?: string }

export function KpiCard({ label, value, sub, accent }: Props) {
  return (
    <div className="kpi-card" style={accent ? { borderLeftColor: accent } : {}}>
      <div style={{ color: 'var(--text-secondary)', fontSize: 11, fontWeight: 600, letterSpacing: '0.5px', textTransform: 'uppercase', marginBottom: 6 }}>{label}</div>
      <div style={{ fontSize: 24, fontWeight: 800, color: accent || 'var(--accent)', lineHeight: 1.1 }} className="font-tabular">{value}</div>
      {sub && <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>{sub}</div>}
    </div>
  )
}
