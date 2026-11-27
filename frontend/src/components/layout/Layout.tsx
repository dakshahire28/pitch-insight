import React, { useState } from 'react'
import { Sidebar } from './Sidebar'
import { OverviewPage } from '../../pages/OverviewPage'
import { PlayerAnalysisPage } from '../../pages/PlayerAnalysisPage'
import { PlayerComparisonPage } from '../../pages/PlayerComparisonPage'
import { TeamAnalysisPage } from '../../pages/TeamAnalysisPage'
import { PositionAnalysisPage } from '../../pages/PositionAnalysisPage'
import { PerformanceAnalyticsPage } from '../../pages/PerformanceAnalyticsPage'
import { InsightsPage } from '../../pages/InsightsPage'
import { DataExplorerPage } from '../../pages/DataExplorerPage'

export type PageId = 'overview' | 'players' | 'comparison' | 'teams' | 'positions' | 'analytics' | 'insights' | 'explorer'

export function Layout() {
  const [page, setPage] = useState<PageId>('overview')

  const renderPage = () => {
    switch (page) {
      case 'overview':    return <OverviewPage />
      case 'players':     return <PlayerAnalysisPage />
      case 'comparison':  return <PlayerComparisonPage />
      case 'teams':       return <TeamAnalysisPage />
      case 'positions':   return <PositionAnalysisPage />
      case 'analytics':   return <PerformanceAnalyticsPage />
      case 'insights':    return <InsightsPage />
      case 'explorer':    return <DataExplorerPage />
    }
  }

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden', background: 'var(--bg-canvas)' }}>
      <Sidebar activePage={page} onNavigate={setPage} />
      <main style={{ flex: 1, overflowY: 'auto', padding: '24px 28px' }}>
        {renderPage()}
      </main>
    </div>
  )
}
