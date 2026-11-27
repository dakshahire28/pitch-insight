import { useEffect, useRef } from 'react'
import * as echarts from 'echarts'

interface Props { option: echarts.EChartsOption; style?: React.CSSProperties; className?: string }

export function EChart({ option, style, className }: Props) {
  const ref = useRef<HTMLDivElement>(null)
  const chart = useRef<echarts.ECharts | undefined>(undefined)

  useEffect(() => {
    if (!ref.current) return
    chart.current = echarts.init(ref.current, 'dark')
    const resizeHandler = () => chart.current?.resize()
    window.addEventListener('resize', resizeHandler)
    return () => {
      window.removeEventListener('resize', resizeHandler)
      chart.current?.dispose()
    }
  }, [])

  useEffect(() => {
    chart.current?.setOption(option, { notMerge: true })
  }, [option])

  return <div ref={ref} style={{ width: '100%', height: 340, ...style }} className={`echarts-container ${className ?? ''}`} />
}
