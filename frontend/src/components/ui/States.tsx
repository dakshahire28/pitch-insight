interface LoadingProps { message?: string }
export function Loading({ message }: LoadingProps) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: 60, gap: 16 }}>
      <div className="spinner" />
      <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>{message ?? 'Loading…'}</div>
    </div>
  )
}

interface ErrorProps { message: string }
export function ErrorState({ message }: ErrorProps) {
  return (
    <div style={{ padding: 40, textAlign: 'center' }}>
      <div style={{ color: '#f85149', fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Error</div>
      <div style={{ color: 'var(--text-secondary)', fontSize: 13 }}>{message}</div>
    </div>
  )
}

export function Empty({ message }: { message?: string }) {
  return (
    <div style={{ padding: 40, textAlign: 'center', color: 'var(--text-secondary)', fontSize: 13 }}>
      {message ?? 'No data available for the current filters.'}
    </div>
  )
}
