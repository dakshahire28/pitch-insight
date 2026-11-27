import { FilterParams } from '../types/api'
import React, { createContext, useContext, useState, useCallback, ReactNode, useEffect } from 'react'
import { api } from '../services/api'
import { FilterOptions } from '../types/api'

interface FilterContextValue {
  filters: FilterParams
  options: FilterOptions | null
  setFilter: (key: keyof FilterParams, value: unknown) => void
  resetFilters: () => void
  loadingOptions: boolean
}

const DEFAULT_OPTIONS: FilterOptions = {
  seasons: [], competitions: [], teams: [], positions: [],
  nationalities: [], players: [], age_bounds: [18, 36], max_minutes: 3420
}

const FilterContext = createContext<FilterContextValue>({
  filters: {}, options: DEFAULT_OPTIONS,
  setFilter: () => {}, resetFilters: () => {}, loadingOptions: false
})

export function FilterProvider({ children }: { children: ReactNode }) {
  const [filters, setFilters] = useState<FilterParams>({})
  const [options, setOptions] = useState<FilterOptions | null>(null)
  const [loadingOptions, setLoadingOptions] = useState(true)

  // Reload cascading options whenever filters change
  useEffect(() => {
    setLoadingOptions(true)
    api.filterOptions(filters)
      .then((o) => setOptions(o as FilterOptions))
      .catch(() => setOptions(DEFAULT_OPTIONS))
      .finally(() => setLoadingOptions(false))
  }, [filters])

  const setFilter = useCallback((key: keyof FilterParams, value: unknown) => {
    setFilters(prev => {
      const updated = { ...prev, [key]: value }
      // Cascade: clear downstream selections when upstream changes
      if (key === 'seasons') { delete updated.competitions; delete updated.teams; delete updated.positions; delete updated.players }
      if (key === 'competitions') { delete updated.teams; delete updated.positions; delete updated.players }
      if (key === 'teams') { delete updated.positions; delete updated.players }
      if (key === 'positions') { delete updated.players }
      return updated
    })
  }, [])

  const resetFilters = useCallback(() => setFilters({}), [])

  return (
    <FilterContext.Provider value={{ filters, options, setFilter, resetFilters, loadingOptions }}>
      {children}
    </FilterContext.Provider>
  )
}

export const useFilters = () => useContext(FilterContext)
