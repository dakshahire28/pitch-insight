import { useState } from 'react'
import { useFilters } from '../context/FilterContext'
import { useApi } from '../hooks/useApi'
import { api } from '../services/api'
import { EChart } from '../components/charts/EChart'
import { Loading, Empty } from '../components/ui/States'
import { baseChartOpts, fmt } from '../lib/theme'
import type { TeamRow, PlayerRow } from '../types/api'

export function TeamAnalysisPage() {
  const { filters } = useFilters()
  const [sel, setSel] = useState<string|null>(null)
  const teams = useApi<TeamRow[]>(() => api.teams(filters), [JSON.stringify(filters)])
  const squad = useApi<PlayerRow[]>(() => sel ? api.teamSquad(sel, filters) : Promise.resolve([]), [sel, JSON.stringify(filters)])
  const t = teams.data ?? []

  const goalsOpt = (): any => {
    const s = [...t].sort((a,b) => b.goals_scored-a.goals_scored).slice(0,15)
    return {...baseChartOpts(),grid:{left:120,right:32,top:12,bottom:24},yAxis:{...baseChartOpts().yAxis,type:'category',data:s.map(tm=>tm.team).reverse(),axisLabel:{color:'#a1a1aa',fontSize:11}},xAxis:{type:'value',...baseChartOpts().xAxis},tooltip:{trigger:'axis'},legend:{data:['Goals Scored','Goals Conceded'],textStyle:{color:'#a1a1aa'},top:-4},series:[{name:'Goals Scored',type:'bar',data:s.map(tm=>tm.goals_scored).reverse(),itemStyle:{color:'#38bdf8',borderRadius:[0,4,4,0]},barWidth:12},{name:'Goals Conceded',type:'bar',data:s.map(tm=>tm.goals_conceded).reverse(),itemStyle:{color:'#f43f5e',borderRadius:[0,4,4,0]},barWidth:12}]}
  }
  const xgOpt = (): any => ({...baseChartOpts(),xAxis:{type:'value',name:'xG For',...baseChartOpts().xAxis},yAxis:{type:'value',name:'Goals Scored',...baseChartOpts().yAxis},tooltip:{trigger:'item',formatter:(p:any)=>`${p.data[3]}<br/>xG: ${p.data[0]}, Goals: ${p.data[1]}`},series:[{type:'scatter',symbolSize:(d:number[])=>Math.max(8,d[2]*1.5),data:t.map(tm=>[tm.xg_for,tm.goals_scored,tm.matches_played,tm.team]),itemStyle:{color:'#38bdf8'},label:{show:t.length<=12,formatter:(p:any)=>p.data[3],position:'top',color:'#a1a1aa',fontSize:10}}]})

  return (
    <div>
      <h1 style={{fontSize:22,fontWeight:800,marginBottom:20}}>Team Analysis</h1>
      {teams.loading && <Loading />}
      {!teams.loading && t.length===0 && <Empty />}
      {t.length>0 && (<>
        <div className="card" style={{marginBottom:16,overflowX:'auto'}}>
          <div style={{fontSize:14,fontWeight:700,marginBottom:8}}>League Table</div>
          <table className="data-table"><thead><tr>{['#','Team','P','W','D','L','GF','GA','GD','Pts','Poss','xG+','xGA','Rat'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>
            {t.map((tm,i)=>(<tr key={tm.team} onClick={()=>setSel(tm.team)} style={{cursor:'pointer',background:sel===tm.team?'var(--bg-hover)':undefined}}>
              <td style={{color:'var(--text-secondary)'}}>{i+1}</td><td style={{fontWeight:700}}>{tm.team}</td><td>{tm.matches_played}</td><td>{tm.wins}</td><td>{tm.draws}</td><td>{tm.losses}</td><td>{tm.goals_scored}</td><td>{tm.goals_conceded}</td>
              <td style={{color:tm.goal_difference>0?'#34d399':tm.goal_difference<0?'#f87171':'var(--text-secondary)'}}>{tm.goal_difference>0?'+':''}{tm.goal_difference}</td>
              <td style={{fontWeight:800,color:'var(--accent)'}}>{tm.points}</td><td>{fmt(tm.possession_avg,1)}%</td><td>{fmt(tm.xg_for,1)}</td><td>{fmt(tm.xg_against,1)}</td><td>{fmt(tm.avg_rating,2)}</td>
            </tr>))}
          </tbody></table>
        </div>
        <div style={{display:'grid',gridTemplateColumns:'1fr 1fr',gap:16,marginBottom:16}}>
          <div className="card"><div style={{fontSize:14,fontWeight:700,marginBottom:8}}>Goals Scored vs Conceded</div><EChart option={goalsOpt()} style={{height:360}} /></div>
          <div className="card"><div style={{fontSize:14,fontWeight:700,marginBottom:8}}>xG vs Goals Scored</div><EChart option={xgOpt()} style={{height:360}} /></div>
        </div>
        {sel && (<div className="card">
          <div style={{fontSize:14,fontWeight:700,marginBottom:8}}>{sel} Squad</div>
          {squad.loading?<Loading />:squad.data&&squad.data.length>0?(
            <table className="data-table"><thead><tr>{['Player','Pos','Age','Apps','G','A','G/90','Rating'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>
              {squad.data.map(p=>(<tr key={p.player_id}><td style={{fontWeight:600}}>{p.player_name}</td><td><span className={`badge badge-${p.position.toLowerCase()}`}>{p.position}</span></td><td>{p.age}</td><td>{p.matches_played}</td><td>{p.goals}</td><td>{p.assists}</td><td>{fmt(p.goals_p90,2)}</td><td style={{color:'var(--accent)',fontWeight:700}}>{fmt(p.rating,2)}</td></tr>))}
            </tbody></table>):<Empty />}
        </div>)}
      </>)}
    </div>
  )
}
