import React from 'react'
import { FilterProvider } from './context/FilterContext'
import { Layout } from './components/layout/Layout'

export default function App() {
  return (
    <FilterProvider>
      <Layout />
    </FilterProvider>
  )
}
